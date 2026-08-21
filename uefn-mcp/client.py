#!/usr/bin/env python3
"""
UEFN MCP client — parle au serveur MCP natif UEFN (http://localhost:8000/mcp).

Usage (depuis un Claude Code local sur la machine ou tourne UEFN) :

    python uefn-mcp/client.py list
    python uefn-mcp/client.py describe <ToolsetName>
    python uefn-mcp/client.py call <ToolsetName> <ToolName> '<json_args>'
    python uefn-mcp/client.py raw <method> '<json_params>'
    python uefn-mcp/client.py repl

Import programmatique :

    from client import UefnMcp
    with UefnMcp() as mcp:
        toolsets = mcp.list_toolsets()
        info     = mcp.describe_toolset("ValkyrieToolset.DeviceToolset")
        result   = mcp.call("ValkyrieToolset.DeviceToolset", "SpawnDevice", {...})

Dependance : requests (`pip install requests`).
"""

from __future__ import annotations

import json
import os
import re
import sys
from typing import Any, Iterator

try:
    import requests
except ImportError:
    sys.exit("Il manque 'requests'. Installe avec:  python -m pip install requests")


DEFAULT_URL = os.environ.get("UEFN_MCP_URL", "http://localhost:8000/mcp")
PROTOCOL_VERSION = "2024-11-05"


class UefnMcpError(RuntimeError):
    pass


class UefnMcp:
    """Client synchrone pour le MCP natif UEFN.

    Gere le handshake initialize + notifications/initialized et injecte
    le header Mcp-Session-Id sur toutes les requetes suivantes.
    """

    def __init__(self, url: str = DEFAULT_URL, timeout: float = 30.0) -> None:
        self.url = url
        self.timeout = timeout
        self._session: requests.Session | None = None
        self._sid: str | None = None
        self._next_id = 1

    # -- lifecycle ----------------------------------------------------------

    def __enter__(self) -> "UefnMcp":
        self.connect()
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

    def connect(self) -> None:
        self._session = requests.Session()
        init_result = self._request("initialize", {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "uefn-mcp-client.py", "version": "1.0"},
        }, is_initialize=True)
        # notif obligatoire avant tools/call
        self._notify("notifications/initialized", {})
        return init_result  # type: ignore[return-value]

    def close(self) -> None:
        if self._session:
            self._session.close()
            self._session = None
        self._sid = None

    # -- helpers de haut niveau --------------------------------------------

    def list_toolsets(self) -> list[dict[str, str]]:
        """Renvoie la liste [{'name', 'description'}] parsee depuis le Markdown."""
        text = self._call_meta("list_toolsets", {})
        return _parse_toolset_list(text)

    def describe_toolset(self, toolset_name: str) -> dict[str, Any]:
        """Renvoie le dict {'name', 'version', 'description', 'tools'[]} d'un toolset."""
        text = self._call_meta("describe_toolset", {"toolset_name": toolset_name})
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            raise UefnMcpError(f"describe_toolset({toolset_name}) a renvoye du non-JSON:\n{text}") from e

    def call(self, toolset_name: str | None, tool_name: str, arguments: dict[str, Any] | None = None) -> Any:
        """Appelle un tool via le dispatcher `call_tool`.

        Passe toolset_name=None pour un top-level tool (list_toolsets, describe_toolset, call_tool).
        """
        args = {"tool_name": tool_name, "arguments": arguments or {}}
        if toolset_name:
            args["toolset_name"] = toolset_name
        return self._call_meta("call_tool", args, parse_json=True)

    def raw(self, method: str, params: dict[str, Any] | None = None) -> Any:
        """Requete JSON-RPC brute (pour tools/list, resources/list, etc.)."""
        return self._request(method, params or {})

    # -- transport ----------------------------------------------------------

    def _next_id_val(self) -> int:
        n = self._next_id
        self._next_id += 1
        return n

    def _headers(self) -> dict[str, str]:
        h = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        if self._sid:
            h["Mcp-Session-Id"] = self._sid
        return h

    def _request(self, method: str, params: dict[str, Any], *, is_initialize: bool = False) -> Any:
        if self._session is None:
            self.connect()
            assert self._session is not None
        payload = {
            "jsonrpc": "2.0",
            "id": self._next_id_val(),
            "method": method,
            "params": params,
        }
        r = self._session.post(self.url, json=payload, headers=self._headers(), timeout=self.timeout)
        if is_initialize:
            sid = r.headers.get("Mcp-Session-Id")
            if not sid:
                raise UefnMcpError(f"Pas de Mcp-Session-Id dans la reponse initialize (HTTP {r.status_code}):\n{r.text}")
            self._sid = sid
        return _parse_jsonrpc(r)

    def _notify(self, method: str, params: dict[str, Any]) -> None:
        assert self._session is not None
        payload = {"jsonrpc": "2.0", "method": method, "params": params}
        self._session.post(self.url, json=payload, headers=self._headers(), timeout=self.timeout)

    def _call_meta(self, meta_tool: str, arguments: dict[str, Any], *, parse_json: bool = False) -> Any:
        """Appelle un des 3 meta-tools (list_toolsets, describe_toolset, call_tool)
        et renvoie le texte utile (content[0].text). Si parse_json=True, tente de le re-parser."""
        result = self._request("tools/call", {"name": meta_tool, "arguments": arguments})
        content = result.get("content") or []
        if not content:
            return None
        first = content[0]
        if first.get("type") != "text":
            return first
        text = first.get("text", "")
        if result.get("isError"):
            raise UefnMcpError(f"[{meta_tool}] {text}")
        if parse_json:
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                return text
        return text


# -- helpers ----------------------------------------------------------------


_TOOLSET_LINE = re.compile(r"^- ([\w\.]+):\s*(.*?)$", re.MULTILINE)


def _parse_toolset_list(text: str) -> list[dict[str, str]]:
    return [{"name": m.group(1), "description": m.group(2).strip()} for m in _TOOLSET_LINE.finditer(text)]


def _parse_jsonrpc(response: requests.Response) -> Any:
    ctype = response.headers.get("Content-Type", "")
    body = response.text

    if "text/event-stream" in ctype:
        # streamable HTTP peut renvoyer un unique event data: {...}
        data_lines = [ln[5:].lstrip() for ln in body.splitlines() if ln.startswith("data:")]
        payload_text = "\n".join(data_lines)
    else:
        payload_text = body

    try:
        parsed = json.loads(payload_text)
    except json.JSONDecodeError as e:
        raise UefnMcpError(f"Reponse non-JSON (HTTP {response.status_code}, ctype={ctype}):\n{body}") from e

    if isinstance(parsed, dict) and "error" in parsed:
        err = parsed["error"]
        raise UefnMcpError(f"JSON-RPC error {err.get('code')}: {err.get('message')}")

    return parsed.get("result") if isinstance(parsed, dict) else parsed


# -- CLI --------------------------------------------------------------------


def _pretty(obj: Any) -> str:
    if isinstance(obj, (dict, list)):
        return json.dumps(obj, indent=2, ensure_ascii=False)
    return str(obj)


def _cmd_list(mcp: UefnMcp) -> int:
    toolsets = mcp.list_toolsets()
    for t in toolsets:
        desc = t["description"].splitlines()[0] if t["description"] else ""
        print(f"{t['name']:<70}  {desc[:80]}")
    print(f"\n{len(toolsets)} toolsets")
    return 0


def _cmd_describe(mcp: UefnMcp, args: list[str]) -> int:
    if not args:
        print("usage: describe <ToolsetName>", file=sys.stderr)
        return 2
    info = mcp.describe_toolset(args[0])
    tools = info.get("tools") or []
    print(f"# {info.get('name')} (v{info.get('version')}) — {len(tools)} tools\n")
    if info.get("description"):
        print(info["description"].strip() + "\n")
    for t in tools:
        print(f"## {t['name']}")
        if t.get("description"):
            print(t["description"].strip())
        if t.get("inputSchema"):
            print("\ninputSchema:")
            print(_pretty(t["inputSchema"]))
        if t.get("outputSchema"):
            print("\noutputSchema:")
            print(_pretty(t["outputSchema"]))
        print()
    return 0


def _cmd_call(mcp: UefnMcp, args: list[str]) -> int:
    if len(args) < 2:
        print("usage: call <ToolsetName|-> <ToolName> [<json_args>]", file=sys.stderr)
        return 2
    toolset = None if args[0] in ("-", "") else args[0]
    tool = args[1]
    payload = json.loads(args[2]) if len(args) > 2 else {}
    result = mcp.call(toolset, tool, payload)
    print(_pretty(result))
    return 0


def _cmd_raw(mcp: UefnMcp, args: list[str]) -> int:
    if not args:
        print("usage: raw <method> [<json_params>]", file=sys.stderr)
        return 2
    params = json.loads(args[1]) if len(args) > 1 else {}
    print(_pretty(mcp.raw(args[0], params)))
    return 0


def _cmd_repl(mcp: UefnMcp) -> int:
    print("UEFN MCP REPL. Commandes: list | describe <ts> | call <ts> <tool> <json> | raw <m> <json> | quit")
    for line in _stdin_lines():
        line = line.strip()
        if not line or line in ("quit", "exit"):
            return 0
        parts = _split_cmd(line)
        cmd, rest = parts[0], parts[1:]
        try:
            if cmd == "list":
                _cmd_list(mcp)
            elif cmd == "describe":
                _cmd_describe(mcp, rest)
            elif cmd == "call":
                _cmd_call(mcp, rest)
            elif cmd == "raw":
                _cmd_raw(mcp, rest)
            else:
                print(f"?? commande inconnue: {cmd}", file=sys.stderr)
        except UefnMcpError as e:
            print(f"[erreur] {e}", file=sys.stderr)
    return 0


def _stdin_lines() -> Iterator[str]:
    while True:
        try:
            yield input("uefn> ")
        except EOFError:
            return


def _split_cmd(line: str) -> list[str]:
    # split simple, garde les arguments JSON entre accolades/crochets/quotes intacts
    parts: list[str] = []
    buf = ""
    depth = 0
    in_str: str | None = None
    for c in line:
        if in_str:
            buf += c
            if c == in_str and not buf.endswith("\\" + c):
                in_str = None
            continue
        if c in ('"', "'"):
            in_str = c
            buf += c
            continue
        if c in "{[":
            depth += 1
            buf += c
            continue
        if c in "}]":
            depth -= 1
            buf += c
            continue
        if c == " " and depth == 0:
            if buf:
                parts.append(buf)
                buf = ""
            continue
        buf += c
    if buf:
        parts.append(buf)
    return parts


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 0
    cmd, rest = argv[1], argv[2:]
    try:
        with UefnMcp() as mcp:
            if cmd == "list":
                return _cmd_list(mcp)
            if cmd == "describe":
                return _cmd_describe(mcp, rest)
            if cmd == "call":
                return _cmd_call(mcp, rest)
            if cmd == "raw":
                return _cmd_raw(mcp, rest)
            if cmd == "repl":
                return _cmd_repl(mcp)
            print(f"commande inconnue: {cmd}\n", file=sys.stderr)
            print(__doc__)
            return 2
    except UefnMcpError as e:
        print(f"[UefnMcpError] {e}", file=sys.stderr)
        return 1
    except requests.RequestException as e:
        print(f"[reseau] Impossible de joindre {DEFAULT_URL}: {e}", file=sys.stderr)
        print("Verifie que UEFN est ouvert et que le MCP ecoute sur le port 8000.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
