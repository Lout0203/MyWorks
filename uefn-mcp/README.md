# UEFN Native MCP — Notes d'investigation

Serveur MCP natif exposé par UEFN (Unreal Editor for Fortnite) sur `http://localhost:8000/mcp`.

## Résumé

- **Transport** : MCP Streamable HTTP (JSON-RPC 2.0)
- **Endpoint** : `POST http://localhost:8000/mcp`
- **Header requis après `initialize`** : `Mcp-Session-Id: <id renvoyé par initialize>`
- **Protocol version** : `2024-11-05`
- **Capabilities** : `tools.listChanged=true`, `resources` (vide en pratique)
- **Prompts** : non supportés (`prompts/list` → `-32601`)
- **Resources** : liste vide
- **SSE (GET /mcp)** : refusé (405 Méthode non autorisée)

## Architecture "dispatcher"

Le serveur n'expose que **3 méta-tools** au niveau MCP :

| Tool | Rôle |
|------|------|
| `list_toolsets` | Renvoie la liste Markdown des toolsets disponibles |
| `describe_toolset` | Renvoie le JSON complet d'un toolset (nom, description, tools[]) |
| `call_tool` | Dispatche un appel vers un tool réel via `{toolset_name, tool_name, arguments}` |

Les vrais tools UEFN (~381) sont **cachés derrière `call_tool`**. Cette architecture réduit le contexte du LLM : il liste les toolsets, en décrit un, puis appelle les tools qu'il lui faut.

## Chiffres constatés

- **29 toolsets**
- **381 tools réels**
- **~776 KB de schémas** au total

Le serveur confirme lui-même l'exhaustivité de la liste dans son message d'erreur quand on lui demande un toolset inconnu :
> `Toolset 'X' not found. Available toolsets: <29 noms>`

Aucun toolset "caché" détecté : Sequencer*, Blueprint*, Landscape*, Foliage*, WorldPartition, PCG, MetaHuman, ControlRig sont tous refusés (probablement pas encore implémentés dans ce build ou dépendants de plugins non activés).

## Handshake — séquence obligatoire

```powershell
$uri = 'http://localhost:8000/mcp'

# 1) initialize (capture le Mcp-Session-Id renvoyé en header)
$init = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"probe","version":"0"}}}'
$r = Invoke-WebRequest $uri -Method Post -Body $init `
  -ContentType 'application/json' `
  -Headers @{ Accept = 'application/json, text/event-stream' } `
  -UseBasicParsing
$sid = $r.Headers['Mcp-Session-Id']

# 2) notifications/initialized (obligatoire avant tout call)
$h2 = @{ Accept = 'application/json, text/event-stream'; 'Mcp-Session-Id' = $sid }
Invoke-WebRequest $uri -Method Post -Body '{"jsonrpc":"2.0","method":"notifications/initialized"}' `
  -ContentType 'application/json' -Headers $h2 -UseBasicParsing | Out-Null

# 3) tools/list (les 3 meta-tools) ou call_tool (dispatcher)
```

## Brancher dans Claude Code

Sur la machine où tourne UEFN :

```bash
claude mcp add uefn --transport http http://localhost:8000/mcp
```

Claude Code voit alors les 3 méta-tools, et découvrira les 381 tools réels à la volée via `list_toolsets` + `describe_toolset`.

## Fichiers de ce dossier

- `README.md` — ce fichier
- `catalog.md` — les 29 toolsets avec descriptions et nombre de tools
- `example-schemas.md` — exemple complet des schémas (LogsToolset : 4 tools)
- `probe.ps1` — script PowerShell pour re-sonder le serveur (handshake + dump complet + CSV)

## Points ouverts

- **Notification `tools/list_changed`** : la capability est déclarée mais aucun canal SSE n'est offert. Peut-être qu'une nouvelle `initialize` doit être rejouée après un changement d'état UEFN, ou que la notif passe par une nouvelle route non identifiée.
- **Marketing "600+ tools"** vs 381 mesurés : différence possiblement due à un build interne Epic avec plus de toolsets, ou à un mode de comptage différent (variantes, enums, sous-actions). Non résolu.
