#!/bin/sh
# Cut the raygun v3 film and logo down for the website's boot screen.
#
#     sh branding/export_web_v3.sh [_5s|_10s|""]     # -> work/public/branding/
#
# The film is one of the 1080p cuts at a smaller bitrate: the 5 second one, or
# the 10 second ("_10s") or the full 15 ("") if asked. Visitors get five seconds
# to load it (work/src/intro.ts), so small counts. Needs ffmpeg and pillow.
set -e
CUT=${1-_5s}
cd "$(dirname "$0")"
OUT=../work/public/branding
ffmpeg -v error -y -i raygun3d/out/film/heavy_photon_logo_film$CUT.mp4 \
  -c:v libx264 -preset slower -crf 23 -aq-mode 3 -refs 4 -level 4.1 -pix_fmt yuv420p \
  -c:a aac -b:a 128k -movflags +faststart "$OUT/heavy-photon-film.mp4"
python3 - "$OUT" <<'P'
import sys
from PIL import Image
im = Image.open("png/raygun-v3-cyan.png").convert("RGBA")
im = im.crop(im.getchannel("A").getbbox())
for w in (840, 1680):
    im.resize((w, round(w * im.height / im.width)), Image.LANCZOS).save("%s/heavy-photon-raygun-%d.png" % (sys.argv[1], w), optimize=True)
P
ls -l "$OUT"
