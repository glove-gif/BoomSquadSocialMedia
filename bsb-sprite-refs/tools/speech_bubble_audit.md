# Speech bubble and sprite audit (Dec 12 2026)

Every reel and image post in this repo from Nov 12 to Dec 11 2026 (38 reels, 61 image posts), graded against bsb-sprite-refs/tools/speech_bubble.md and Aaron's Dec 11 clean-art rule. Reels were checked frame by frame every 0.5 s with 3x crops of every bubble and close-up sprite.

Totals: 99 files, 108 speech bubbles audited, 83 failed; 64 sprite problems (stray lines, slivers, noisy outlines).

Most common bubble faults: tail does not point at the speaker's mouth or stops far from it (bubble parked far from the speaker), long thin needle or sliver tails, tails with no outline or a seam at the base, bubbles inside the top 220 px or bottom 420 px unsafe zones, and bubbles sitting on the speaker's head. Most common sprite faults: Scout's speckled gray/white outline halo (the old Scout sprites), crop-edge lines and leftover fragments in leg/arm gaps, fuzzy green or gray fringe on Vylex and No-Bot art.

Files marked QUEUED are scheduled to post (BoomSquad profile).

## TheBoomSquad-Baboom-BeBot-BlastCaptain-ChristmasCocoaStandReel-WithMusicVertical-SocialMedia-v1_2026-12-04.mp4 (QUEUED): PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: No speech bubbles (captions and SFX only). Sprites checked at 2-3x incl. Vylex closeups and smoking minion at 14.0 (smoke is intended): clean.

## TheBoomSquad-Baboom-Scout-Gavel-BSBSnowmanDisguiseReel-WithMusicVertical-SocialMedia-v1_2026-12-05.mp4 (QUEUED): FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 10.0-11.0 | bubble | Vylex: "UH... THE SNOWMAN DID IT!" | FAIL | Tail outline is a hairline, not the bubble stroke weight; tip slants down-right away from Vylex mouth and stops ~530 px above it; text padding tight on first line |
| 6.0-6.5 | sprite | Gavel | FAIL | Small stray dark fragment beside his fist/boot (x~805,y~1560) on the red panel |

Notes: "A LIE IS JUST A DISGUISE" is a caption box, not counted. One speaker bubble fails the tail rule; minor stray speck.

## TheBoomSquad-BeBot-Buster-Baboom-BSBChristmasBellsReel-WithMusicVertical-SocialMedia-v1_2026-12-03.mp4 (QUEUED): PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: No speech bubbles (captions and SFX bursts only). Sprite edges checked at 2-3x (Vylex, Buster, Baboom, BeBot, minions): clean.

## TheBoomSquad-BlastCaptain-Scout-BeBot-ChristmasCountdownClockReel-WithMusicVertical-SocialMedia-v2_2026-12-09.mp4 (QUEUED): FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.0-2.3 | bubble | Vylex: "NO MORE WAITING..." | FAIL | Bubble jammed directly under the title banner (touches its gold rule) and sits on top of Vylex's head; tail is a tiny white sliver tucked into his hair/visor, not a wedge pointing at the mouth |
| 2.5-3.0 | bubble | Vylex: "NO CHRISTMAS!" | FAIL | No tail at all; bubble covers the top of Vylex's hair/head (sits on the head instead of beside it) |
| 5.5-6.0 | bubble | Scout: "I CAN'T WAIT! LET'S GO NOW!" | PASS | Filled joined wedge, length about 0.5x bubble height; at 5.5 s it aims at empty space right of Scout while she runs in, by 6.0 s it lands on her hair. Acceptable |
| 7.0-7.5 | bubble | Scout: "OOF!" | PASS | Short filled wedge, joined; base slightly wide (about 40% of bubble height) and aims at top of her head rather than mouth. Minor |
| 8.0-10.0 | bubble | Blast Captain: "WAIT FOR IT, SCOUT..." | FAIL | Bubble parked on the clock face far above the speaker; tail is a narrow needle about 0.9x bubble height that ends on the clock about 250-300 px above Blast Captain's head, not near his mouth |
| 2.0-3.0 | sprite | Vylex | FAIL | Ghost disc: a faint magenta circle with a dark ring sits behind Vylex's left shoulder pad (viewer right, about x 700-850, y 680-850), a leftover shape not part of the sprite |
| 5.5-7.5 | sprite | Scout | FAIL | Noisy outline: speckled gray/white dotted halo around Scout's hair and body outline instead of one clean stroke (clear at 3x, visible as a dotted edge at normal size) |
| 8.0-10.0 | sprite | Blast Captain / BeBot | FAIL | Blurry smeared fragments: orange/brown/purple smear directly above Blast Captain's head under the clock, and at 9.0-10.0 teal shards, a pink block and green wedge smeared around the BeBot TIMING IT badge; reads as a broken render |
| 13.0-17.5 | sprite | Scout | FAIL | White smear streak extends off the right side of Scout's goggles beyond her face outline (also seen 8.0-10.0) |

Notes: Vylex bubbles at 2.0 and 2.5 s fail (sliver tail, no tail, on his head); Blast Captain bubble 8-10 s fails (needle tail ending far from speaker). Scout noisy outline, Vylex ghost disc, smeared fragments around Blast Captain/BeBot timer. Also 3.0 s clock-hand wipe draws a red line down Vylex's face for a few frames (transition, minor).

## TheBoomSquad-Buster-Gavel-BlastCaptain-BSBChristmasPlayReel-WithMusicVertical-SocialMedia-v1_2026-12-10.mp4 (QUEUED): FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.0-4.0 | bubble | Vylex: "NO PLAY, NO CHRISTMAS!" | FAIL | Bubble top at about y 176-204, inside the top 220 px safe zone; tail tip lands on Vylex's hair spikes, about 500 px from his mouth |
| 4.5-5.5 | bubble | Buster: "SQUAD, SAVE THE SHOW!" | FAIL | Bubble floats far above Buster (bubble bottom about y 820, his head at about y 1240); short tail stops about 360 px above his hair, not pointing at his mouth. Move bubble toward speaker |

Notes: Both bubbles fail (top safe area; bubble far from speaker). Sprites have clean white sticker outlines; white lines crossing characters at 10.0 s are intentional speed lines.

## TheBoomSquad-Buster-Scout-Baboom-ChristmasLostLambReel-WithMusicVertical-SocialMedia-v1_2026-12-06.mp4 (QUEUED): FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 0.0-0.5 | bubble | Lamb: "BAAA!" | FAIL | Tail is a thin needle sliver with hairline outline; tip touches the wool, not the lamb mouth (face is on the left) |
| 10.0-10.5 | bubble | Buster: "LETS GO FIND IT!" | FAIL | Tail is a thin sliver pointing down-left away from Buster mouth, stops ~300 px short; text nearly touches bubble edges (padding under 0.6x font) |
| 11.5-12.0 | bubble | Lamb: "BAA..." | FAIL | Thin sliver tail pointing at wool not face; at 12.0 the BLOCKED! burst overlaps the bubble left edge; text not centred |
| 9.0-11.0 | sprite | Scout | FAIL | Noisy outline: dark speckled/dashed halo around entire sprite, clearly visible at normal size |

Notes: All three bubbles use the old thin-sliver tail style; Scout sprite in the fence scene has a dirty halo.

## TheBoomSquad-Gavel-Buster-Ratchet-ChristmasCardRescueReel-WithMusicVertical-SocialMedia-v1_2026-12-04.mp4 (QUEUED): FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 5.5 | sprite | Vylex minion (bot) | FAIL | Sprite fragment rendered outside the photo card over the black border and candy-stripe frame at right edge (x~1040,y~540) |
| 5.5 | sprite | Ratchet | FAIL | Sprite fragment (dark blob/hand) poking outside the lower card over the left white border and stripes (x~40,y~1250) |

Notes: No speech bubbles. Only problems are transient sprite slivers crossing the photo-card borders at 5.5s; all other sprites clean. Minor, fix if re-rendering.

## TheBoomSquad-Gavel-Ratchet-BlastCaptain-ChristmasToyFactoryReel-WithMusicVertical-SocialMedia-v2_2026-12-07.mp4 (QUEUED): FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 15.5-17.5 | sprite | Blast Captain | FAIL | Final group shot: blurred white/gray smudge behind Blast Captain's head and ragged cut edges with leftover gray/blue fragments around his raised hand and right shoulder (bits of another frame) |
| 5.0-6.5, 13.5-14.5 | sprite | Blast Captain | FAIL | Smeared blurry fragments next to the sprite: gray/purple blur behind his head at 5.0 s and a blurred red/gray/white hexagon shape behind his boots at 14.0 s |

Notes: No speech bubbles (caption plates and SFX only). Gavel, Ratchet, Vylex outlines clean at 3x. Blast Captain has smeared fragments in the shield shots and in the final group pose.

## TheBoomSquad-Gavel-Scout-Buster-ChristmasGingerbreadTownReel-WithMusicVertical-SocialMedia-v1_2026-12-11.mp4 (QUEUED): FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 6.5-8.0 | sprite | Scout | FAIL | Noisy outline: dotted gray/white speckled halo around Scout's hair and body (fight shot) |
| 12.0-17.5 | sprite | Scout | FAIL | Noisy outline: same dotted speckled halo around Scout in the final group shot (left character), visible next to clean Gavel and Buster |

Notes: No speech bubbles (title plates and captions only). Scout sprite has a speckled dotted outline in both scenes; Gavel, Buster, Vylex clean.

## TheBoomSquad-Ratchet-Baboom-Gavel-BSBChristmasDinnerRescueReel-WithMusicVertical-SocialMedia-v1_2026-12-10.mp4 (QUEUED): PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: No speech bubbles (captions only). Sprite outlines clean. Minor: at 7.5-8.0 s a camera shake shows a black bar along the left and top frame edge; at 13.5 s Ratchet's hair peeks in at the bottom edge before he jumps in (entrance).

## TheBoomSquad-Scout-Gavel-BeBot-ChristmasTreeLightingJoyReel-WithMusicVertical-SocialMedia-v1_2026-12-04.mp4 (QUEUED): FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 3.0-4.0 | bubble | Vylex: "NO LIGHTS! NO JOY! HA HA HA!" | FAIL | Bubble top edge at y~195 inside top 220 px unsafe zone; tail tip overlaps Vylex hair and points at top of head, not mouth; tail right edge has no outline (not one merged stroke) |
| 0.0-2.0 and 8.5-9.0 | sprite | Scout | FAIL | Noisy outline: ragged dashed white/gray speckled halo around hair and body outline |
| 9.5-19.5 | sprite | Scout | FAIL | Glitchy black/white pixel speckle patch on her left fist (group pose, also end cards) |

Notes: Villain bubble breaks top safe area and tail rule; Scout sprites have speckled halo and a fist pixel artifact.

## TheBoomSquad-Scout-Ratchet-BeBot-BSBChristmasExpressReel-WithMusicVertical-SocialMedia-v1_2026-12-08.mp4 (QUEUED): FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.5-4.0 | bubble | Vylex: "EVERY GIFT ON THIS TRAIN IS MINE!" | FAIL | Tail tip lands on Vylex's helmet above the visor (overlaps the head, about 150 px above the mouth); left side of the tail has no black outline, jagged pixel edge, so the outline is not one clean merged stroke |
| 10.0-10.5 | bubble | Ratchet: "DON'T GIVE UP, SCOUT!" | FAIL | Bubble sits over the train door far from Ratchet; tail ends on the door frame about 450-500 px from his mouth; small seam/step where the bubble outline meets the tail base |
| 0.0-0.5 | sprite | Vylex minion robot | FAIL | Stray white outline fragment: a white-outlined hole shape between the robot's arm and leg (leftover sticker outline inside the sprite) |
| 14.0-15.5 | sprite | BeBot | FAIL | Small white outlined fragment under BeBot's chin beside his fist (stray outline piece); minor |

Notes: Both bubbles fail (Vylex tail on helmet with broken outline; Ratchet bubble far from speaker). Scout, Ratchet outlines clean. Minor stray outline fragments on the minion robot (0.0 s) and BeBot (15 s).

## TheBoomSquad-Baboom-HolidayAdventJoyPost-Square-SocialMedia_2026-12-07.png (QUEUED): PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: No bubbles. Baboom sticker outline clean at 3x, no stray lines.

## TheBoomSquad-BeBot-ChristmasHopePost-Square-SocialMedia_2026-12-07.png (QUEUED): FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | sprite | BeBot (small sticker) | FAIL | Small BeBot sticker at bottom right is tucked under the verse card: top of his head and antenna are cut off by the card edge |

Notes: No bubbles. Main BeBot outline clean. Small sticker head hidden behind the verse card (layout).

## TheBoomSquad-Buster-BSBChristmasWithUsPost-Square-SocialMedia_2026-12-07.png (QUEUED): FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | sprite | Buster | FAIL | Stray mark: a tiny white/blue bracket-shaped fragment floating right of Buster's ear, just left of his raised fist (about x 355, y 430); also the gap between his legs is filled white with a thin ghost inner outline (doubled stroke) |

Notes: No bubbles. Small stray fragment near the raised fist and doubled outline in the leg gap; rest of the outline clean.

## TheBoomSquad-Ratchet-ChristmasGloryPost-Square-SocialMedia_2026-12-07.png (QUEUED): PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: No bubbles. Main Ratchet outline clean. Minor: small hoverboard sticker has white-filled gaps and slightly ragged white edge at the spark tips, acceptable at normal size.

## TheBoomSquad-Baboom-BeBot-Scout-ChristmasSnowGlobeReel-WithMusicVertical-SocialMedia-v1_2026-11-30.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.5-3.5 | bubble | Vylex: "SHE'S MY SOUVENIR NOW!" | FAIL | bubble outline top at about y215, inside top 220 px safe area; width 85.5% (at the limit); tail is a clean short filled wedge but points straight down into empty space, tip about 560 px above Vylex's mouth, not at the mouth (bubble not moved toward speaker) |
| 6.0-7.5 | bubble | Scout: "GET ME OUT!" | FAIL | bubble top at about y187, inside top 220 px safe area; tail clean wedge but tip stops about 450 px above Scout's face and the HANG ON bubble sits between tail and speaker |
| 7.0-7.5 | bubble | Baboom: "HANG ON, SCOUT!" | FAIL | tail points down into the snow globe at Scout's hair (the listener), not at Baboom's mouth at lower left; bubble otherwise clean and in safe area |
| 8.0-9.5 | bubble | Vylex: "SHE'S STUCK FOREVER!" | FAIL | bubble top at about y176, inside top 220 px safe area; tail clean wedge but angles down-left toward the energy blast, not at Vylex's mouth (mouth is right of and about 220 px below the tip) |
| 11.5 | sprite |  | FAIL | screen-shake shifts the frame leaving a visible black strip about 20 px wide along the right edge and bottom edge |

Notes: All bubble tails are well-formed short filled wedges with merged outlines, but they are drawn straight down at a fixed spot regardless of speaker; three bubbles sit in the top 220 px. Character outlines clean in close-ups (Baboom, BeBot, Vylex, group end card).

## TheBoomSquad-Baboom-Gavel-BlastCaptain-ChristmasStarReel-WithMusicVertical-SocialMedia-v1_2026-11-23.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.5-4.0 | bubble | Blast Captain: "SQUAD, GET THAT STAR!" | PASS | tailless caption-style dialogue box (navy fill, gold outline); inside safe area (top about y285), 2 lines centred, width about 51%; no tail so speaker attribution relies on context |
| 8.5-9.5 | bubble | Baboom: "I'M SCARED..." | FAIL | tailless caption box; text sits in the top of the box (about 20 px top padding vs about 75 px bottom), visibly off-centre; no tail, and placed above grinning Vylex so a viewer may read it as Vylex's line |
| 10.0-11.0 | bubble | Blast Captain: "FEAR NOT, SQUAD!" | PASS | tailless caption box; in safe area, centred 2 lines |
| 11.5-12.5 | bubble | : "GOD IS WITH US! / ISAIAH 41:10" | PASS | tailless caption box; in safe area, centred |
| 15.5-16.5 | bubble | : "STAR BACK ON TOP!" | PASS | tailless caption box; in safe area, centred 2 lines |
| 17.0-17.5 | bubble | : "JOY TO THE WORLD!" | PASS | tailless caption box; in safe area, centred 2 lines |

Notes: This reel uses tailless navy/gold caption boxes for dialogue rather than tailed speech bubbles, so tail rules do not apply; all boxes inside safe area. Only I'M SCARED... fails (off-centre text, ambiguous speaker). Sprites (Blast Captain, Baboom, Gavel, Vylex, drones) clean; Vylex at 19.5 s end-card crossfade shows a ghosted loop-back of the opening title, a transition not a sprite fault.

## TheBoomSquad-BeBot-Baboom-BlastCaptain-ChristmasGiftTrapReel-WithMusicVertical-SocialMedia-v1_2026-12-02.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.5-3.5 | bubble | Vylex: "EVERY SHINY GIFT IS A NO-BOT TRAP!" | FAIL | bubble outline top at about y135, well inside top 220 px safe area; tail is a clean short filled wedge (0.26x bubble height, merged outline) pointing down at Vylex's hair, tip about 350 px above his mouth |
| 13.0-13.5 | bubble | Vylex: "CURSES!!" | FAIL | single line of text sits in the top of the bubble (about 20 px top padding vs about 80 px bottom), visibly off-centre; tail points straight down into empty space, Vylex's mouth is about 180 px right and 460 px below the tip |

Notes: Tails are well-formed short filled wedges with merged outlines; failures are placement (top safe area), off-centre text, and tails not aimed at the mouth. Gift tags, THANK YOU card and title text are not bubbles. Sprites (BeBot, Baboom, Blast Captain, Vylex, drones) clean in close-ups and 3x crops. Minor: during the 7.0 s wipe the lower red striped background shows a brief vertical seam at x about 232 (transition frame only, not counted).

## TheBoomSquad-BeBot-Baboom-BlastCaptain-ChristmasGiftTrapReel-WithMusicVertical-SocialMedia-v2_2026-12-02.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.5-3.5 | bubble | Vylex: "EVERY SHINY GIFT IS A NO-BOT TRAP!" | FAIL | identical to v1: bubble outline top at about y135, inside top 220 px safe area; tail clean short wedge but tip about 350 px above Vylex's mouth |
| 13.0-13.5 | bubble | Vylex: "CURSES!!" | FAIL | identical to v1: text sits high in the bubble (unbalanced padding); tail points straight down, not at Vylex's mouth (about 180 px right, 460 px below tip) |
| 7.0-8.5 | sprite | drone | FAIL | No-Bot drone (lower panel, right) has its left thruster flame clipped by the sprite crop box: hard straight vertical and horizontal edges cut through the pink flame |

Notes: v2 swaps in human Blast Captain but keeps both v1 bubbles unchanged (same geometry and faults). New sprite fault: clipped thruster flame on the drone. Blast Captain's blue energy aura on the trailing arm is a deliberate glow, not flagged. Other sprites clean.

## TheBoomSquad-BeBot-Gavel-Buster-PeacemakerReel-WithMusicVertical-SocialMedia-v1_2026-11-13.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.5-4.5 | bubble | Gavel: "I SHOULD LEAD THE SQUAD!" | FAIL | long needle tail: 330 px (1.53x bubble height), tapering to a thin spike rather than a short wedge; tip stops at top of hair about 290 px above the mouth |
| 5.5-7.0 | bubble | Buster: "NO WAY! I SHOULD!" | FAIL | long needle tail: 330 px (1.41x bubble height), thin spike; tip about 310 px above Buster's mouth |
| 7.5-9.5 | bubble | Vylex: "THEY'RE SPLIT UP! NO-BOTS... ATTACK!" | FAIL | long needle tail: 295 px (1.40x bubble height), thin spike angled down-left; tip about 300 px above Vylex's mouth |
| 12.0-13.0 | bubble | BeBot: "STOP FIGHTING! WE'RE A TEAM!" | FAIL | long needle tail: 350 px (1.49x bubble height) stretching down across the scene to BeBot's antenna; tip about 210 px above his mouth |
| 13.5-14.0 | bubble | Gavel: "SORRY, BUSTER!" | FAIL | needle tail 195 px (1.24x bubble height), thin spike; tip about 330 px above Gavel's mouth |
| 14.5-15.5 | bubble | Buster: "ME TOO, GAVEL!" | FAIL | long needle tail: 285 px (1.62x bubble height), thin spike; tip about 380 px above Buster's mouth |
| 10.0-13.0 | sprite | Gavel, Buster | FAIL | battle scene sprites have a soft light-gray halo outside the black outline on the boots (most visible on Gavel's white soles against dark red, with speckled gray fringe); edges look fuzzy rather than one clean stroke |

Notes: Every bubble uses the old long, thin, spike-shaped tail (1.24x to 1.62x bubble height) that stops far above the speaker's mouth, the same fault as the known Vylex example. Bubble bodies are fine: rounded, inside safe area, 2 lines, centred. Yellow horizontal line at 12-13 s is BeBot's deliberate barrier effect, not a stray line. Close-ups at 13.5-15.5 s and end card clean.

## TheBoomSquad-BeBot-Scout-Buster-Gavel-ChristmasExpressReel-WithMusicVertical-SocialMedia-v1_2026-11-22.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 10.5 | sprite | Scout, Gavel, Buster, BeBot | FAIL | HEAVE-HO lineup: each hero's yellow glow is clipped to the sprite's rectangular bounding box, leaving four visible hard-edged rectangles (glow cut off along straight vertical and horizontal edges, e.g. BeBot box x815-1040, y1385-1730) |

Notes: No speech bubbles: dialogue is set as captions (BEBOT: ..., VYLEX: ...) and name tags. Character intro close-ups (BeBot, Buster, Scout, Gavel), Vylex shield shot and end group are clean. One sprite fault: rectangular clipped glow boxes in the 10.5 s lineup. Speed lines and the blue/yellow strike lines at 11.5 s are deliberate effects.

## TheBoomSquad-BlastCaptain-Baboom-ChristmasIceRinkReel-WithMusicVertical-SocialMedia-v1_2026-12-02.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.5-4.0 | bubble | Vylex: "NOBODY STANDS ON MY ICE!" | FAIL | bubble top at about y128, inside top 220 px safe area; tail is a clean short filled wedge (about 70 px) but tip stops in empty space at Vylex's hair spikes, about 400 px above his mouth |
| 12.5-13.0 | bubble | Vylex: "WHOA-OA-OA!" | FAIL | single line sits high in the bubble (about 25 px top padding vs about 70 px bottom), off-centre; tail tip lands on the Christmas tree star, about 650 px above Vylex's mouth and pointing at the tree, not the speaker |
| 13.5 | bubble | Vylex: "CURSES!!" | FAIL | text sits high in the bubble (unbalanced padding); tail points straight down at the tree star while Vylex lies at the bottom right about 1000 px away; does not point at the mouth |

Notes: Tail shapes are well-formed short filled wedges with merged outlines, but all three are fixed centre-bottom tails that do not aim at Vylex's mouth; NOBODY STANDS bubble also crowds the top safe area, and single-line bubbles have off-centre text. Sprites clean at 3x (Baboom, armored Blast Captain, mech, Vylex). Note: the 4.5 s INSTANT REPLAY card labels the purple armored figure BLAST CAPTAIN.

## TheBoomSquad-BlastCaptain-Baboom-ChristmasIceRinkReel-WithMusicVertical-SocialMedia-v2_2026-12-02.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.5-4.0 | bubble | Vylex: "NOBODY STANDS ON MY ICE!" | FAIL | same as v1: bubble top at about y134, inside top 220 px safe area; short clean wedge tail but tip stops at Vylex's hair spikes about 400 px above his mouth |
| 12.5-13.0 | bubble | Vylex: "WHOA-OA-OA!" | FAIL | same as v1: single line sits high in the bubble (unbalanced padding); tail points at the tree star, about 650 px above Vylex's mouth |
| 13.5 | bubble | Vylex: "CURSES!!" | FAIL | same as v1: text crammed into top of bubble with a large empty band below; tail points straight down at the tree star while Vylex lies far away at bottom right |
| 0.0-2.0, 9.0-12.0 | sprite | Blast Captain | FAIL | hard-edged rectangular gray shadow under Blast Captain's boots: straight top and bottom edges and a squared end (about x60-950, y1745-1790 at 11 s), reads as a stray gray bar rather than a soft ground shadow |

Notes: v2 swaps in the human Blast Captain (fixes the v1 replay-card mismatch) but keeps all three v1 bubbles unchanged with the same faults. New sprite fault: rectangular shadow block under Blast Captain. Outlines otherwise clean.

## TheBoomSquad-BlastCaptain-BeBot-Scout-BSBShakenUpReel-WithMusicVertical-SocialMedia-v1_2026-11-12.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 4.0-5.0 | bubble | Vylex: "NO-BOTS... SHAKE THEM UP!" | FAIL | bubble outline top at about y200, inside top 220 px safe area; tail is a short clean wedge but tip stops at the top of Vylex's hair, about 320 px above his mouth |
| 6.5-7.5 | bubble | BeBot: "BEEP BOOP! WE'RE DOOMED!" | FAIL | tail is a long narrow spike (about 1.1x bubble height) that ends in the city buildings about 250 px above BeBot's mouth; reads as a needle rather than a short wedge |
| 8.0-9.0 | bubble | Blast Captain: "STAY CALM, BEBOT. TRUST GOD!" | FAIL | tail is a long narrow spike (about 0.9x bubble height) that stops above Blast Captain's hair, about 275 px above his mouth |
| 10.0-10.5 | bubble | BeBot: "BEEP! I FOUND A WEAK SPOT!" | FAIL | speaker BeBot is not in the frame; tail points down into empty buildings; bubble overlaps the top of Blast Captain's hair |
| 6.0-11.0 | sprite | Blast Captain, BeBot | FAIL | doubled outline: the sprites carry a white sticker stroke outside the black line plus a thin purple/magenta fringe outside that (clear at 3x on Blast Captain's gloves and boots), so the edge reads as two stacked strokes with a coloured halo |

Notes: Bubble bodies are clean rounded rects with centred 2-line text. Failures: one bubble in the top safe area, needle-like tails that stop far above the mouth, and one bubble whose speaker is off screen. Blast Captain and BeBot in the 6-11 s city scene have a doubled white-plus-purple outline. The blue line at 10-10.5 s is BeBot's targeting laser, a deliberate effect. Vylex close-ups, the fight scene and the end card are clean.

## TheBoomSquad-BlastCaptain-Ratchet-Baboom-BSBParadeHijackReel-WithMusicVertical-SocialMedia-v1_2026-11-28.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.0-3.0 | bubble | Vylex: "THE PARADE IS ALL ABOUT ME!" | FAIL | bubble sits at y 1400-1660, inside the bottom 420 px unsafe zone, and covers Vylex's arm and chest; tail is a tiny stub bump on the top edge pointing up at his shoulder, not at the mouth |
| 9.5-10.0 | bubble | Vylex: "LOOK AT ME!!" | FAIL | tail points down into empty space; Vylex's mouth is about 450 px down-right of the tip and off the tail's line; bubble placed far from speaker over the VYLEX banner; unbalanced lines (LOOK AT / ME!!) |
| 12.5 | bubble | Vylex: "CURSES!!" | PASS | minor: tail tip overlaps the top of his hair instead of stopping short; outline merged, filled wedge, short |

Notes: Sprite outlines clean at 3x; horizontal lines at 0-1 s and 4 s are intentional speed lines. Two Vylex bubbles fail placement/tail direction.

## TheBoomSquad-BlastCaptain-Scout-BeBot-ChristmasCountdownClockReel-WithMusicVertical-SocialMedia-v1_2026-12-09.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.0 | bubble | Vylex: "NO MORE WAITING..." | PASS | tailless caption pill (not a tailed speech bubble); tucked under the title banner and touching the top of Vylex's hair |
| 2.5-3.0 | bubble | Vylex: "NO CHRISTMAS!" | PASS | tailless yellow caption pill; at 3.0 the clock-hand wipe transition cuts a dark/red line through the pill and Vylex's face (transition, not a sprite defect) |
| 5.5-6.0 | bubble | Scout: "I CAN'T WAIT! LET'S GO NOW!" | PASS | minor: filled merged wedge, short, but tip stops about 300 px above Scout's mouth (bubble could sit lower) |
| 7.0-7.5 | bubble | Scout: "OOF!" | PASS | minor: small filled wedge pointing at Scout's head; tip about 250 px from mouth |
| 8.0-10.0 | bubble | Blast Captain: "WAIT FOR IT, SCOUT..." | FAIL | tail is a long narrow needle spike (about 1x bubble height, tapering to a point) ending in the middle of the clock face, roughly 240 px from Blast Captain's head; reads as a needle, not a wedge, and does not stop near the mouth |
| 0.0-1.0, 5.0-7.5 | sprite | Scout | FAIL | noisy outline: dotted/dashed gray-white speckled fringe around Scout's hair outline in the running/fighting poses (clearly visible at 7.0 around top of hair, 6.0 left side of hair, 0.5) |
| 13.0-13.5 | sprite | Vylex/BeBot | PASS | small Vylex sprite flies across BeBot in the finale (flee animation, moves between frames); overlaps BeBot for about 1 s; likely intentional, flagged for review only |

Notes: Blast Captain needle tail fails; Scout fighting-pose sprite has a speckled outline halo. Vylex flee overlay on BeBot at 13.0-13.5 noted for review. Speed lines and the 3.0 clock wipe are intentional.

## TheBoomSquad-Buster-Baboom-BlastCaptain-HolidayAdventBlackoutReel-WithMusicVertical-SocialMedia-v1_2026-11-18.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 5.0-5.5 | bubble | Vylex: "NO LIGHT, NO HOPE! HA HA!" | FAIL | tail is a long thin sliver with no outline (not joined to the bubble stroke), about 1.1x bubble height, tip has a split/frayed end and touches Vylex's hair; orphaned last line 'HA!' (unbalanced lines) |
| 6.0 | bubble | Blast Captain: "NOT ON OUR WATCH, VYLEX!" | FAIL | long needle tail (about 1.7x bubble height) with no outline, frayed split tip; ends in empty sky well above Blast Captain's head |

Notes: Both bubbles use the old needle-tail style with unoutlined tails (same fault family as the Vylex LISTEN example). Sprite outlines clean at 3x; small Vylex flying across the finale at 12-13.5 s is a flee animation.

## TheBoomSquad-Buster-Baboom-Ratchet-ChristmasCoatDriveReel-WithMusicVertical-SocialMedia-v1_2026-11-27.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.0-3.5 | bubble | Vylex: "NO COATS FOR ANYONE! HA HA!" | FAIL | bubble top at about y 150, inside the top 220 px unsafe zone; tail short wedge but tip ends about 450 px above Vylex's mouth (over 2x bubble height) |
| 4.0-5.5 | bubble | Buster: "SQUAD, LET'S GET THEM BACK!" | FAIL | tiny tail tip ends about 700 px above Buster's mouth (about 3x bubble height), with the BUSTER/BABOOM/RATCHET name tags in between, so the speaker is ambiguous; bubble top at y 230 just clears the safe line; unbalanced lines (orphan 'BACK!') |
| 10.0-11.5 | bubble | Vylex: "THEY'RE ALL MINE!" | FAIL | bubble top at about y 180, inside the top 220 px unsafe zone; tail tip ends about 480 px above Vylex's mouth (about 3x bubble height) |
| 13.0 | bubble | Vylex: "CURSES!!" | FAIL | tail angles down-right, away from Vylex's head which is down-left of the tip; text sits high in the bubble with empty space below (not vertically centred) |
| 1.5, 7.0-7.5 | sprite | frame | FAIL | black vertical strip on the left frame edge (about 8 px at 1.5 s, about 48 px at 7.5 s) where the camera shake exposes the canvas edge |

Notes: All four bubbles fail: two Vylex bubbles crowd the top safe zone and every tail stops far from the speaker. Character outlines (Baboom, Buster, Ratchet) clean at 3x. Shake exposes a black edge strip.

## TheBoomSquad-Buster-Gavel-BeBot-BSBGrabOMaticReel-WithMusicVertical-SocialMedia-v1_2026-11-14.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 5.0-5.5 | bubble | Buster: "EVERY KID GETS A GIFT!" | PASS |  |
| 6.0-7.5 | bubble | Vylex: "ALL THOSE TOYS... MINE! MINE! MINE!" | FAIL | bubble sits on top of Vylex's head, covering his hair and the top of his visor; tail is only a tiny stub notch resting on his face instead of a wedge stopping short of the mouth |
| 8.0-8.5 | bubble | Vylex: "NO-BOTS... GRAB THEM ALL!" | FAIL | bubble covers the top of Vylex's head and visor; tail is a tiny stub notch on his face, not a filled wedge |
| 10.5-11.0 | bubble | Buster: "HANG ON, BEBOT!" | FAIL | bubble overlaps the top of Buster's hair; tail is a tiny stub notch sitting on his head, not a filled wedge |

Notes: Three bubbles are parked on the speaker's head with stub tails. Sprite outlines clean at 3x; motion trails at 0-0.5 s are intentional.

## TheBoomSquad-Buster-Scout-BeBot-BSBSnowDashReel-WithMusicVertical-SocialMedia-v1_2026-12-01.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.5-3.5 | bubble | Vylex: "NO RULES! I WIN!" | FAIL | no tail at all; box sits on Vylex's chest/belt and its bottom edge (about y 1510) dips into the bottom 420 px unsafe zone |
| 7.5-8.0 | bubble | Vylex (off to the side): "SEE YA!" | FAIL | tailless pill floating in the sky; the speaker (small Vylex zooming past Scout at the left edge) is about 600 px away, so the line is unattributed |
| 8.5-10.0 | bubble | Vylex: "PSST! WANT MY ROCKET SKATES?" | FAIL | bubble covers the top of Vylex's head (hair and top of visor); tail wedge runs down beside his face instead of stopping short of the mouth |
| 9.0-10.0 | bubble | Buster: "CHEATING?!" | FAIL | bubble overlaps the side of Buster's head and visor; tail lands on his ear/shoulder, not his mouth; text sits high (not vertically centred) |
| 8.0 | sprite | Wreck-O-Bot/Buster | PASS | two translucent pink horizontal streak bars cut across Wreck-O-Bot and Buster's face for one frame (zoom-by effect); likely intentional, noted for review |

Notes: Every bubble fails: tailless boxes or bubbles parked on the speaker's head. Sprite outlines (Scout, Buster, BeBot, Vylex) clean at 3x.

## TheBoomSquad-Gavel-Baboom-Scout-ThanksgivingParadeReel-WithMusicVertical-SocialMedia-v1_2026-11-16.mp4: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: No speech bubbles (only caption text and SFX). Sprite outlines of Gavel, Baboom, Scout, Vylex clean at 3x. Very minor: Scout's ear in the finale pose (13-17.5 s) is slightly smudged with a faint gray ghost line by the goggle strap, not visible at normal size.

## TheBoomSquad-Gavel-BeBot-Baboom-BSBGimmeRayReel-WithMusicVertical-SocialMedia-v1_2026-11-19.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 5.0-6.0 | bubble | BeBot: "THE RAY MAKES EVERYONE GRABBY!" | FAIL | tail is a thin two-line sliver (not a filled wedge, not a merged outline) pointing at BeBot's thumbs-up hand, not his mouth; bubble spans about y 1510-1720, inside the bottom 420 px unsafe zone |
| 9.0-9.5 | bubble | Gavel: "GIVE IT ALL BACK!" | FAIL | tail is a narrow needle spike ending on a falling gift box above Gavel's hair, about 250 px short of his mouth |

Notes: Both bubbles fail (needle/sliver tails, BeBot bubble in bottom unsafe zone). Sprite outlines clean at 3x; very faint pinkish fringe on Gavel's hair outline in the 13-17.5 s finale, not visible at normal size.

## TheBoomSquad-Gavel-Buster-BeBot-BSBSnowballSiegeReel-WithMusicVertical-SocialMedia-v1_2026-11-26.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 1.0-2.0 | bubble | Vylex: "MORE SNOW! BURY IT ALL!" | FAIL | bubble placed over Vylex's hand/belt with its bottom at about y 1530 (inside the bottom 420 px unsafe zone); tail points down at his boots/legs, far from his mouth (about 700 px above) |
| 6.0 | bubble | Buster: "TOGETHER, GAVEL!" | FAIL | tail ends in empty sky about 400 px (over 2x bubble height) above Buster, who is half hidden behind Gavel; sits under the GAVEL name tag so the speaker reads as Gavel |
| 8.0-8.5 | bubble | BeBot: "HIT THE CORE, GAVEL!" | PASS | minor: tip stops about 1x bubble height above BeBot's head |
| 11.0-11.5 | bubble | Vylex: "CURSES!!" | PASS | minor: bubble edge overlaps the left tips of Vylex's hair; tail tip aims at his collar/ear rather than the mouth |
| 8.0, 13.0-17.5 | sprite | BeBot/Buster | FAIL | stray thin vertical white/gray line (crop-edge sliver): at 13.5 it cuts down through Buster's hair and goggles below BeBot (x about 153); in 14-17.5 a line runs left of Buster from the skyline down past his hair (x about 75); at 8.0 a gray line left of BeBot down the snow (x about 25) |
| 1.0-2.0, 7.5-12.5 | sprite | Vylex | FAIL | noisy outline: pale green fuzzy fringe around Vylex's white sticker outline (hair and cape), visible against the tree and sky |

Notes: Two bubbles fail on placement/tail target. Stray vertical crop lines next to Buster/BeBot in the finale and a green fringe on the Vylex sprite.

## TheBoomSquad-Gavel-Ratchet-BlastCaptain-ChristmasToyFactoryReel-WithMusicVertical-SocialMedia-v1_2026-12-07.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 5.0-6.5 | sprite |  | FAIL | Long thin yellow double line with black core cuts diagonally across the whole lower scene (from left edge through the gear and Blast Captain's shield to the top right), no visible source; reads as a stray line artifact |

Notes: No speech bubbles (caption banners only). Close-ups of Gavel, Ratchet, Blast Captain and Vylex have clean single outlines. White horizontal streaks at 0-1s and 5-6.5s are intentional speed lines. One stray diagonal yellow line 5.0-6.5s.

## TheBoomSquad-Ratchet-BeBot-BlastCaptain-TreeStompReel-WithMusicVertical-SocialMedia-v1_2026-11-20.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.0-3.0 | bubble | Vylex: "SMASH IT ALL, BRUTE! HA HA HA!" | FAIL | Bubble sits at y 1485-1720, inside the bottom 420 px UI zone; tail points up at the VYLEX name label and belt, about 650 px from his mouth; odd right-angle tail shape |
| 4.0-5.0 | bubble | Ratchet: "HE'S TOO BIG..." | PASS | Clean merged filled wedge, short; tip stops above his hair rather than near the mouth (borderline, acceptable) |
| 5.5-7.0 | bubble | BeBot: "BE BRAVE, RATCHET! GOD IS WITH YOU!" | PASS | Clean merged wedge, short, points down at BeBot; tip ends at antenna height, about 260 px above mouth (borderline, acceptable) |
| 14.0-14.5 | bubble | Vylex: "CURSES!" | FAIL | Bubble top at y 170, inside the top 220 px UI zone (higher still at 14.5 as he flies up); bubble overlaps his hair and the tail tip lands on his visor, touching the face |
| 4.0-7.0 | sprite |  | FAIL | Dust cloud behind Ratchet shows blocky light square patches (pixel-block artifacts), visible at left edge around y 1000-1100 |
| 7.5-8.0 | sprite | Ratchet | FAIL | Ratchet hero close-up: glow layer has hard rectangular crop edges (visible box edge above his hair and a horizontal brightness step at left), minor |
| 13.0-14.5 | sprite | Blast Captain | FAIL | Small faint pink outline fragment (crop-edge sliver) floating at the top-left tip of Blast Captain's energy blast, around x 130-200, y 1185-1215; minor |

Notes: Both Vylex bubbles break the safe area and miss the mouth (CURSES tail touches face). Ratchet and BeBot bubbles are clean. Sprite outlines are clean; issues are dust block artifacts, a rectangular glow edge on Ratchet close-up, and a tiny sliver at the blast tip.

## TheBoomSquad-Ratchet-BlastCaptain-Scout-HolidayThanksgivingGrumbleStormReel-WithMusicVertical-SocialMedia-v1_2026-11-15.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 4.0-4.5 | bubble | Blast Captain: "COUNT YOUR BLESSINGS, SQUAD!" | FAIL | Tail is a thin needle sliver, not a filled wedge; bubble outline runs across the tail base (not merged); tail points down-left at and overlaps his raised fist, not his mouth (mouth about 200 px away) |

Notes: Single bubble fails (needle tail, seam at base, points at fist). Sprite outlines clean in Ratchet, Vylex and the 13.5-17.5 group shot (Blast Captain slightly soft but acceptable). Non-audit note: at 19.5s a Vylex sprite pops over the end card, covering part of the logo and URL; check it is an intended stinger.

## TheBoomSquad-Ratchet-Gavel-Baboom-BSBSledHillReel-WithMusicVertical-SocialMedia-v1_2026-12-03.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 11.0-13.0 | sprite | Gavel / Squad Sled | FAIL | Thin near-vertical white line (crop-edge sliver) runs from about y 680 to y 1110 at x 10-70, just left of Gavel and the sled's back end; it moves with the sled group and does not match the diagonal speed lines |

Notes: No speech bubbles (captions and SFX bursts only). Sticker-style white outlines on Ratchet, Gavel, Baboom, Vylex are clean and even. One stray vertical white line beside Gavel/sled during the Squad Sled ride 11-13s. Black panel border at right/bottom at 12.0s and left at 0.5-1.0s are transition shakes, not counted.

## TheBoomSquad-Ratchet-Gavel-Scout-ChristmasGingerbreadPeaceReel-WithMusicVertical-SocialMedia-v1_2026-11-29.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.5-3.5 | bubble | Vylex: "CRUMBLE IT ALL! HA HA HA!" | FAIL | Bubble top at y 205, inside the top 220 px UI zone (by about 15 px); tail itself is a clean merged short wedge pointing down at his head |
| 6.5-8.0 | bubble | Scout: "MY PLAN!" | PASS | Clean merged wedge; borderline: tip stops about 170 px above her hair (345 px from mouth) and bubble sits 35 px from left edge (inside the 7% side margin) |
| 7.0-8.0 | bubble | Gavel: "NO, MINE!" | PASS | Clean merged wedge ending just above his hair; minor: right edge 25 px from frame edge (inside the 7% side margin) |
| 7.5-8.0 | bubble | Vylex (portrait inset): "HEH HEH!" | FAIL | Bubble at y 1480-1600, inside the bottom 420 px UI zone; tail is a narrow sliver whose outline breaks at the tip where it pokes into the portrait circle |
| 8.5-10.0 | bubble | Ratchet: "STOP! WE'RE ONE SQUAD!" | FAIL | Bubble top at y 175, inside the top 220 px UI zone; tail tip stops about 500 px (2x bubble height) above Ratchet's mouth, floating well above his head |
| 10.5-11.5 | bubble | Gavel: "SORRY, SCOUT!" | FAIL | Tail tip stops about 300 px above Gavel's head and 450 px (3.5x bubble height) from his mouth; bubble needs to move down toward the speaker. Bubble also 50 px from left edge |
| 11.0-11.5 | bubble | Scout: "LET'S DO IT TOGETHER!" | PASS | Clean merged short wedge; tip just reaches the top of her hair, about 130 px above mouth (acceptable) |

Notes: Tails are generally clean merged wedges; failures are placement: two bubbles in the top 220 px zone (CRUMBLE, STOP), HEH HEH in the bottom zone, and SORRY SCOUT floating far above Gavel. Several bubbles hug the side edges. Sprite outlines (Ratchet, Gavel, Scout, Vylex, group shot) clean.

## TheBoomSquad-Scout-Buster-Ratchet-BSBFeastCrewReel-WithMusicVertical-SocialMedia-v1_2026-11-17.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.5-4.0 | bubble | Vylex: "NO PIE FOR MEGABIG!" | PASS | Clean merged short wedge aimed down-left at his head, tip near his hair; minor: right edge 55 px from frame edge (inside 7% side margin) |
| 7.5-8.0 | bubble | Ratchet: "GOT IT!" | PASS | Clean merged wedge; borderline at 8.0s: Ratchet drifts down so the tip ends about 145 px above his hair and 400 px from his mouth |
| 10.0-10.5 | bubble | Vylex: "MY PIES!!!" | FAIL | Tail slants down-LEFT to empty space at x 390 while Vylex's head and mouth are down-right (mouth about x 590, y 890); tail does not point at the speaker |
| 11.0-11.5 | bubble | Vylex: "CURSES!" | FAIL | At 11.0 the tip runs into his hair outline; at 11.5 Vylex has run off to the right edge but the bubble stays, tail pointing at empty background. A pink speed streak is also drawn across the bubble's top edge |
| 10.0-11.5 | sprite | Vylex | FAIL | Vylex stomping sprite has a pale mint-green fuzzy fringe outside its white sticker outline (visible around fists, shoulders, cape), reads as a dirty halo; minor |

Notes: Both late Vylex bubbles fail on pointing (MY PIES tail aims away from him; CURSES lingers after he leaves frame). Early bubbles are clean merged wedges inside the safe area. Ratchet, Scout, Buster sticker outlines clean; Vylex 10-11.5s has a greenish fringe.

## TheBoomSquad-Scout-Ratchet-BlastCaptain-BSBCarolJammerReel-WithMusicVertical-SocialMedia-v1_2026-11-21.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.0-2.5 | bubble | Vylex: "NO MORE CHRISTMAS SONGS!" | FAIL | Tail is a thin white needle with no outline (not merged) rising from the bubble top into his chest, not toward his mouth; a second stray white notch/line hangs from the bubble bottom; bubble sits over his body with bottom edge at y 1500 (touching the bottom UI zone) |
| 9.0-10.0 | bubble | Vylex: "YOU CAN'T STOP ME!" | FAIL | Tail is an unoutlined white wedge: bubble outline breaks with notches at the tail base instead of one merged outline; tip runs onto his hair |
| 11.0 | bubble | Scout: "NOT TODAY, VYLEX!" | FAIL | Tail has no outline (plain white wedge) and the bubble outline is notched at the base, so it is not one merged shape; tip stops about 280 px from her mouth (above her hair) |
| 12.0 | bubble | Vylex: "CURSES!!" | FAIL | Tail is a tiny unoutlined stub plus a long hairline sliver running right to his hand; not a filled wedge, not merged, not pointing at the mouth |

Notes: Every bubble uses an older tail style: white wedge with no outline and a notched/broken bubble outline at the base; two tails are needles. Sprite outlines (Vylex close-up, Scout, Ratchet, Blast Captain, Megabig, group shot) are clean; only a faint pink fringe on the group sticker outline, not counted.

## TheBoomSquad-BeBot-Baboom-Buster-BSBBigHeartReel-WithMusicVertical-SocialMedia-v2_2026-11-23.mp4: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| 2.5-4.0 | bubble | Vylex: "HA! YOU'RE TOO SMALL, BEBOT!" | PASS | Oval bubble, one merged outline, filled wedge about 0.7x bubble height; tip lands on his hair spikes about 240 px above the mouth (borderline but acceptable) |
| 12.0-12.5 | bubble | Vylex: "CURSES!" | PASS | Oval bubble, merged outline, narrow but filled wedge about 1.0x bubble height, points straight down at his head; tip stops above the hair |
| 14.0-17.5 | sprite | Baboom | FAIL | Stray yellow-and-black diamond/lightning shard (fragment of another frame) sits between Baboom's legs in the final group shot, around x 210-240, y 1500-1580 |

Notes: Both bubbles pass. Sticker outlines on BeBot, Baboom, Buster, Vylex, No-Bots are clean (BeBot shows faint light speckles at the arm edge, not counted). One stray sprite fragment between Baboom's legs 14-17.5s.

## TheBoomSquad-Scout-Baboom-BeBot-Gavel-BSBOneOfAKindPost-Square-SocialMedia_2026-11-23-v2.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | sprite |  | FAIL | pink fringe halo around sprite borders (Scout hair most visible) |
| image | sprite |  | FAIL | dark needle sliver left inside BeBot's white leg gap |

Notes: sprites: pink fringe halo around sprite borders (Scout hair most visible); dark needle sliver left inside BeBot's white leg gap

## TheBoomSquad-Baboom-Buster-BSBChristmasLovePost-Square-SocialMedia_2026-11-30.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | sprite |  | FAIL | stray jagged blue/black outline fragments inside the white leg gaps of both Baboom and Buster |
| image | sprite |  | FAIL | faint pink stray line inside the white gap between Baboom's arm and face |

Notes: sprites: stray jagged blue/black outline fragments inside the white leg gaps of both Baboom and Buster; faint pink stray line inside the white gap between Baboom's arm and face

## TheBoomSquad-Baboom-Buster-BSBGoodNewsGreatJoyPost-Square-SocialMedia_2026-11-23-v2.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | Baboom: "GOOD NEWS, EVERYBODY!" | FAIL | tail is a tiny nub at centre-bottom, not a filled wedge 18-28% of bubble height, does not reach toward the speaker's mouth |
| image | sprite |  | FAIL | thin pink/magenta fringe line along the white sticker borders |
| image | sprite |  | FAIL | black horizon-line dash fragments left over on the white border beside Baboom's fist |
| image | sprite |  | FAIL | dark stray sliver above the outline at the top of Buster's hair |

Notes: bubble: tail is a tiny nub at centre-bottom, not a filled wedge 18-28% of bubble height, does not reach toward the speaker's mouth | sprites: thin pink/magenta fringe line along the white sticker borders; black horizon-line dash fragments left over on the white border beside Baboom's fist; dark stray sliver above the outline at the top of Buster's hair

## TheBoomSquad-Baboom-Buster-BSBGoodNewsGreatJoyPost-Square-SocialMedia_2026-11-23-v3.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | Baboom: "GOOD NEWS, EVERYBODY!" | FAIL | tail is a tiny nub hidden by the bubble shadow, no real wedge, does not point at the mouth |
| image | sprite |  | FAIL | gray diamond specks left in the white leg gaps of both characters |

Notes: bubble: tail is a tiny nub hidden by the bubble shadow, no real wedge, does not point at the mouth | sprites: gray diamond specks left in the white leg gaps of both characters

## TheBoomSquad-Baboom-Buster-BSBGoodNewsGreatJoyPost-Square-SocialMedia_2026-11-23-v4.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | Baboom: "GOOD NEWS, EVERYBODY!" | FAIL | tail is a tiny nub hidden by the bubble shadow, no real wedge, does not point at the mouth |

Notes: bubble: tail is a tiny nub hidden by the bubble shadow, no real wedge, does not point at the mouth

## TheBoomSquad-Baboom-Buster-BSBGoodNewsGreatJoyPost-Square-SocialMedia_2026-11-23-v5.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | Baboom: "GOOD NEWS, EVERYBODY!" | FAIL | narrow tail points down at the top of the hair, not at the mouth; drop-shadow offset makes outline look doubled |

Notes: bubble: narrow tail points down at the top of the hair, not at the mouth; drop-shadow offset makes outline look doubled

## TheBoomSquad-Baboom-Buster-BSBGoodNewsGreatJoyPost-Square-SocialMedia_2026-11-23.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | Baboom: "GOOD NEWS, EVERYBODY!" | FAIL | tail is a tiny nub hidden by the bubble shadow, no real wedge, does not point at the mouth |
| image | sprite |  | FAIL | gray diamond specks left in the white leg gaps of both characters |

Notes: bubble: tail is a tiny nub hidden by the bubble shadow, no real wedge, does not point at the mouth | sprites: gray diamond specks left in the white leg gaps of both characters

## TheBoomSquad-Baboom-ChristmasNothingImpossiblePost-Slide2-SocialMedia_2026-11-30.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Baboom-ChristmasNothingImpossiblePost-Slide3-SocialMedia_2026-11-30.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: book cover image only; no speech bubbles; sprites clean

## TheBoomSquad-Baboom-ChristmasNothingImpossiblePost-Slide4-SocialMedia_2026-11-30.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Baboom-ChristmasNothingImpossiblePost-Square-SocialMedia_2026-11-30.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Baboom-Ratchet-HolidayThanksgivingGatesPost-Slide2-SocialMedia_2026-11-16.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Baboom-Ratchet-HolidayThanksgivingGatesPost-Square-SocialMedia_2026-11-16.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-BeBot-Buster-ChristmasChildIsBornPost-Slide2-SocialMedia_2026-11-23.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-BeBot-Buster-ChristmasChildIsBornPost-Square-SocialMedia_2026-11-23.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-BeBot-Buster-SuitUpPost-Slide2-SocialMedia_2026-11-16.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-BeBot-Buster-SuitUpPost-Slide3-SocialMedia_2026-11-16.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-BeBot-Buster-SuitUpPost-Slide4-SocialMedia_2026-11-16.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-BeBot-Buster-SuitUpPost-Square-SocialMedia_2026-11-16.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-BeBot-ChristmasHopePost-Slide2-SocialMedia_2026-12-07.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-BeBot-Gavel-BSBEveryGoodGiftPost-Square-SocialMedia_2026-11-23-v2.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | BeBot: "IT ALL COMES FROM GOD!" | FAIL | tail is a tiny centre-bottom nub pointing at the antenna tip, far from BeBot's mouth; not a proper wedge |
| image | sprite |  | FAIL | BeBot leg gap filled with green and edged by a jagged black stray outline |
| image | sprite |  | FAIL | horizon line cuts into the white sticker border at BeBot's pointing hand and at Gavel's raised shoulder |

Notes: bubble: tail is a tiny centre-bottom nub pointing at the antenna tip, far from BeBot's mouth; not a proper wedge | sprites: BeBot leg gap filled with green and edged by a jagged black stray outline; horizon line cuts into the white sticker border at BeBot's pointing hand and at Gavel's raised shoulder

## TheBoomSquad-BeBot-Gavel-BSBEveryGoodGiftPost-Square-SocialMedia_2026-11-23-v3.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | BeBot: "IT ALL COMES FROM GOD!" | FAIL | tail is a tiny centre-bottom nub pointing at the antenna tip, far from BeBot's mouth; not a proper wedge |
| image | sprite |  | FAIL | green background sliver left inside BeBot's white leg gap |

Notes: bubble: tail is a tiny centre-bottom nub pointing at the antenna tip, far from BeBot's mouth; not a proper wedge | sprites: green background sliver left inside BeBot's white leg gap

## TheBoomSquad-BeBot-Gavel-BSBEveryGoodGiftPost-Square-SocialMedia_2026-11-23-v4.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | BeBot: "IT ALL COMES FROM GOD!" | FAIL | tail is a tiny centre-bottom nub pointing at the antenna tip, far from BeBot's mouth; not a proper wedge |

Notes: bubble: tail is a tiny centre-bottom nub pointing at the antenna tip, far from BeBot's mouth; not a proper wedge

## TheBoomSquad-BeBot-Gavel-BSBEveryGoodGiftPost-Square-SocialMedia_2026-11-23-v5.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | BeBot: "IT ALL COMES FROM GOD!" | FAIL | centre-bottom tail points at the antenna ball, far from BeBot's mouth |

Notes: bubble: centre-bottom tail points at the antenna ball, far from BeBot's mouth

## TheBoomSquad-BeBot-Gavel-BSBEveryGoodGiftPost-Square-SocialMedia_2026-11-23.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | BeBot: "IT ALL COMES FROM GOD!" | FAIL | tail is a tiny centre-bottom nub pointing at the antenna tip, far from BeBot's mouth; not a proper wedge |
| image | sprite |  | FAIL | green background sliver left inside BeBot's white leg gap |

Notes: bubble: tail is a tiny centre-bottom nub pointing at the antenna tip, far from BeBot's mouth; not a proper wedge | sprites: green background sliver left inside BeBot's white leg gap

## TheBoomSquad-BeBot-HolidayAdventPeacePost-Square-SocialMedia_2026-11-30.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Buster-Baboom-BSBGoodShepherdPost-Square-SocialMedia_2026-11-16.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | Baboom: "HE TAKES CARE OF US!" | FAIL | tail is a separate white triangle with the bubble outline running across its base (seam), tip overlaps the hair and points at the top of the head, not the mouth |
| image | sprite |  | FAIL | thin purple/pink fringe line around the white borders of both sprites |
| image | sprite |  | FAIL | small diamond specks in the leg gaps |

Notes: bubble: tail is a separate white triangle with the bubble outline running across its base (seam), tip overlaps the hair and points at the top of the head, not the mouth | sprites: thin purple/pink fringe line around the white borders of both sprites; small diamond specks in the leg gaps

## TheBoomSquad-Buster-BlastCaptain-BeBot-HolidayThanksgivingJoyfulNoisePost-Slide2-SocialMedia_2026-11-23.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Buster-BlastCaptain-BeBot-HolidayThanksgivingJoyfulNoisePost-Slide3-SocialMedia_2026-11-23.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Buster-BlastCaptain-BeBot-HolidayThanksgivingJoyfulNoisePost-Square-SocialMedia_2026-11-23.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Buster-ChristmasFearNotPost-Square-SocialMedia_2026-12-07.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Buster-Gavel-BSBChristmasGiftPost-Square-SocialMedia_2026-11-30.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | Buster: "JESUS IS THE BEST GIFT EVER!" | FAIL | tail is a solid black triangle stuck on the bubble corner, not merged with the outline, no white fill, points into empty space rather than at the speaker's mouth |
| image | sprite |  | FAIL | jagged stray outline in Buster's leg gap |
| image | sprite |  | FAIL | white stray outline fragment with pink edge beside Gavel's head/raised arm |
| image | sprite |  | FAIL | pink fringe line on sprite borders |

Notes: bubble: tail is a solid black triangle stuck on the bubble corner, not merged with the outline, no white fill, points into empty space rather than at the speaker's mouth | sprites: jagged stray outline in Buster's leg gap; white stray outline fragment with pink edge beside Gavel's head/raised arm; pink fringe line on sprite borders

## TheBoomSquad-Gavel-BeBot-BSBChristmasGivePost-Square-SocialMedia_2026-12-07.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | sprite |  | FAIL | jagged stray black outline inside BeBot's leg gap |
| image | sprite |  | FAIL | stray outline fragment in the gap between Gavel's arm and body |

Notes: sprites: jagged stray black outline inside BeBot's leg gap; stray outline fragment in the gap between Gavel's arm and body

## TheBoomSquad-Gavel-Buster-AsForMePost-Square-SocialMedia_2026-11-16.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Gavel-ChristmasImmanuelPost-Square-SocialMedia_2026-11-30.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Gavel-GiveThanksAlwaysPost-Square-SocialMedia_2026-11-23.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Ratchet-ChristmasGloryPost-Slide2-SocialMedia_2026-12-07.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Ratchet-ChristmasGloryPost-Slide3-SocialMedia_2026-12-07.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Ratchet-ChristmasGloryPost-Slide4-SocialMedia_2026-12-07.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Ratchet-ChristmasStarPost-Slide2-SocialMedia_2026-11-30.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Ratchet-ChristmasStarPost-Square-SocialMedia_2026-11-30.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Ratchet-HolidayAdventHopePost-Square-SocialMedia_2026-11-23.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Ratchet-RefugeStrengthPost-Square-SocialMedia_2026-11-16.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | sprite |  | FAIL | shield sticker border is ragged/sawtoothed with a fuzzy gray fringe instead of a clean stroke |

Notes: sprites: shield sticker border is ragged/sawtoothed with a fuzzy gray fringe instead of a clean stroke

## TheBoomSquad-Scout-BeBot-BSBHolidayThanksgivingWholeHeartPost-Square-SocialMedia_2026-11-16.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | BeBot: "THANK YOU, GOD!" | FAIL | tail is a separate triangle with a seam across its base, overlaps the antenna and points at the antenna, not the mouth |
| image | sprite |  | FAIL | thin pink fringe line around sprite borders |
| image | sprite |  | FAIL | brown background diamonds left in Scout's white leg gap |

Notes: bubble: tail is a separate triangle with a seam across its base, overlaps the antenna and points at the antenna, not the mouth | sprites: thin pink fringe line around sprite borders; brown background diamonds left in Scout's white leg gap

## TheBoomSquad-Scout-BeBot-ChristmasLightPost-Slide2-SocialMedia_2026-11-30.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | sprite |  | FAIL | soft fuzzy white border around Scout's red shield glow instead of a clean stroke |

Notes: sprites: soft fuzzy white border around Scout's red shield glow instead of a clean stroke

## TheBoomSquad-Scout-BeBot-ChristmasLightPost-Slide3-SocialMedia_2026-11-30.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: book cover image only; no speech bubbles; sprites clean

## TheBoomSquad-Scout-BeBot-ChristmasLightPost-Square-SocialMedia_2026-11-30.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | bubble | none (caption): "Bring the light, Squad!" | PASS | tailless yellow caption box, not a speech bubble; clean outline, inside frame |

## TheBoomSquad-Scout-ChristmasSaviorPost-Slide2-SocialMedia_2026-12-07.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Scout-ChristmasSaviorPost-Slide3-SocialMedia_2026-12-07.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | sprite |  | FAIL | ragged doubled black fringe outside Scout's outline (hair and boots), noisy edge |

Notes: sprites: ragged doubled black fringe outside Scout's outline (hair and boots), noisy edge

## TheBoomSquad-Scout-ChristmasSaviorPost-Square-SocialMedia_2026-12-07.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Scout-Gavel-WalkHumblyPost-Slide2-SocialMedia_2026-11-16.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Scout-Gavel-WalkHumblyPost-Slide3-SocialMedia_2026-11-16.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Scout-Gavel-WalkHumblyPost-Square-SocialMedia_2026-11-16.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | sprite |  | FAIL | translucent ghost smear at the left edge of Scout's goggles/ear (doubled goggle edge) |

Notes: sprites: translucent ghost smear at the left edge of Scout's goggles/ear (doubled goggle edge)

## TheBoomSquad-Scout-Ratchet-LookOutForOthersPost-Slide2-SocialMedia_2026-11-23.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Scout-Ratchet-LookOutForOthersPost-Slide3-SocialMedia_2026-11-23.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean

## TheBoomSquad-Scout-Ratchet-LookOutForOthersPost-Slide4-SocialMedia_2026-11-23.png: FAIL

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| image | sprite |  | FAIL | translucent ghost smear at the left edge of Scout's goggles/ear (doubled goggle edge) |

Notes: sprites: translucent ghost smear at the left edge of Scout's goggles/ear (doubled goggle edge)

## TheBoomSquad-Scout-Ratchet-LookOutForOthersPost-Square-SocialMedia_2026-11-23.png: PASS

| Time | Kind | Speaker / text | Result | Problem |
|---|---|---|---|---|
| - | - | no bubbles, no sprite problems | PASS | |

Notes: no speech bubbles; sprites clean
