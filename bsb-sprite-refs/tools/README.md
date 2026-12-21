# Boom Squad art tools

Made Dec 12 2026 after Aaron's Dec 11 report (stray lines beside sprites, noisy outlines, bad speech bubbles). These tools are the standard for every reel, post and comic panel.

| File | What it is |
|---|---|
| `clean_sprite.py` | Cleans any RGBA sprite and runs the quality checker. |
| `speech_bubble.md` | The speech bubble standard. |
| `speech_bubble.py` | Bubble renderer for PIL/Python engines (hero reels, posts). |
| `speech_bubble.js` | Bubble renderer for the HTML/canvas engine (60 s reels). |
| `speech_bubble_audit.md` | Audit of every reel and post from Nov 12 to Dec 11 2026. |
| `sprite_layer.py` | Dec 20 2026: the ONLY way engines load and place art (`load_character`, `load_effect`, `place`, `prep` for canvas engines). Never adds a stroke, refuses >10% upscales, premultiplied resize. |
| `qa_zoom.py` | Dec 20 2026: frames every 0.5 s + 3x zoom sheets of every outline-heavy area (`summary.png` first). Run before scheduling any reel/post. |
| `vox_check.py` | Dec 20 2026: does a track or finished reel have sung words? (Rule 1: lyrics only from the DistroKid albums.) |

## Sprites

Use only cleaned sprites: `bsb-sprite-refs/clean/` in this repo (BSB Sprites at the top level, "Images for social media" under `clean/social/<subfolder>/`) or the Drive folder "Sprites - CLEAN". `bsb-sprite-refs/clean/README.md` lists every sprite that FAILS the checker: do not use those.

Any other sprite (new art, a new ChatGPT redraw) goes through the cleaner first:

```
python3 bsb-sprite-refs/tools/clean_sprite.py IN.png OUT.png --qa OUT-QA.png
python3 bsb-sprite-refs/tools/clean_sprite.py --check OUT.png     # exit 0 PASS, 2 FAIL
```

Open the QA sheet (mid-blue and black backgrounds, 3x edge zooms) and look at it. A FAIL sprite is not used.

Dec 20 2026 additions: rebuilds a sketchy/broken/speckled BLACK outline as one smooth, solid, uniform stroke; detects effects (energy shields, glows, bursts) and strips any outline hugging them, keeping their soft alpha; `clean(img, effects_only=True)` for pure effect layers. New checker fails: `dark_stroke` (gaps in the outer black stroke) and `rough_outline` (jagged silhouette).

What it does: clears the 8 px crop border (keeping art that really reaches the edge), removes leftover key colour that is connected to the background (never magenta costume parts like Vylex's), keeps the largest piece plus pieces over 2% of it, deletes thin slivers hanging off the body, smooths the silhouette and re-applies 1-2 px anti-aliasing only on the true edge, recolours the fringe band from solid interior colour (removes gray/white/green halos), despeckles the dark outline, and rebuilds the white sticker stroke as one uniform stroke only when the existing one is noisy (never stacks a second stroke). Sprite sheets (whole grids) are skipped.

Checker limits: 0 specks (components under 50 px), 0 fragments, 0 semi-transparent pixels more than 2 px from the edge, nothing in the 8 px border, no light gray fringe, white stroke width spread under 1.25 px.

## Speech bubbles

Canvas engine (engine.js):

```html
<script src="speech_bubble.js"></script>
// inside draw(t):
SpeechBubble.drawBubble(ctx, {text, mouth: [x, y], prefer: [cx, cy], font: "Bangers",
  fill: "#fff", textColor: "#141414", outline: "#0f0f0f", head: [x0, y0, x1, y1],
  avoid: [[...other faces...]], t: t - bubbleStart});
```

PIL engine:

```python
from speech_bubble import Bubble, draw_bubble, grade, hold_seconds
geo = draw_bubble(frame, Bubble(text, mouth=(x, y), head=(x0, y0, x1, y1), prefer=(cx, cy), font=BANGERS), t=t - start)
ok, problems = grade(geo)   # must be ok before delivery
```

Always pass the speaker's MOUTH position, not the head or body centre. Hold each bubble for `hold_seconds(text)`. Never draw bubbles by hand.

## QA before any delivery

Render frames every 0.5 s, crop every character and every bubble at 3x, and check outlines, specks, stray lines, bubble shape and tail. Fix and re-render if anything looks off. Nothing with a dirty sprite or a bad bubble is scheduled.
