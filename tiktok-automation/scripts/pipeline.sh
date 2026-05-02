#!/usr/bin/env bash
# Pipeline complet pour un épisode déjà préparé par n8n :
# le dossier doit contenir : script.txt, shots.json, title.txt
# Usage: pipeline.sh <episode_dir>
set -euo pipefail
EP="${1:?usage: pipeline.sh <episode_dir>}"
HERE="$(cd "$(dirname "$0")" && pwd)"

TITLE=$(cat "$EP/title.txt")

bash "$HERE/tts.sh"          "$EP" "$EP/script.txt"
bash "$HERE/transcribe.sh"   "$EP"
python3 "$HERE/build_subs.py" "$EP/whisper.json" "$EP/subs.ass"
bash "$HERE/fetch_assets.sh" "$EP"
bash "$HERE/build_clips.sh"  "$EP"
bash "$HERE/render.sh"       "$EP" "$TITLE"

echo "==== DONE: $EP/out.mp4 ===="
