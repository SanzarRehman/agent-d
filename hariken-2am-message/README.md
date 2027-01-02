# The 2 AM message (in progress)

A 30 second vertical video: a customer's message flies through Dhaka at night as a glowing paper plane, and the Hariken lantern catches it. Ends with "No customer will be missed."

- `prompts.json`: the three 10 second parts and the shared look.
- `generate.py`: makes one part per run with Gemini Omni 1.2 Flash. **It costs money.** It refuses to run if the spending limit could be passed, and the notes at the top explain the key.
- Phone text, logo and last line are added later with our own tools, not by the AI.

- `text.js`, `music.py`, `edit.py`: captions, music and sound effects, and the final join. Free to run again.
- `finish.js`: the simple ending used for test 1.
- `parts_360p/`: the four AI parts used in test 2. Each part starts from the last frame of the one before.
- `test/`: test 1 (30 seconds) and test 2 (36 seconds). Both tests together cost about $1.33.

To rebuild test 2: `mkdir t; node text.js t; python3 music.py parts_360p mix.wav; python3 edit.py parts_360p t mix.wav out.mp4`

Status: test 2 done. Next is the 1080p version, if approved.
