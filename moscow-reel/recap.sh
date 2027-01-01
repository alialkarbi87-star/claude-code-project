#!/usr/bin/env bash
# Usage: MEDIA_DIR=/path/to/originals ./recap.sh [OUT.mp4]   Year recap with end credits, 27 s.
# Needs the clip frames in fr/ (tunnel, carousel, aerial from REEL=calm; elephants from REEL=story ./build.sh).
set -euo pipefail
cd "$(dirname "$0")"
export MEDIA_DIR="${MEDIA_DIR:-media}" REEL=calm REEL_LANG=en
PY="${PYTHON:-python3}"; OUT="${1:-moscow_recap.mp4}"
[ -n "${SKIP_PICS:-}" ] || "$PY" recap.py pics
"$PY" recap.py music & pids=($!)
for r in "0 100" "100 240" "240 525" "525 810"; do "$PY" recap.py $r & pids+=($!); done   # the wheel is the slow part
for p in "${pids[@]}"; do wait "$p"; done
printf "file 'seg_%04d.mp4'\n" 0 100 240 525 > l.txt
I=$(ffmpeg -hide_banner -nostats -i music.wav -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print v}')
G=$(awk "BEGIN{print -14-($I)}")
ffmpeg -v error -y -f concat -safe 0 -i l.txt -i music.wav -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -af "volume=${G}dB,alimiter=limit=0.84:level=false,aresample=48000" -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
