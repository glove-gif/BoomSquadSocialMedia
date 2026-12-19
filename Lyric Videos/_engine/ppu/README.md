# Power Power Up lyric engine (2026-12-19)

Bright Boom Squad theme on top of the Christmas Classics engine (render.py / vreel.py copied here; vreel cue pulse removed per Aaron's no-pulsing preference).
- prender.py: scenes rays / sky / city / halftone, drifting confetti, small logo, Power Power Up album card (no official album art exists, so the card is built from the logo + Drive "BSB Sprites"), end card. `python3 prender.py render 02 out.mp4`
- pvreel.py: vertical reel configs (REELS["02"] = hand-motions challenge). `python3 pvreel.py render 02 reel.mp4`
- ppin.py (1000x1500 pin), pthumb.py (1280x720), pplan.json (scenes + character events), geomqa.py, psyncqa.py.
- ly/NN.txt curated lines, aligned with align.py onto tr/NN.json (ElevenLabs Scribe). tr/03.json = Squad Groove scribe pass (song held, see LYRIC-LOG).
- Needs spr/ (dance-scout-bsb-0, dance-blastcaptain-bsb-0, dance-gavel-bsb-1, dance-buster-bsb-2, dance-ratchet-bsb-3 from Drive "BSB Sprites"), fonts in /tmp/claude-0/fonts, and an empty plan.json beside render.py.
