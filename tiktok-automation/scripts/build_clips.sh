#!/usr/bin/env bash
# Génère un clip Ken Burns 1080x1920 par image listée dans shots.json
# Usage: build_clips.sh <episode_dir>
# Lit:    <episode_dir>/shots.json   (sortie Directeur Artistique enrichie avec image_path)
# Écrit:  <episode_dir>/clips/NN.mp4 et <episode_dir>/concat.txt
set -euo pipefail
EP="${1:?usage: build_clips.sh <episode_dir>}"
cd "$EP"
mkdir -p clips
: > concat.txt

i=0
jq -c '.shots[]' shots.json | while read -r shot; do
  i=$((i+1))
  num=$(printf "%02d" "$i")
  img=$(jq -r '.image_path' <<<"$shot")
  start=$(jq -r '.start_sec' <<<"$shot")
  end=$(jq -r '.end_sec'   <<<"$shot")
  dur=$(awk "BEGIN{printf \"%.2f\", $end-$start}")
  dir=$(jq -r '.ken_burns.direction'  <<<"$shot")
  intens=$(jq -r '.ken_burns.intensity' <<<"$shot")
  frames=$(awk "BEGIN{printf \"%d\", $dur*25}")

  case "$dir" in
    in)    zoom="z='min(zoom+0.0008,${intens})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'";;
    out)   zoom="z='if(eq(on,1),${intens},max(zoom-0.0008,1.0))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'";;
    left)  zoom="z='${intens}':x='if(eq(on,1),iw,x-2)':y='ih/2-(ih/zoom/2)'";;
    right) zoom="z='${intens}':x='if(eq(on,1),0,x+2)':y='ih/2-(ih/zoom/2)'";;
    *)     zoom="z='min(zoom+0.0008,${intens})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'";;
  esac

  ffmpeg -y -loglevel error -loop 1 -i "$img" -t "$dur" \
    -vf "scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=${zoom}:d=${frames}:s=1080x1920:fps=25,format=yuv420p" \
    -c:v libx264 -preset medium -pix_fmt yuv420p -an "clips/${num}.mp4"
  echo "file 'clips/${num}.mp4'" >> concat.txt
done

ffmpeg -y -loglevel error -f concat -safe 0 -i concat.txt -c copy video_silent.mp4
echo "OK -> $EP/video_silent.mp4"
