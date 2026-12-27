# Hariken Bangla Reel

29.5 s vertical ad (1080x1920, 60 fps). Finished demo: `out/hariken_reel_bn_v6.mp4`.

**Status: demo, awaiting approval.** The voice was made on a free ElevenLabs plan. Before posting, confirm the licence and re-record on a plan that allows commercial use.

Rebuild: `./build.sh` (output `out/reel.mp4`)

| Part | Files |
|---|---|
| Opening, 0-7 s | `comp.py` + `nb/*.jpg` -> `v3_raw.mp4`; label: `label.js` -> `label.png` |
| 7-29.5 s: text, embers, logo | `part2/page.html`, `part2/render.js` |
| 3D burst | `fx/frac.py` (Blender `bpy`) -> `fx/f/*.webp` (converted from PNG) |
| Music and effects | `snd5.py` |
| Voice timing and mix | `mixvo.py`, `vo/` |
| New voice lines | `E=<key> bash tts.sh out.mp3 <voice_id> eleven_v4 "text"` |

Voice IDs: Bill `pqHfZKP75CvOlQylNhV4` (current), Hamim `C92GsxyhucCHBTTFO3p6` (Bangladeshi, paid plan).
Write the brand as `হা-রিকেন` in the voice text, otherwise it may be read as "হ্যারিকেন".
A new voice take needs new cut points (and no reverb on the voice) in `mixvo.py`.

API keys go in environment variables only. Never commit them.
Concept inspired by an Effectus Media ad; no footage from it is used here.
