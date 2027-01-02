# The 2 AM message

A 36 second vertical video. At 2 AM a customer's message leaves the phone as a glowing paper plane and flies through Dhaka. The shop owner is asleep, so the Hariken lantern catches it. Ends with "No customer will be missed."

- `final/`: the finished 1080p video. `CAPTION.md`: the post text.
- `parts_1080p/`: the four parts made with Gemini Omni 1.2 Flash, plus the test 1 video, used only for its sound. Each part starts from the last picture of the one before.
- `prompts.json`: all prompts. The final used `v2` parts 1 to 4 with `v3_style`.
- `generate.py`: makes one part per run. **It costs money** and refuses to run if the spending limit could be passed. The notes at the top explain the key.
- `text.js`, `sound_full.py`, `lens.py`, `edit_full.py`: captions, soundtrack and final join. Free to run again. The soundtrack is cut only from sound made by Gemini.
- `test/`, `parts_360p/`, `sound.py`, `edit.py`, `finish.js`: the two cheap 360p tests.

Rebuild the final: `mkdir t; node text.js t; python3 sound_full.py parts_1080p mix.wav; python3 edit_full.py parts_1080p t mix.wav out.mp4`

Version 2: the sleeping owner looked too sharp and artificial, so `lens.py` keeps the plane, lantern and phone in focus and makes the man and shelves softly out of focus. Lesson: soften the start picture before using it at 1080p, or the picture is sharpened twice.

Total cost by the usage numbers: about $5.91, including both tests, one sharpening try and one rejected redo of part 4.
