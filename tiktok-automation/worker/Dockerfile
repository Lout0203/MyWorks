# n8n + ffmpeg + whisper.cpp + python + polices
FROM n8nio/n8n:latest

USER root

# ffmpeg, build tools, python, fonts
RUN apk add --no-cache \
      ffmpeg \
      python3 py3-pip \
      git make cmake g++ \
      curl ca-certificates \
      font-noto font-noto-emoji ttf-dejavu \
 && fc-cache -f

# whisper.cpp build (utilisé si WHISPER_MODE=local)
WORKDIR /opt
RUN git clone --depth 1 https://github.com/ggerganov/whisper.cpp.git \
 && cd whisper.cpp \
 && cmake -B build -DCMAKE_BUILD_TYPE=Release \
 && cmake --build build --config Release -j$(nproc) \
 && ln -s /opt/whisper.cpp/build/bin/whisper-cli /usr/local/bin/whisper-cli

# Modèle Whisper téléchargé à la demande au premier run via /scripts/transcribe.sh
RUN mkdir -p /opt/whisper.cpp/models

# Outils Python pour génération de .ass et de la commande FFmpeg
RUN pip3 install --no-cache-dir --break-system-packages \
      jinja2==3.1.4

USER node
WORKDIR /home/node
