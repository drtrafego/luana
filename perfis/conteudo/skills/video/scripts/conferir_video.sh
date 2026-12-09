#!/bin/bash
# Confere um vídeo final: medidas, volume e mosaico de quadros para abrir e olhar.
# Uso: conferir_video.sh ARQUIVO.mp4 [QUADROS=12]
set -euo pipefail
V="${1:?uso: conferir_video.sh ARQUIVO.mp4 [QUADROS]}"; N="${2:-12}"
[ -f "$V" ] || { echo "não achei $V"; exit 1; }
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
echo "arquivo: $V ($(du -h "$V" | cut -f1))"
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt -of default=nw=1 "$V" | paste -sd' '
ffprobe -v error -select_streams a:0 -show_entries stream=codec_name,sample_rate,channels -of default=nw=1 "$V" | paste -sd' ' || true
printf 'duração: %.1f s\n' "$DUR"
if ffprobe -v error -select_streams a:0 -show_entries stream=index -of csv=p=0 "$V" | grep -q .; then
  ffmpeg -hide_banner -nostdin -i "$V" -af loudnorm=print_format=summary -vn -f null - 2>&1 \
    | grep -E 'Input Integrated|Input True Peak' | sed 's/^ *//'
  echo "(alvo de Reel: cerca de -14 LUFS, pico abaixo de -1 dBTP)"
else
  echo "SEM ÁUDIO"
fi
OUT="${V%.*}.mosaico.jpg"
COLS=4; ROWS=$(( (N + COLS - 1) / COLS ))
FPS=$(awk -v n="$N" -v d="$DUR" 'BEGIN{printf "%.6f", n/d}')
ffmpeg -hide_banner -nostdin -loglevel error -y -i "$V" \
  -vf "fps=${FPS},scale=270:-2,tile=${COLS}x${ROWS}" -frames:v 1 -q:v 3 "$OUT"
echo "mosaico: $OUT (abra e olhe)"
