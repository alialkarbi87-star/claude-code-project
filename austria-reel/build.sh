#!/usr/bin/env bash
# Usage: MEDIA_DIR=/path/to/originals [REEL=family|public] [REEL_LANG=en|ar] ./build.sh   (PREP=1: only prepare clips)
set -euo pipefail
cd "$(dirname "$0")"
export MEDIA_DIR="${MEDIA_DIR:-media}" REEL="${REEL:-family}" REEL_LANG="${REEL_LANG:-en}"
PY="${PYTHON:-python3}"
prep() { # name file start duration speed  (stabilised, 1080x1920 at 30 fps)
  [ ! -d "fr/$1" ] || return 0
  mkdir -p "fr/$1.tmp"
  local s="scale=1296:2304:flags=lanczos"
  ffmpeg -v error -y -ss "$3" -t "$4" -i "$MEDIA_DIR/$2" -vf "$s,vidstabdetect=shakiness=6:accuracy=12:result=$1.trf" -f null -
  ffmpeg -v error -y -ss "$3" -t "$4" -i "$MEDIA_DIR/$2" -vf "$s,vidstabtransform=input=$1.trf:smoothing=40:optzoom=1:interpol=bicubic,hqdn3d=1.5:1:3:3,setpts=PTS/$5,fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5" -q:v 1 -qmin 1 "fr/$1.tmp/%04d.jpg"
  mv "fr/$1.tmp" "fr/$1"
}
prep tunnel   2b9121bb-IMG_4637.mov 0 3.45 0.82
prep square   74630301-IMG_4978.mov 0.1 4.4 1
prep star     48d656e4-IMG_5220.mp4 0.2 2.5 1
prep truck    240ef54d-E1CF604E-BC23-4470-AB35-8024B141AAFB.mov 0 2.5 1
prep hofburg  2194dc30-57C03182-532E-449B-B6B7-2D076A0B9F0D.mov 1.6 2.5 1
prep hofburg2 2194dc30-57C03182-532E-449B-B6B7-2D076A0B9F0D.mov 6 2.6 1
prep wheel    3ef2983e-IMG_4792.mp4 5 5 1
prep play     d185b330-39DD28F9-E739-4E1B-9690-5D3E2A814440.mp4 0.9 2.8 1
prep advent   337edfdd-IMG_5931.mp4 0 4.08 0.95
prep passage  245ea1b7-IMG_5646.mov 0 1.4 0.58
prep museum   9b6abdd6-IMG_4973.mp4 0 2.6 1
[ -z "${PREP:-}" ] || exit 0
"$PY" music.py
N=$("$PY" render.py n); PART=$(((N + 3) / 4)); pids=()
for i in 0 1 2 3; do "$PY" render.py $((i * PART)) $(((i + 1) * PART)) & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
printf "file 'seg_%04d.mp4'\n" 0 $PART $((2 * PART)) $((3 * PART)) > l.txt
ffmpeg -v error -y -f concat -i l.txt -i music.wav -af "loudnorm=I=-15:TP=-1.5:LRA=11" -ar 48000 \
  -c:v libx264 -preset medium -crf 18 -maxrate 16M -bufsize 24M -pix_fmt yuv420p \
  -vf "scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 256k -movflags +faststart -shortest "austria_${REEL}_$REEL_LANG.mp4"
