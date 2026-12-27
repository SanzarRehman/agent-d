#!/bin/bash
# Rebuild the reel. Needs: node + playwright (chromium), ffmpeg, python3 with numpy + scipy.
set -e; cd "$(dirname "$0")"
[ -d fonts/node_modules ] || (cd fonts && npm install --no-audit --no-fund)
mkdir -p p2f
export S0=${S0:-0} S1=${S1:-1347}   # part 2 frames, 60 per second, frame 0 = 7.0 s
pids=(); for k in 0 1 2 3; do node part2/render.js all $k 4 p2f & pids+=($!); done; for p in "${pids[@]}"; do wait $p; done
python3 snd5.py; python3 mixvo.py vo/bill/m2.mp3
L=$(ffmpeg -hide_banner -nostats -i mix7.wav -af ebur128 -f null - 2>&1 | grep -E "^ +I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.3-($L),2))")
ffmpeg -v error -y -i mix7.wav -af "volume=${G}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=60:level=false,aresample=48000" mix7m.wav
ffmpeg -y -v error -i v3_raw.mp4 -loop 1 -framerate 60 -t 7 -i label.png -framerate 60 -i p2f/%04d.jpg -i mix7m.wav -filter_complex "[1]format=rgba,fade=in:st=6:d=0.12:alpha=1[l];[0][l]overlay=enable='gte(t,6)':shortest=1,trim=0:7,setsar=1,format=yuv420p[a];[2]scale=out_range=tv,setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1[v]" -map "[v]" -map 3:a -t 29.45 -c:v libx264 -crf 17 -preset veryfast -c:a aac -b:a 256k -ar 48000 -movflags +faststart out/reel.mp4
echo done: out/reel.mp4
