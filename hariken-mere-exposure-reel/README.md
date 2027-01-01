# The Mere Exposure Effect

49.5 second paper cut-out Reel, 1080x1920, 24 fps, English voice. The last frame joins the first, so it loops.

- Video: `out/hariken_mere_exposure_reel_v1.mp4`
- The orange square appears exactly 11 times before the reveal: opening, clock hand, television, name badge, three cards, question mark, behind the mask, book, inside the head. A 3-note tune plays each time (`SEEN` in `music.py`). Keep this count true if scenes change.
- `scenes.js` is the story, `paper.js` the paper drawing engine, `render.js` makes the frames, `music.py` the music, sounds and mix. They work as described in `hariken-mind-reel/README.md`.
- `voice.py` records the voice and `fixname.py` re-records the sentence with the name Zajonc (said "Zye-unts"). The ElevenLabs key is read from the environment variable `E` and is never saved here.

The voice was made on a free ElevenLabs plan. Record it again on a paid plan before commercial use.
