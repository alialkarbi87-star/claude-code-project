#!/usr/bin/env bash
# Rebuilds moscow_reel.mp4. Usage: MEDIA_DIR=/path/to/originals ./build.sh
set -euo pipefail
cd "$(dirname "$0")"
export MEDIA_DIR="${MEDIA_DIR:-media}"
PY="${PYTHON:-python3}"

prep() { # name file start duration speed stabilize
  mkdir -p "fr/$1"; rm -f "fr/$1"/*.jpg
  local pre=null
  if [ "$6" = 1 ]; then
    ffmpeg -v error -y -ss "$3" -t "$4" -i "$MEDIA_DIR/$2" -vf "vidstabdetect=shakiness=6:accuracy=12:result=$1.trf" -f null -
    pre="vidstabtransform=input=$1.trf:smoothing=30:optzoom=1:interpol=bicubic"
  fi
  ffmpeg -v error -y -ss "$3" -t "$4" -i "$MEDIA_DIR/$2" \
    -vf "$pre,setpts=PTS/$5,fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6" -q:v 2 "fr/$1/%04d.jpg"
}
prep tunnel   2b581102-IMG_5486.mp4 0.5 5 0.7 1
prep flowers  9e42ef5b-IMG_5483.mp4 1.5 3 0.5 1
prep car      1cf30aa9-IMG_5467.mp4 4   6 1   1
prep busker   32ba81c1-IMG_5554.mp4 7   4 0.5 1
prep carousel c9eab29f-IMG_8545.mov 8   6 1   0

"$PY" music.py

pids=()
for a in 0 360 720 1080; do "$PY" render.py "$a" "$((a + 360))" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done

printf "file 'seg_%04d.mp4'\n" 0 360 720 1080 > l.txt
ffmpeg -v error -y -f concat -i l.txt -i music.wav \
  -af "volume=-2.4dB,alimiter=limit=0.84:level=0" -ar 48000 \
  -c:v libx264 -preset medium -crf 19 -maxrate 14M -bufsize 20M -pix_fmt yuv420p \
  -vf "scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 256k -movflags +faststart -shortest moscow_reel.mp4
