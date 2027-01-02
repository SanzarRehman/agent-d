# Cognitive Dissonance

57.5 second paper cut-out Reel, 1080x1920, 24 fps, English voice. The last frame joins the first, so it loops.

- Video: `out/hariken_cognitive_dissonance_reel_v3.mp4`. Version 1 told the 1959 dollar experiment in the middle; it was too complex, so version 2 uses expensive shoes that hurt. Version 3 has a new client part, "You paid HOW much?!", because "doubt" and "reason" were not relatable. Older versions are in the git history.
- Running joke: a nose grows with every lie, with a slide whistle (`whistle` in `music.py`). The music is out of tune when two thoughts don't match and resolves when the belief changes.
- The banknotes are our own invented design, not copies of real money.
- `scenes.js` is the story, `paper.js` the paper drawing engine, `render.js` makes the frames (it skips frames already in `f/`), `music.py` the music, sounds and mix. They work as described in `hariken-mind-reel/README.md`.
- Voice: `voice.py` recorded version 1 (`vo_v1.wav`, `words_v1.json`); `voice_middle.py` records the shoe story and puts it between the old start and end, which gives `vo_v2.wav` and `words_v2.json`; `voice_end.py` records the client part and the ending, which gives `vo.wav` and `words.json` (the ends of a few words before pauses were then shortened by hand). The ElevenLabs key is read from the environment variable `E` and is never saved here.

The voice was made on a free ElevenLabs plan. Record it again on a paid plan before commercial use.
