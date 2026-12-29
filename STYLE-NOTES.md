# Boom Squad Style Notes

> **READ FIRST (Aaron, Dec 20 2026): `BOOM-SQUAD-RULES.md` at the repo root.** Rule 1: sung lyrics only from the DistroKid albums (Christmas Classics Vol. 1, Power Power Up, Lullaby Songs Vol. 1); every other track instrumental only (`music/instrumentals/`). Rule 2: one smooth, solid, clean black outline on every sprite, no outline or glow halo on effects (shields, glows, bursts); load art only with `bsb-sprite-refs/tools/sprite_layer.py`, QA with `bsb-sprite-refs/tools/qa_zoom.py` before scheduling.

Art rules for every Boom Squad and BSB graphic, reel, video, thumbnail and pin.

## Groups and overlap (Aaron, Dec 17 2026)

> "When stacking heroes visually, don't cover up too much of another one's face."

- When heroes are grouped or overlap, never cover another hero's face. Eyes, goggles and mouth stay fully visible.
- Overlap only at shoulders, arms or legs.

## Heights (Aaron, Dec 17 2026)

> "Gavel is a bit taller than all, Scout and Ratchet are shorter than the rest, and Baboom and Buster are the same height. Base this on nose height."

Measure by NOSE height, with everyone standing on the same ground line:

1. Blast Captain (adult): about 1.3x the kids
2. Gavel: a bit taller than the other kids
3. Baboom and Buster: the same height
4. Scout: shorter than Baboom and Buster
5. Ratchet: the shortest

Scale sprites so their nose lines follow this order before placing them.

## Standing rules (unchanged)

- Sprites only from the Drive folder "BSB Sprites" (never the _old-versions or _not-in-icloud subfolders).
- Every visible hand: 1 thumb + 3 fingers.
- Robo-Blast Captain is a villain, never Blast Captain.
- Baboom never has a cape.
- No stray white lines, noisy outlines or bad speech-bubble tails. No real faces.

## Jesus (Aaron, Dec 19 2026)

> "I've got the BSB sprites of Jesus that you can add into all these reels and show lots of images and animations of Jesus."

JESUS (Aaron's request, Dec 19 2026): feature the BSB Jesus sprites often across Boom Squad content: lyric videos and song reels (especially worship and Christmas songs), morning posts (Bible verse graphics, Sunday verse cards, character cards), hero reels (Bible verse moments, mini-stories that point to Jesus) and episodes. Use only the official BSB Jesus sprites from Drive 'BSB Sprites' (*-jesus-bsb*.png; check BSB-Jesus-Sheet.png for canon) and animate them simply by cycling the -0..-3 frames (walk, pray, dance, react, water = walking on water). Portray Jesus reverently and warmly: kind, joyful, the hero the Squad looks up to; never as a joke, never in slapstick or fighting scenes, never as a villain's target, never with a 'superpower' gag. Pair Jesus images with a verbatim ESV verse when a verse is shown. Same art rules as the rest of the Squad: no stray lines or noisy outlines, never cover his face, keep him at adult scale in a group (about 1.3x the kids, like Blast Captain).

- Files: base-, walk-, run-, dance-, pray-, react-, sp-, water-jesus-bsb*.png, BSB-Jesus-Sheet.png (character sheet), Jesus-BSB-sprites-overview.jpg. Master copy: iCloud "Boom Squad Web starter graphics 08.06.26/assets/BSB/Jesus/" (42 files).
- Some files are 2x2 sprite sheets on a magenta background: key out the magenta and use one frame.
- If the Jesus files are not in the Drive "BSB Sprites" folder yet, skip Jesus for that run; never draw or generate him.

## Character voices (Aaron, Dec 20 2026)

> "For all of the Boom Squad reels ... right now none of them have voices, but you can utilize all the Boom Squad voices that I have set up in ElevenLabs ... add those in. That would really make them stand out a lot more, to hear the actual character voices, because they're very short lines that they say. They don't talk all the time."

Official ElevenLabs voices (Aaron's own; generate with creative_generate_speech, generations_count 1):

| Character | Voice ID |
|---|---|
| Baboom | WGK1NRgYR0PbBClMkH5f |
| Buster | PRWRVe8T7uGJBmViuA2a |
| Scout | dzq1XyqrpxKxFYH869w2 |
| Ratchet | Eloy7nJ6QFqfWy6UIHEk |
| Gavel | vn7I84inh8FT8ksP3qty (v2, newest; older alt ITxXRNkVtKZKIGuvG7cN) |
| BeBot | aIrSGkTu8rKcznFdSx61 (v2, newest; older alt GndZt58dFihgzboWVVSK) |
| Blast Captain | Lb94B3OMuZzAaZdVGrX0 |

Rules:
- Keep it light: 1 to 3 very short lines per reel or video post (a hook, a reaction, a sign-off like "Power up!"), each under about 8 words, never constant talking.
- Only the character on screen speaks. BeBot lines may include "Beep boop!".
- Show every spoken line as a matching caption or speech bubble with a correct, attached tail pointing at the speaker (never over a face).
- Duck the music under the voice (about -6 dB), keep the voice clearly on top; overall -14 LUFS.
- Jesus never gets a generated voice (show Scripture as text instead). Villains (Vylex, No-Bots) have no official voice, so they don't speak.
- Song lyric videos: voices only in a short intro or outro, never over the singing.
- Credits (updated Dec 29 2026, after the reset to ~124,000): voices are a priority now. Up to about 3,000 credits per run for Boom Squad voices; reuse a line's audio when a line repeats; only skip voices if remaining credits would fall below 10,000, and say so.
- Heroes of the Bible book posts still need Aaron's approval before scheduling.
- Sample: Samples/voiced-sample-2026-12-20.mp4 (Christmas Bell Rescue reel with a Gavel line and a Scout line).

## Clean outlines and instrumental music (Aaron, Dec 20 2026)

> "the black stroke around scout is really sketchy and messy ... there's an outline around the blue things that blast captain is shielding up in front of him" / "only the BOOM SQUAD album songs that we've got from that are on distro kid are allowed to have lyrics in them"

- Every sprite: ONE smooth, solid, clean black outline. Effects and props (energy shields, glows, bursts, sparks, beams, smoke) never get a stroke, outline or glow halo.
- Art goes through `bsb-sprite-refs/tools/sprite_layer.py` (no engine adds its own stroke); QA with `bsb-sprite-refs/tools/qa_zoom.py` at 3x before scheduling.
- Music with singing only from the DistroKid albums; everything else instrumental (`music/instrumentals/README.md`).
- Full text: `BOOM-SQUAD-RULES.md`.
