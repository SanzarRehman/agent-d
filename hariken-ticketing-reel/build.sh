#!/bin/bash
# Re-make the Reel from the clean stadium footage (no 3D render needed). Run from this folder.
# Needs: python3 with opencv-python and numpy, node with playwright, ffmpeg.
set -e
mkdir -p fr; [ -f fr/0675.png ] || ffmpeg -v error -y -i out/stadium_clean_no_text.mp4 -start_number 0 fr/%04d.png
node ov/text.js
python3 comp.py v 0 190 & python3 comp.py v 190 370 & python3 comp.py v 370 550 & python3 comp.py v 550 765 & wait
for a in 0000 0190 0370 0550; do echo "file part_$a.mp4"; done > parts.txt
ffmpeg -v error -y -f concat -i parts.txt -i mus/music.wav -map 0:v -map 1:a -c:v libx264 -crf 17 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -af volume=-2.5dB -t 31.875 -movflags +faststart out/reel_new.mp4
