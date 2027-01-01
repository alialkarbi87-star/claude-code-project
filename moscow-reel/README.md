# يوم في موسكو

A 48-second vertical reel (1080×1920, 30 fps) cut from 21 photos and 5 clips, plus a 30-second cut.

- `render.py`: shot list, camera moves, colour grade, transitions and Arabic titles
- `music.py`: synthesizes the original 100 BPM soundtrack
- `mask.py`: cuts out the person so big titles can sit behind them (30-second cut)
- `build.sh`: stabilizes the clips, renders in four parallel parts and exports `moscow_reel.mp4`
- `fonts/`: Aref Ruqaa, El Messiri and Anton, under the SIL Open Font License

The original photos and clips, and the finished video, are not in this repository.

## Build

Needs ffmpeg with vidstab, and Pillow with Raqm support for the Arabic text.

    pip install -r requirements.txt
    MEDIA_DIR=/path/to/originals ./build.sh

Add `REEL=short` to build the 30-second version, a faster cut in the Reels/TikTok style. `REEL=full` makes the 44-second cut with the second batch of shots (circus, TSUM, shopfronts). `REEL=smooth` is the calm 96-second version: slow moves, dissolves and per-shot colour correction. `REEL=story` tells the turn from 2026 to 2027 in 37 seconds (`PACE=18` for 48), always in English. `REEL=calm` is the same story in 30 seconds with a steady camera and long dissolves. Add `REEL_LANG=en` to the others for English titles.

The media files must keep the names used in `render.py` and `build.sh`.
Preview single frames with `python render.py p preview.jpg 60 600 1400` once the clips are prepared.

## Year recap with end credits

`recap.sh` builds a 27-second vertical recap (`recap.py`): a wheel of words filled with photos, GOODBYE / WELCOME cards, then film credits beside a picture that changes every half second. Words, pictures and credits are the lists at the top of `recap.py`; the layout is described in `../templates/year-recap.md`.
