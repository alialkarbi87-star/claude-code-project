#!/usr/bin/env bash
# Usage: MEDIA_DIR=/path/to/originals [REEL=short [REEL_LANG=en]] ./build.sh
# Builds moscow_reel.mp4 (48 s) or, with REEL=short, moscow_reel_30s.mp4.
set -euo pipefail
cd "$(dirname "$0")"
export MEDIA_DIR="${MEDIA_DIR:-media}"
PY="${PYTHON:-python3}"
if [ "${REEL:-}" = short ]; then PART=225 OUT="moscow_reel_30s${REEL_LANG:+_$REEL_LANG}.mp4"; else PART=360 OUT=moscow_reel.mp4; fi
export REEL="${REEL:-}"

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

if [ "$REEL" = short ]; then # person cutouts for the titles behind the subject
  [ -f seg.onnx ] || curl -fL -o seg.onnx https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx
  "$PY" mask.py seg.onnx "$MEDIA_DIR" masks
fi

"$PY" music.py

pids=()
for i in 0 1 2 3; do "$PY" render.py "$((i * PART))" "$(((i + 1) * PART))" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done

printf "file 'seg_%04d.mp4'\n" 0 $PART $((2 * PART)) $((3 * PART)) > l.txt
ffmpeg -v error -y -f concat -i l.txt -i music.wav \
  -af "volume=-2.4dB,alimiter=limit=0.84:level=0" -ar 48000 \
  -c:v libx264 -preset medium -crf 19 -maxrate 14M -bufsize 20M -pix_fmt yuv420p \
  -vf "scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 256k -movflags +faststart -shortest "$OUT"
