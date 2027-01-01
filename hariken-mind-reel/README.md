# Inside the client's mind

50 second paper cut-out Reel, 1080x1920, 24 fps, English voice.

- Video: `out/hariken_mind_reel_v1.mp4`
- `scenes.js` is the story and animation, `paper.js` the paper drawing engine, `render.js` makes the frames (node with playwright).
- `music.py` makes the music, sounds and final mix (fluidsynth). `words.json` holds the time of every spoken word.
- `voice.py` records the voice with ElevenLabs; the key is read from the environment variable `E` and is never saved here.

Test pictures: `node render.js sheet 1,5,10 test.png`. All frames: `node render.js part 0 1`, then join `f/%04d.jpg` with `mix.wav` in ffmpeg at 24 fps.

The voice was made on a free ElevenLabs plan. Record it again on a paid plan before commercial use.
