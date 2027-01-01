# Cognitive Dissonance

55.5 second paper cut-out Reel, 1080x1920, 24 fps, English voice. The last frame joins the first, so it loops.

- Video: `out/hariken_cognitive_dissonance_reel_v1.mp4`
- Running joke: a nose grows with every lie, with a slide whistle (`whistle` in `music.py`). The music is out of tune on "don't match" and resolves on "the belief moves".
- The banknotes are our own invented design, not copies of real money.
- The $1 / $20 story is Festinger and Carlsmith, 1959. A 2024 study with 39 labs did not confirm a related classic test of the idea, so tell it as a story, not as final proof.
- `scenes.js` is the story, `paper.js` the paper drawing engine, `render.js` makes the frames (it skips frames already in `f/`), `music.py` the music, sounds and mix. They work as described in `hariken-mind-reel/README.md`.
- `voice.py` records the voice; the ElevenLabs key is read from the environment variable `E` and is never saved here.

The voice was made on a free ElevenLabs plan. Record it again on a paid plan before commercial use.
