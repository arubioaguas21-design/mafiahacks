#!/usr/bin/env bash
# Une la música (creatives/export/videos/audio/*.wav) a los vídeos y los deja con sonido.
# Uso: python3 creatives/make_audio.py && bash creatives/add_audio.sh
set -euo pipefail
cd "$(dirname "$0")/export/videos"
mkdir -p con-sonido
for v in ritual cuentas reyes; do
  for f in 9x16 4x5; do
    ffmpeg -y -loglevel error -i "video-$v-$f.mp4" -i "audio/$v.wav" \
      -filter_complex "[1:a]aecho=0.8:0.75:70|140|260:0.28|0.2|0.12,loudnorm=I=-16:TP=-1.5:LRA=11[a]" \
      -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 44100 -shortest -movflags +faststart \
      "con-sonido/video-$v-$f.mp4"
    echo "✓ con-sonido/video-$v-$f.mp4"
  done
done
