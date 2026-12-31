#!/usr/bin/env bash
# Usage: MEDIA_DIR=/path/to/originals [REEL=short|full|smooth|story|calm [REEL_LANG=en]] ./build.sh
# Builds moscow_reel.mp4 (48 s) or, with REEL=short / full, the 30 s / 44 s cut; REEL=smooth, the calm 96 s one; REEL=story, 2026 to 2027 in 37 s (PACE=18 for 48 s); REEL=calm, the same story in 30 s.
set -euo pipefail
cd "$(dirname "$0")"
export MEDIA_DIR="${MEDIA_DIR:-media}"
PY="${PYTHON:-python3}"
if [ "${REEL:-}" = short ]; then PART=225 OUT="moscow_reel_30s${REEL_LANG:+_$REEL_LANG}.mp4"
elif [ "${REEL:-}" = full ]; then PART=333 OUT="moscow_reel_44s${REEL_LANG:+_$REEL_LANG}.mp4"
elif [ "${REEL:-}" = calm ]; then export REEL_LANG=en; PART=225 OUT=moscow_reel_calm_30s.mp4
elif [ "${REEL:-}" = story ]; then export REEL_LANG=en PACE="${PACE:-14}"; PART=$((PACE * 20)) OUT=moscow_reel_2026_2027.mp4
elif [ "${REEL:-}" = smooth ]; then PART=720 OUT="moscow_reel_smooth${REEL_LANG:+_$REEL_LANG}.mp4"
else PART=360 OUT=moscow_reel.mp4; fi
export REEL="${REEL:-}"

prep() { # name file start duration speed stabilize
  mkdir -p "fr/$1"; rm -f "fr/$1"/*.jpg
  local pre=null
  if [ "$6" = 1 ]; then
    ffmpeg -v error -y -ss "$3" -t "$4" -i "$MEDIA_DIR/$2" -vf "vidstabdetect=shakiness=6:accuracy=12:result=$1.trf" -f null -
    pre="vidstabtransform=input=$1.trf:smoothing=30:optzoom=1:interpol=bicubic"
  fi
  [ -z "${CROP:-}" ] || pre="$CROP"
  if [ -n "${WIDE:-}" ]; then
    ffmpeg -v error -y -ss "$3" -t "$4" -i "$MEDIA_DIR/$2" -filter_complex \
      "[0:v]${DN:-null},setpts=PTS/$5,fps=30,crop=$WIDE,split[a][b];[b]scale=270:480,gblur=sigma=22,eq=brightness=-0.05,scale=1080:1920[g];[a]scale=1080:-2:flags=lanczos,unsharp=5:5:0.6,format=yuva444p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*clip(min(Y,H-1-Y)/170,0,1)'[f];[g][f]overlay=0:(H-h)/2" \
      -q:v "${Q:-2}" -qmin 1 "fr/$1/%04d.jpg"
    return
  fi
  ffmpeg -v error -y -ss "$3" -t "$4" -i "$MEDIA_DIR/$2" \
    -vf "$pre,${DN:-null},setpts=PTS/$5,fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6" -q:v "${Q:-2}" -qmin 1 "fr/$1/%04d.jpg"
}
prep tunnel   2b581102-IMG_5486.mp4 0.5 5 0.7 1
prep flowers  9e42ef5b-IMG_5483.mp4 1.5 3 0.5 1
prep car      1cf30aa9-IMG_5467.mp4 4   6 1   1
prep busker   32ba81c1-IMG_5554.mp4 7   4 0.5 1
prep carousel c9eab29f-IMG_8545.mov 8   6 1   0

if [ "$REEL" = full ]; then
  prep tsum   a7993b8a-IMG_5605.mp4 1   3.6 1 1
  prep plaza  755ed6bd-IMG_5606.mp4 0.9 3.6 1 1
  prep forest e90c1823-F4579DD1-51A7-4686-979F-D79F4F8DC3DD.mov 2 2.3 1 0
  CROP="crop=iw/1.35:ih/1.35:iw*.1:ih*.2" prep aerial 33e05a04-IMG_5635.mp4 1 4.6 1 0
  prep beam   33e05a04-IMG_5635.mp4 33.4 2.3 1 0
  # landscape circus clips: a wide crop melted into a blurred copy of itself
  WIDE=800:720:210:0 prep elephants 78fa9029-IMG_5642.mp4 4.6 3.6 1 0
  WIDE=640:720:310:0 prep ring      6fccee6e-IMG_5645.mp4 0.2 3.6 1 0
fi
if [ "$REEL" = calm ]; then # locked or very slow camera, stabilised and enlarged in one step
  steady() { # name file start seconds crop smoothing
    ffmpeg -v error -y -ss "$3" -t "$4" -i "$MEDIA_DIR/$2" -vf hqdn3d=2:1.5:4:4 -c:v libx264 -crf 6 -preset veryfast -an "clean_$1.mp4"
    rm -f "fr/$1"/*.jpg; "$PY" steady.py "clean_$1.mp4" 0 "$4" 1 "$5" "$6" "fr/$1"
  }
  steady tunnel   2b581102-IMG_5486.mp4 0.5 2.5 1.10 40
  steady aerial   33e05a04-IMG_5635.mp4 1   2.4 1.35 60
  steady carousel c9eab29f-IMG_8545.mov 8   5.2 1.09 0
fi
if [ "$REEL" = smooth ] || [ "$REEL" = story ]; then # slow motion where the source is 60 fps, light denoise, top JPEG quality
  Q=1 DN=hqdn3d=2:1.5:4:4
  prep tunnel    2b581102-IMG_5486.mp4 0.5 6   0.7 1
  prep flowers   9e42ef5b-IMG_5483.mp4 1.5 2.2 0.5 1
  prep car       1cf30aa9-IMG_5467.mp4 4   2.2 0.5 1
  prep tsum      a7993b8a-IMG_5605.mp4 1.4 2.4 0.5 1
  prep plaza     755ed6bd-IMG_5606.mp4 0.9 2.2 0.5 1
  prep forest    e90c1823-F4579DD1-51A7-4686-979F-D79F4F8DC3DD.mov 2 4 1 0
  prep busker    32ba81c1-IMG_5554.mp4 7   2.4 0.5 1
  prep carousel  c9eab29f-IMG_8545.mov 8   6   1   0
  CROP="crop=iw/1.35:ih/1.35:iw*.1:ih*.2" prep aerial 33e05a04-IMG_5635.mp4 1 2.4 0.5 0
  prep beam      33e05a04-IMG_5635.mp4 33.1 1.6 0.5 0
  [ "$REEL" != story ] || prep trees 44e9fd5f-b72be903-3063-4b99-986d-1384c56abb9e.mov 0.5 3 1 1
  WIDE=800:720:210:0 prep elephants 78fa9029-IMG_5642.mp4 4.6 2 0.5 0
  WIDE=640:720:310:0 prep ring      6fccee6e-IMG_5645.mp4 0.2 2 0.5 0
fi
if [ -n "$REEL" ]; then # person cutouts for the titles behind the subject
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
