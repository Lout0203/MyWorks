#!/usr/bin/env bash
# Montage final : ajoute titre permanent, sous-titres burn-in,
# voix off et musique de fond avec sidechain ducking.
# Usage: render.sh <episode_dir> "<title_overlay>"
set -euo pipefail
EP="${1:?usage: render.sh <episode_dir> <title>}"
TITLE="${2:?title overlay required}"
BGM="${BGM_PATH:-/assets/bgm/theme.mp3}"
FONT="${FONT_PATH:-/assets/fonts/Montserrat-Bold.ttf}"

cd "$EP"
test -f video_silent.mp4 || { echo "missing video_silent.mp4"; exit 1; }
test -f voice.mp3        || { echo "missing voice.mp3"; exit 1; }
test -f subs.ass         || { echo "missing subs.ass"; exit 1; }
test -f "$BGM"           || { echo "missing BGM at $BGM"; exit 1; }
test -f "$FONT"          || { echo "missing font at $FONT"; exit 1; }

ESCAPED_TITLE=$(printf '%s' "$TITLE" | sed -e "s/:/\\\\:/g" -e "s/'/\\\\'/g")

ffmpeg -y -loglevel error \
  -i video_silent.mp4 \
  -i voice.mp3 \
  -stream_loop -1 -i "$BGM" \
  -filter_complex "\
    [0:v]drawtext=fontfile=${FONT}:text='${ESCAPED_TITLE}':\
fontcolor=white:fontsize=42:line_spacing=6:\
box=1:boxcolor=black@0.55:boxborderw=14:\
x=(w-text_w)/2:y=80,subtitles=subs.ass[v];\
    [2:a]volume=0.20[bgm];\
    [bgm][1:a]sidechaincompress=threshold=0.05:ratio=8:attack=5:release=300[bgm_d];\
    [bgm_d][1:a]amix=inputs=2:duration=first:dropout_transition=0[a]" \
  -map "[v]" -map "[a]" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 192k \
  -shortest \
  -movflags +faststart \
  out.mp4

ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 out.mp4
echo "OK -> $EP/out.mp4"
