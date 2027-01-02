# The 2 AM message (in progress)

A 30 second vertical video: a customer's message flies through Dhaka at night as a glowing paper plane, and the Hariken lantern catches it. Ends with "No customer will be missed."

- `prompts.json`: the three 10 second parts and the shared look.
- `generate.py`: makes one part per run with Gemini Omni 1.2 Flash. **It costs money.** It refuses to run if the spending limit could be passed, and the notes at the top explain the key.
- Phone text, logo and last line are added later with our own tools, not by the AI.

- `finish.js`: adds the last line and logo.
- `test/`: the finished 360p test, 30 seconds, cost about $0.84.

Status: 360p test done. To fix before the full quality version: three hard cuts (tea stall to street, into the bus, bus to flowers), about 3 slow seconds in the empty lane, the owner is seen too late, and the plane flies past the lantern instead of into it.
