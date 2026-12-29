#!/bin/bash
# Rebuild the reel from nothing. Slow: about 2-3 hours on 4 CPU cores.
# Needs: ffmpeg, fluidsynth + FluidR3 soundfont (apt: fluidsynth fluid-soundfont-gm), node + playwright (chromium),
#        python with bpy (BPY=...), python with numpy scipy opencv-python mido OpenEXR (PY=...)
set -e; cd "$(dirname "$0")"; B=${BPY:-python3}; V=${PY:-python3}
mkdir -p f f2 mus ov/t ov/e
[ -d ../hariken-reel/fonts/node_modules ] || (cd ../hariken-reel/fonts && npm install --no-audit --no-fund)
$V music.py; (cd ov && M=1 K=0 node r.js all)
$B tower.py x.png 100 100 0; $B flat.py x.png 100 100 0 .45 flat.blend
. ./paths.sh
$B shot.py tower.blend f/A 720 1280 10 .4 0 155 1 "$A" 155 0 0; $B shot.py tower.blend f/F 720 1280 10 .4 0 52 1 "$F" 52 0 0
PB=$B; . ./p2.sh; B_=$B; B=$PB   # room camera paths (bathroom path is also called B)
room(){ $B shot.py flat.blend f2/$1 1080 1920 14 $4 0 $3 $5 "$2" $3 0 0; $B pos.py flat.blend f2/$1p 1080 1920 1 0 0 $3 1 "$2" $3 0 0; }
room L "$L" 109 .5 12; room K "$K" 52 .5 17; room W "$W" 109 .5 12; room B "$B_" 52 .45 17; room O "$O" 52 .7 17; ROOF=1 room T "$T" 103 .95 17
ONLY=18,30,33,39,42,45,54,66 $B shot.py flat.blend f2/W 1080 1920 14 .5 0 109 12 "$W" 109 0 0
$B view.py flat.blend f2/Ov 1080 1920 6 .7 0 52 1 "$O" 52 0 0
for a in "L 109 12" "K 52 17" "W 109 12" "B 52 17" "O 52 17" "T 103 17"; do $V warp.py $a; done
$V asm.py out/reel.mp4; $V shake.py out/reel.mp4
