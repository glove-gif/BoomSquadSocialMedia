# Boom Squad speech bubble standard

Set by Aaron on Dec 11 2026 after the "SHE MUTED THE WARNING?!" reel: "make sure that all speech bubbles look clean and professional, including their speech bubbles and tails." Every reel, post and comic panel follows this. Use the renderer instead of hand-drawing bubbles:

- HTML/canvas engine: `speech_bubble.js` (`SpeechBubble.drawBubble(ctx, {...})`)
- PIL/Python engine: `speech_bubble.py` (`draw_bubble(frame, Bubble(...), t)`)

Both return a geometry/grade result. Nothing is delivered unless every bubble returns ok.

## The bubble

- Rounded rectangle (radius about 0.42x bubble height) or a soft oval. No jagged or hand-wobbled shapes unless it is a deliberate shout burst.
- Padding at least 0.6x the font size on every side (the renderer uses 0.75x left/right, 0.6x top/bottom).
- Max width 86% of the frame, and the whole bubble inside the safe area: on a 1080x1920 frame keep clear of the top 220 px and bottom 420 px (platform UI), and 7% at each side.
- Text centred, 2-3 lines max, balanced line widths (the renderer chooses the line breaks; it prefers a bubble about 2.2:1). If it will not fit in 3 lines at a readable size, shorten the line.
- Thick, even outline matching the art: about 7 px at 1080 wide (0.0065x frame width). Solid fill: white, or the villain's tint (Vylex magenta with white text).

## The tail

- Bubble and tail are ONE merged shape with ONE outline. No seam, no line across the tail base, no gap. (Canvas: stroke body and tail at 2x outline width, then fill both. PIL: draw the union, dilate it for the outline.)
- A FILLED wedge, never a thin line or sliver.
- Base width 18-28% of the bubble height (renderer: 28%).
- Short: tip 0.5-1.2x bubble height from the bubble edge (the renderer aims for 0.45-0.8x and never exceeds 1.2x). Never stretching across the scene.
- Straight or gently curved, no S-bends.
- Tip points at the speaker's MOUTH and stops just short of it (gap about 20 px at 1080). It never touches or overlaps the face.
- Attached on the bubble edge nearest the speaker, kept off the rounded corners. Not centre-bottom by default.
- Same outline weight as the bubble.

## Placement

- Pass the speaker's mouth (`mouth`), and their head box (`head`, x0,y0,x1,y1 including hair) when known; pass other faces, logos and captions as `avoid` boxes. The renderer searches the safe area for the best clear spot: beside or above the speaker, never on the head or body, with the shortest tail, close to the preferred spot.

- If the speaker is far from where the bubble has to sit, move the bubble toward the speaker or move the speaker. Never fix distance with a long tail. The renderer moves the bubble automatically and warns "reposition the speaker" if the safe area stops it.
- Never cover a face, the speaker's mouth, or another bubble. One bubble per speaker at a time; read order top-left to bottom-right.

## Timing

- Pop in: scale 0.85 to 1.0 over about 150 ms, scaled from the tail tip so the tail keeps pointing at the speaker.
- Hold long enough to read (Aaron's readability rule): at least 1.6 s, about 0.6 s + 1 s per 2.6 words (`hold_seconds()` / `holdSeconds()`).

## QA (every delivery)

Render frames every 0.5 s. Crop every bubble at 3x and check: one clean outline around body and tail, filled wedge, short tail pointing at the mouth, inside the safe area, balanced lines, nothing touching the face. Fix and re-render if anything is off. A reel with a bad bubble is not scheduled.

## What went wrong before (do not repeat)

- Vylex "She wouldn't LISTEN! HA HA HA!": long, thin, curving sliver of a tail reaching far down into the scene, drawn as a line instead of a filled wedge, outline not joined to the bubble, pointing vaguely instead of at the mouth; bubble too wide and crowding the top safe area.
- Scout's bubble in the same reel: same long narrow tail.
