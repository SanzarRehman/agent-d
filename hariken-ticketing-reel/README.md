# Hariken ticketing Reel (Mirpur stadium)

32 second vertical Reel, 1080x1920, 24 fps. Product: the new generation of ticketing.

- Final video: `out/hariken_mirpur_ticketing_v3.mp4`
- Stadium footage without text: `out/stadium_clean_no_text.mp4`
- Caption: `CAPTION.md`

## Change the words or effects (minutes)
Edit `ov/text.js` (words) or `comp.py` (effects and timing), then run `bash build.sh`.

## Change the stadium or camera (about 2.5 hours on 4 CPU cores)
`stad.py` is the stadium, `core.py` the 3D tools, `anim.py` the camera and build animation (Blender as a Python module, `bpy`, with scipy).
`python anim.py 720 1280 6 0 676 1` writes the frames to `fr/`.
`osm2.py` made `city.json` from OpenStreetMap data. `music2.py` made the music (fluidsynth with the FluidR3 sound font).

## Keep in every version
Concept demo. Not an official stadium product. Map data © OpenStreetMap contributors (ODbL).
