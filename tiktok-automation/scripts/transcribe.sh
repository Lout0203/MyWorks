#!/usr/bin/env bash
# Transcrit voice.mp3 en whisper.json (word-level).
# Modes:
#   WHISPER_MODE=api    -> OpenAI Whisper API (whisper-1, verbose_json + word timestamps)
#   WHISPER_MODE=local  -> whisper.cpp dans le conteneur
set -euo pipefail
EP="${1:?usage: transcribe.sh <episode_dir>}"
cd "$EP"
test -f voice.mp3 || { echo "missing voice.mp3"; exit 1; }

MODE="${WHISPER_MODE:-api}"

if [ "$MODE" = "api" ]; then
  : "${OPENAI_API_KEY:?OPENAI_API_KEY required}"
  curl -fsS https://api.openai.com/v1/audio/transcriptions \
    -H "Authorization: Bearer ${OPENAI_API_KEY}" \
    -F file=@voice.mp3 \
    -F model=whisper-1 \
    -F response_format=verbose_json \
    -F "timestamp_granularities[]=word" \
    -F language=fr \
    -o whisper.json
else
  MODEL="${WHISPER_MODEL:-ggml-large-v3-turbo.bin}"
  MODEL_PATH="/opt/whisper.cpp/models/${MODEL}"
  if [ ! -f "$MODEL_PATH" ]; then
    echo "Téléchargement du modèle ${MODEL}..."
    bash /opt/whisper.cpp/models/download-ggml-model.sh "${MODEL%.bin}" \
      | sed "s|^|whisper-dl: |"
  fi
  ffmpeg -y -loglevel error -i voice.mp3 -ar 16000 -ac 1 voice.wav
  whisper-cli -m "$MODEL_PATH" -f voice.wav -l fr \
    --output-json-full --max-len 1 --word-thold 0.01 -of whisper
  # whisper.cpp produit whisper.json
fi

echo "OK -> $EP/whisper.json"
