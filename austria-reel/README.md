# Winter in Austria

A 45-second vertical reel (1080×1920, 30 fps) of Vienna and Salzburg in the snow, in two cuts set to the same music.

- `REEL=family` (default): all the people shots
- `REEL=public`: places only, people seen from behind or far away

`render.py` holds both shot lists, camera moves, grade and titles (English, or Arabic with `REEL_LANG=ar`); `music.py` synthesizes an original waltz; `build.sh` stabilizes the clips, renders and exports `austria_family_en.mp4` or `austria_public_en.mp4`. Fonts come from `../moscow-reel/fonts`. The original photos and clips, and the finished videos, are not in this repository.

## Build

Needs ffmpeg with vidstab, and Pillow with Raqm support for the Arabic text.

    pip install -r requirements.txt
    MEDIA_DIR=/path/to/originals REEL=public ./build.sh

Prepared clips are cached in `fr/`; delete a clip's folder there after changing its `prep` line. Preview the middle of every shot with `python render.py p preview.jpg`.
