#!/usr/bin/env python3
"""
Convertit la sortie Whisper word-level (verbose_json) en fichier .ass
style TikTok (mot-par-mot mis en évidence).

Usage:
  python3 build_subs.py whisper.json subs.ass
"""
import json
import sys
from pathlib import Path


def fmt_time(t: float) -> str:
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t - h * 3600 - m * 60
    return f"{h:d}:{m:02d}:{s:05.2f}"


HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,DejaVu Sans,96,&H0000FFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,8,2,2,80,80,400,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def main(in_path: str, out_path: str) -> None:
    data = json.loads(Path(in_path).read_text(encoding="utf-8"))
    words = data.get("words") or []
    if not words:
        for seg in data.get("segments", []):
            words.extend(seg.get("words", []))
    if not words:
        raise SystemExit("Aucun word-timestamp trouvé. Active timestamp_granularities[]=word.")

    lines = [HEADER]
    for w in words:
        text = (w.get("word") or w.get("text") or "").strip().upper()
        if not text:
            continue
        start = float(w["start"])
        end = float(w["end"])
        if end - start < 0.08:
            end = start + 0.08
        text = text.replace("{", "(").replace("}", ")")
        lines.append(
            f"Dialogue: 0,{fmt_time(start)},{fmt_time(end)},Word,,0,0,0,,"
            f"{{\\fad(40,40)\\bord8\\shad2}}{text}"
        )

    Path(out_path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(words)} mots)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: build_subs.py <whisper.json> <out.ass>", file=sys.stderr)
        sys.exit(2)
    main(sys.argv[1], sys.argv[2])
