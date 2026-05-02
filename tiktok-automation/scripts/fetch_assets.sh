#!/usr/bin/env bash
# Télécharge les images listées dans shots.json (champ image_url) vers img/NN.jpg
# et réécrit shots.json avec image_path absolu.
# Usage: fetch_assets.sh <episode_dir>
set -euo pipefail
EP="${1:?usage: fetch_assets.sh <episode_dir>}"
cd "$EP"
mkdir -p img
test -f shots.json || { echo "missing shots.json"; exit 1; }

tmp=$(mktemp)
i=0
echo '{"shots":[]}' > "$tmp"

jq -c '.shots[]' shots.json | while read -r shot; do
  i=$((i+1))
  num=$(printf "%02d" "$i")
  url=$(jq -r '.image_url // empty' <<<"$shot")
  if [ -z "$url" ]; then
    echo "shot ${num} sans image_url - skip"
    continue
  fi
  ext="${url##*.}"
  case "$ext" in jpg|jpeg|png|webp) ;; *) ext="jpg" ;; esac
  out="img/${num}.${ext}"
  curl -fsSL --max-time 60 -A "TikTokAutomationBot/1.0 (contact: example@example.com)" \
    "$url" -o "$out"
  shot=$(jq --arg p "$(pwd)/${out}" '. + {image_path:$p}' <<<"$shot")
  jq --argjson s "$shot" '.shots += [$s]' "$tmp" > "${tmp}.new" && mv "${tmp}.new" "$tmp"
done

mv "$tmp" shots.json
echo "OK -> $EP/img/ ($(jq '.shots | length' shots.json) plans)"
