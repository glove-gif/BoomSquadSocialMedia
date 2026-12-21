#!/usr/bin/env python3
"""sprite_layer.py - the ONLY way Boom Squad engines should load and place art.

Aaron, Dec 20 2026: "the outline on Scout is pretty messed up ... the black stroke
around Scout is really sketchy and messy" and "there's an outline around the blue
things that Blast Captain is shielding up in front of him".

Causes found in the reel engines (fixed here, at the source):
  1. Engines added their OWN stroke/glow to every layer (dilate the alpha, fill
     black, paste under the sprite). On sprites that already have an outline this
     doubled it into a lumpy, sketchy band, and it also drew a black ring around
     energy shields, glows and bursts.  -> This module never adds a stroke.
  2. The source art itself had a broken, speckled black sticker stroke, and the
     cleaner only knew how to rebuild WHITE strokes.  -> clean_sprite.py now
     rebuilds the black outline as one smooth, solid, uniform stroke and strips
     any outline that hugs an effect.
  3. Sprites were scaled with plain RGBA resampling (no premultiplied alpha), so
     the black colour stored under transparent pixels bled into the edge as a
     dirty dark fringe, and small sprites were blown up 2-4x so every jag of the
     outline got bigger.  -> resize() is premultiplied and refuses to upscale
     more than MAX_UPSCALE; use the hi-res originals from Drive "BSB Sprites".

Usage (PIL engines):
    from sprite_layer import load_character, load_effect, place
    scout = load_character("art/block-scout-3.png", height=760)
    shield = load_effect("art/hex-shield.png", height=420)
    place(frame, scout, (x, y))        # plain alpha composite, nothing else
    place(frame, shield, (x2, y2))

Canvas/HTML engines: pre-process every PNG with
    python3 sprite_layer.py prep IN_DIR OUT_DIR [--effects NAME_SUBSTR,...]
and draw the results with ctx.drawImage only (never ctx.shadowBlur, strokes,
'lighter' glow passes or filter: drop-shadow() on sprite or effect layers;
a soft ground shadow ellipse UNDER a character is fine).
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clean_sprite import clean, check  # noqa: E402

MAX_UPSCALE = 1.10      # never blow a sprite up more than 10 percent
EFFECT_WORDS = ("shield", "energy", "glow", "aura", "burst", "spark", "beam",
                "blast", "wave", "bubble", "flash", "fx", "effect", "trail",
                "smoke", "fire", "lightning", "orb", "ring", "impact")

_cache = {}


class UpscaleError(ValueError):
    pass


def resize(im, size):
    """Premultiplied-alpha LANCZOS resize: no dark or light fringe on the edge."""
    im = im.convert("RGBA")
    if im.size == tuple(size):
        return im
    return im.convert("RGBa").resize(tuple(size), Image.LANCZOS).convert("RGBA")


def _fit(im, height=None, width=None, allow_upscale=False):
    im = im.crop(im.getbbox()) if im.getbbox() else im
    if height:
        size = (max(1, round(im.width * height / im.height)), int(height))
    elif width:
        size = (int(width), max(1, round(im.height * width / im.width)))
    else:
        return im
    scale = size[1] / im.height
    if scale > MAX_UPSCALE and not allow_upscale:
        raise UpscaleError(
            f"sprite is {im.height}px tall, asked for {size[1]}px ({scale:.2f}x). "
            "Use the hi-res original from Drive 'BSB Sprites' (not _old-versions or "
            "_not-in-icloud) instead of blowing up a small file.")
    return resize(im, size)


def is_effect_name(path):
    n = os.path.basename(path).lower()
    return any(w in n for w in EFFECT_WORDS) and not any(
        c in n for c in ("scout", "gavel", "baboom", "buster", "bebot", "ratchet",
                         "blastcaptain", "blast captain", "vylex", "nobot", "no-bot",
                         "brute", "jesus"))


def load_character(path, height=None, width=None, allow_upscale=False, strict=True):
    """Cleaned character sprite: ONE smooth solid black outline, effects inside it untouched."""
    key = ("c", path)
    if key not in _cache:
        im, stats = clean(Image.open(path))
        ok, m = check(im)
        if strict and not ok:
            raise ValueError(f"{os.path.basename(path)} fails the sprite checker: {m['fails']} "
                             "(pick another frame or fix the art)")
        _cache[key] = im
    return _fit(_cache[key], height, width, allow_upscale)


def load_effect(path, height=None, width=None, allow_upscale=False):
    """Effect/prop layer (shield, glow, burst, beam): NO outline, soft alpha kept."""
    key = ("e", path)
    if key not in _cache:
        im, _ = clean(Image.open(path), effects_only=True)
        _cache[key] = im
    return _fit(_cache[key], height, width, allow_upscale)


def place(frame, layer, xy, opacity=1.0):
    """Plain alpha composite. Deliberately has no stroke/outline/glow option."""
    if opacity < 1.0:
        layer = layer.copy()
        a = np.array(layer)
        a[..., 3] = (a[..., 3].astype(np.float32) * opacity).astype(np.uint8)
        layer = Image.fromarray(a, "RGBA")
    frame.alpha_composite(layer, (int(round(xy[0])), int(round(xy[1]))))
    return frame


def prep_dir(src, dst, effect_subs=()):
    os.makedirs(dst, exist_ok=True)
    bad = []
    for fn in sorted(os.listdir(src)):
        if not fn.lower().endswith((".png", ".webp")):
            continue
        p = os.path.join(src, fn)
        eff = is_effect_name(fn) or any(s.lower() in fn.lower() for s in effect_subs if s)
        if eff:
            im, _ = clean(Image.open(p), effects_only=True)
            ok, m = True, {"fails": []}
        else:
            im, _ = clean(Image.open(p))
            ok, m = check(im)
        im.save(os.path.join(dst, os.path.splitext(fn)[0] + ".png"), optimize=True)
        print(("PASS " if ok else "FAIL ") + ("effect " if eff else "character ") + fn, m["fails"])
        if not ok:
            bad.append(fn)
    return bad


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "prep":
        subs = a[a.index("--effects") + 1].split(",") if "--effects" in a else ()
        bad = prep_dir(a[1], a[2], subs)
        sys.exit(2 if bad else 0)
    print(__doc__)
