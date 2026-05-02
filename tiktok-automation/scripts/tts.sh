#!/usr/bin/env bash
# Génère voice.mp3 via OpenAI TTS (gpt-4o-mini-tts).
# Usage: tts.sh <episode_dir> <script_text_file>
set -euo pipefail
EP="${1:?usage: tts.sh <episode_dir> <script.txt>}"
SCRIPT="${2:?script file required}"
: "${OPENAI_API_KEY:?OPENAI_API_KEY required}"

VOICE="${TTS_VOICE:-onyx}"
INSTR="${TTS_INSTRUCTIONS:-Voix masculine grave, débit rapide TikTok, ton intrigué et accrocheur, accent neutre francophone européen, légère emphase sur les chiffres et les noms propres.}"

INPUT=$(cat "$SCRIPT")

jq -n \
  --arg model "gpt-4o-mini-tts" \
  --arg voice "$VOICE" \
  --arg input "$INPUT" \
  --arg instr "$INSTR" \
  '{model:$model, voice:$voice, input:$input, instructions:$instr, response_format:"mp3", speed:1.05}' \
  > "$EP/tts_payload.json"

curl -fsS https://api.openai.com/v1/audio/speech \
  -H "Authorization: Bearer ${OPENAI_API_KEY}" \
  -H "Content-Type: application/json" \
  --data @"$EP/tts_payload.json" \
  -o "$EP/voice.mp3"

rm -f "$EP/tts_payload.json"
echo "OK -> $EP/voice.mp3"
