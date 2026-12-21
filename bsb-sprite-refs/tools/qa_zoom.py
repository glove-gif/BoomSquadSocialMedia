#!/usr/bin/env python3
"""qa_zoom.py - outline QA for any Boom Squad reel, video or image (Dec 20 2026).

Grabs a frame every 0.5 s (or the image itself), finds the busiest outline
areas (where sprites and effects meet the background) and writes 3x zoom
sheets so a person can SEE whether outlines are smooth, solid and clean and
whether any effect (shield, glow, burst) has an outline it should not have.
It also scores every frame for "sketchy outline" signs (dark speckle and broken
dark bands next to edges) and prints the worst frames.

Usage:
  python3 qa_zoom.py VIDEO_OR_IMAGE OUT_DIR [--step 0.5] [--tiles 4]
Then LOOK at OUT_DIR/zoom_*.png (every sheet) before scheduling.
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi


def frames(src, step, tmp):
    if src.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        return [(0.0, Image.open(src).convert("RGB"))]
    os.makedirs(tmp, exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-vf", f"fps={1/step}",
                    os.path.join(tmp, "f%04d.png")], check=True)
    out = []
    for i, fn in enumerate(sorted(os.listdir(tmp))):
        out.append((i * step, Image.open(os.path.join(tmp, fn)).convert("RGB")))
    return out


def sketch_score(img):
    """High = more speckled/broken dark pixels hugging strong edges."""
    a = np.asarray(img).astype(np.float32)
    L = a @ np.array([0.299, 0.587, 0.114], np.float32)
    dark = L < 45
    gx, gy = ndi.sobel(L, 1), ndi.sobel(L, 0)
    edge = np.hypot(gx, gy) > 120
    near = ndi.binary_dilation(edge, iterations=3)
    # isolated dark specks / broken bits near edges: dark pixels whose 5x5
    # neighbourhood is less than 40 percent dark
    frac = ndi.uniform_filter(dark.astype(np.float32), 5)
    speck = dark & near & (frac < 0.4)
    return float(speck.mean() * 1000)


def busiest(img, n, size):
    a = np.asarray(img).astype(np.float32)
    L = a @ np.array([0.299, 0.587, 0.114], np.float32)
    e = np.hypot(ndi.sobel(L, 1), ndi.sobel(L, 0)) > 120
    dens = ndi.uniform_filter(e.astype(np.float32), size)
    wins = []
    for _ in range(n):
        y, x = np.unravel_index(np.argmax(dens), dens.shape)
        x0 = int(np.clip(x - size // 2, 0, img.width - size))
        y0 = int(np.clip(y - size // 2, 0, img.height - size))
        wins.append((x0, y0))
        dens[max(0, y - size):y + size, max(0, x - size):x + size] = 0
    return wins


def main(argv):
    src, out = argv[0], argv[1]
    step = float(argv[argv.index("--step") + 1]) if "--step" in argv else 0.5
    ntiles = int(argv[argv.index("--tiles") + 1]) if "--tiles" in argv else 4
    os.makedirs(out, exist_ok=True)
    fr = frames(src, step, os.path.join(out, "_frames"))
    size, Z = 160, 3
    scores = []
    per_sheet = 6
    for s0 in range(0, len(fr), per_sheet):
        chunk = fr[s0:s0 + per_sheet]
        sheet = Image.new("RGB", (ntiles * (size * Z + 8) + 8, len(chunk) * (size * Z + 24) + 8), (230, 230, 230))
        d = ImageDraw.Draw(sheet)
        for r, (t, im) in enumerate(chunk):
            sc = sketch_score(im)
            scores.append((t, sc))
            y = 8 + r * (size * Z + 24)
            d.text((8, y), f"t={t:.1f}s  sketch={sc:.2f}", fill=(0, 0, 0))
            for c, (x0, y0) in enumerate(busiest(im, ntiles, size)):
                tile = im.crop((x0, y0, x0 + size, y0 + size)).resize((size * Z, size * Z), Image.NEAREST)
                sheet.paste(tile, (8 + c * (size * Z + 8), y + 14))
        sheet.save(os.path.join(out, f"zoom_{s0 // per_sheet:02d}.png"))
    # summary: the 3 worst frames, 4 zoom tiles each (look at this first)
    worst = sorted(scores, key=lambda x: -x[1])[:3]
    tmap = {round(t, 2): im for t, im in fr}
    summ = Image.new("RGB", (ntiles * (size * 2 + 6) + 6, 3 * (size * 2 + 20) + 6), (230, 230, 230))
    d = ImageDraw.Draw(summ)
    for r, (t, sc) in enumerate(worst):
        im = tmap[round(t, 2)]
        y = 6 + r * (size * 2 + 20)
        d.text((6, y), f"t={t:.1f}s sketch={sc:.2f}", fill=(0, 0, 0))
        for c, (x0, y0) in enumerate(busiest(im, ntiles, size)):
            summ.paste(im.crop((x0, y0, x0 + size, y0 + size)).resize((size * 2, size * 2), Image.NEAREST), (6 + c * (size * 2 + 6), y + 14))
    summ.save(os.path.join(out, "summary.png"))
    scores.sort(key=lambda x: -x[1])
    json.dump({"worst": scores[:8]}, open(os.path.join(out, "scores.json"), "w"), indent=1)
    print("worst frames (t, sketch score):", [(round(t, 1), round(s, 2)) for t, s in scores[:5]])


if __name__ == "__main__":
    main(sys.argv[1:])
