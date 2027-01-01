# Loss Aversion

50.5 second paper cut-out Reel, 1080x1920, 24 fps, English voice. The last frame joins the first, so it loops.

- Video: `out/hariken_loss_aversion_reel_v1.mp4`
- The banknote is our own invented design, not a copy of real money.
- Every gain plays two rising notes, every loss the same notes falling and low (`gain` and `loss` in `music.py`).
- "About twice as large" is worded as Kahneman and Tversky's own estimate (2.25, published 1992). Later studies find smaller numbers, so keep that wording.
- `scenes.js` is the story, `paper.js` the paper drawing engine, `render.js` makes the frames (it skips frames already in `f/`), `music.py` the music, sounds and mix. They work as described in `hariken-mind-reel/README.md`.
- `voice.py` records the voice; the ElevenLabs key is read from the environment variable `E` and is never saved here.

The voice was made on a free ElevenLabs plan. Record it again on a paid plan before commercial use.
