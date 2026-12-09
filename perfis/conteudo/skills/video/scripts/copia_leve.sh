#!/bin/bash
# Gera cópia leve (720p de largura máxima) que cabe no Telegram.
# Uso: copia_leve.sh ARQUIVO.mp4 [TETO_MB=44]
set -euo pipefail
V="${1:?uso: copia_leve.sh ARQUIVO.mp4 [TETO_MB]}"; TETO="${2:-44}"
[ -f "$V" ] || { echo "não achei $V"; exit 1; }
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
# bitrate de vídeo que cabe no teto, com 128k de áudio e 4% de folga
VBR=$(awk -v t="$TETO" -v d="$DUR" 'BEGIN{b=(t*8192*0.96/d)-128; if(b>3500)b=3500; if(b<300)b=300; printf "%d", b}')
OUT="${V%.*}.leve.mp4"
ffmpeg -hide_banner -nostdin -loglevel error -y -i "$V" \
  -vf "scale='min(720,iw)':-2" -c:v libx264 -preset medium -b:v "${VBR}k" -maxrate "${VBR}k" -bufsize "$((VBR*2))k" \
  -c:a aac -b:a 128k -movflags +faststart "$OUT"
echo "cópia leve: $OUT ($(du -h "$OUT" | cut -f1), vídeo ${VBR}k)"
