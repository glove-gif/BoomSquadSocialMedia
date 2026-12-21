#!/usr/bin/env python3
"""clean_sprite.py - make Boom Squad sprites clean and professional.

Fixes (Aaron, Dec 11 2026):
  * stray lines, slivers and outline fragments beside the sprite
    (leftover pieces of neighbouring frames, crop-edge lines)
  * noisy outlines: fuzzy halo, semi-transparent gray fringe, dithered
    gray/white specks around the black outline
  * noisy white sticker strokes: rebuilt as ONE uniform solid stroke

Usage:
  python3 clean_sprite.py IN.png OUT.png [--qa QA.png] [--report]
  python3 clean_sprite.py --check FILE.png        (quality checker only)
  python3 clean_sprite.py --batch IN_DIR OUT_DIR [--qa-dir DIR]

Exit code 0 = PASS, 2 = FAIL (do not use that sprite).
Requires Pillow, numpy, scipy.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

BORDER = 8               # px cleared at the canvas edge
KEEP_FRAC = 0.02         # keep components >= 2% of the largest one
SLIVER_W = 6             # slivers thinner than this get checked
EIGHT = np.ones((3, 3), bool)

# quality-check limits (tight)
MAX_SPECKS = 0           # components < 50 px
MAX_FAR_FRINGE = 0       # alpha 10-245 more than 2 px from the boundary
MAX_STROKE_STD = 1.25    # px, white sticker stroke width variation


def disk(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r + 0.5


def lum(rgb):
    rgb = rgb.astype(np.float32)
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def sat(rgb):
    rgb = rgb.astype(np.float32)
    return rgb.max(-1) - rgb.min(-1)


def key_magenta(a):
    """Leftover magenta / key-colour pixels become transparent.

    Only key-coloured pixels CONNECTED TO THE BACKGROUND are removed, so
    magenta costume parts (Vylex) and pink energy effects are never touched.
    """
    r, g, b = [a[..., i].astype(int) for i in range(3)]
    al = a[..., 3]
    key = (r > 190) & (b > 190) & (g < 70) & (abs(r - b) < 60)
    bg = al < 20
    # an opaque keyed background: flood from the canvas edge
    if not bg[0, :].any() and not bg[-1, :].any():
        edge_key = np.zeros_like(key)
        edge_key[0, :] = edge_key[-1, :] = edge_key[:, 0] = edge_key[:, -1] = True
        lab, n = ndi.label(key, EIGHT)
        ids = np.unique(lab[edge_key & key])
        bgkey = np.isin(lab, ids[ids > 0])
    else:
        lab, n = ndi.label(key, EIGHT)
        touch = ndi.binary_dilation(bg, disk(1))
        ids = np.unique(lab[touch & key])
        bgkey = np.isin(lab, ids[ids > 0])
    clear = bg | bgkey
    soft = (r > 150) & (b > 140) & (g < 110) & (r - g > 90) & (b - g > 70)
    kill = bgkey | (soft & ndi.binary_dilation(clear, disk(2)) & ~ndi.binary_erosion(~clear, disk(3)) & (al < 250))
    a[kill, 3] = 0
    return int(kill.sum())


def keep_components(mask):
    lab, n = ndi.label(mask, EIGHT)
    if n == 0:
        return mask, 0
    sizes = ndi.sum(mask, lab, range(1, n + 1))
    big = sizes.max()
    keep_ids = [i + 1 for i, s in enumerate(sizes) if s >= KEEP_FRAC * big]
    out = np.isin(lab, keep_ids)
    return out, int(n - len(keep_ids))


def remove_slivers(mask):
    """Delete thin (< SLIVER_W px) parts that hang off the body by a thread."""
    r = SLIVER_W // 2
    opened = ndi.binary_opening(mask, disk(r))
    opened = ndi.binary_dilation(opened, disk(1)) & mask
    thin = mask & ~opened
    lab, n = ndi.label(thin, EIGHT)
    removed = 0
    if n == 0:
        return mask, 0
    body_touch = ndi.binary_dilation(opened, EIGHT)
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        comp = lab[sl] == i
        area = int(comp.sum())
        if area < 6:
            continue
        contact = int((comp & body_touch[sl]).sum())
        h, w = comp.shape
        length = max(h, w)
        # thread-like piece hanging on by <= 2 px, or a long line with a
        # tiny contact relative to its length: a stray line, not anatomy
        if (contact <= 2 and length >= 8) or (length >= 30 and contact <= 0.08 * length):
            m = mask[sl]
            m[comp] = False
            removed += 1
    return mask, removed


def smooth_silhouette(mask, sigma=1.1):
    f = ndi.gaussian_filter(mask.astype(np.float32), sigma)
    sm = f >= 0.5
    # fill pinholes, never real gaps
    holes = ndi.binary_fill_holes(sm) & ~sm
    hl, hn = ndi.label(holes)
    if hn:
        hs = ndi.sum(holes, hl, range(1, hn + 1))
        small = np.isin(hl, [i + 1 for i, s in enumerate(hs) if s < 25])
        sm |= small
    sm, _ = keep_components(sm)
    return sm


def aa_alpha(mask):
    """1-2 px sub-pixel anti-aliasing exactly on the true boundary."""
    f = ndi.gaussian_filter(mask.astype(np.float32), 1.0)
    alpha = np.clip((f - 0.5) * 2.2 + 0.5, 0, 1)
    din = ndi.distance_transform_edt(mask)
    dout = ndi.distance_transform_edt(~mask)
    alpha[din > 2] = 1.0
    alpha[dout > 2] = 0.0
    return (alpha * 255).round().astype(np.uint8)


def fill_band_colors(rgb, solid, band):
    """Recolour band pixels from the nearest solid interior pixel."""
    if not solid.any():
        return rgb
    _, (iy, ix) = ndi.distance_transform_edt(~solid, return_indices=True)
    out = rgb.copy()
    out[band] = rgb[iy[band], ix[band]]
    return out


def kill_outline_specks(rgb, mask, depth=12):
    """White/gray specks sitting in the dark outline band (dithered halo).

    A speck = a small, low-saturation light blob inside the outer band that is
    NOT part of a bigger light area (so white shoes, gloves and the white
    sticker stroke are never touched). It is repainted with the surrounding
    outline colour.
    """
    L, S = lum(rgb), sat(rgb)
    din = ndi.distance_transform_edt(mask)
    light_all = mask & (L > 110) & (S < 70)
    lab, n = ndi.label(light_all, EIGHT)
    if n == 0:
        return rgb, 0
    sizes = ndi.sum(light_all, lab, range(1, n + 1))
    mind = ndi.minimum(din, lab, range(1, n + 1))
    small = [i + 1 for i in range(n) if sizes[i] <= 80 and mind[i] <= depth]
    speck = np.isin(lab, small)
    # require the speck's surroundings to be mostly dark outline
    ring = ndi.binary_dilation(speck, disk(2)) & ~speck & mask
    dark = mask & (L < 70)
    rl, _ = ndi.label(speck, EIGHT)
    ok_ids = []
    for i, sl in enumerate(ndi.find_objects(rl), 1):
        y0, y1 = max(sl[0].start - 3, 0), sl[0].stop + 3
        x0, x1 = max(sl[1].start - 3, 0), sl[1].stop + 3
        r = ring[y0:y1, x0:x1] & ndi.binary_dilation(rl[y0:y1, x0:x1] == i, disk(2))
        if r.sum() and dark[y0:y1, x0:x1][r].mean() >= 0.6:
            ok_ids.append(i)
    kill = np.isin(rl, ok_ids)
    if kill.any():
        src = dark & ~kill
        _, (iy, ix) = ndi.distance_transform_edt(~src, return_indices=True)
        rgb = rgb.copy()
        rgb[kill] = rgb[iy[kill], ix[kill]]
    return rgb, len(ok_ids)


def despeckle_outline(rgb, mask, depth=10):
    """Light specks sitting inside the dark outline band become outline."""
    din = ndi.distance_transform_edt(mask)
    band = mask & (din <= depth)
    L = lum(rgb)
    light = band & (L > 50)
    lab, n = ndi.label(light, EIGHT)
    fixed = 0
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        pad = 3
        y0, y1 = max(sl[0].start - pad, 0), sl[0].stop + pad
        x0, x1 = max(sl[1].start - pad, 0), sl[1].stop + pad
        comp = lab[y0:y1, x0:x1] == i
        area = int(comp.sum())
        if area > 14:
            continue
        ring = ndi.binary_dilation(comp, disk(2)) & ~comp
        ring &= mask[y0:y1, x0:x1]
        if ring.sum() == 0:
            continue
        rl = L[y0:y1, x0:x1][ring]
        if (rl < np.percentile(rl, 50) + 25).mean() >= 0.75 and np.median(rl) < 45 and L[y0:y1, x0:x1][comp].mean() > np.median(rl) + 25:
            dark = rgb[y0:y1, x0:x1][ring][rl < 60] if (rl < 60).any() else rgb[y0:y1, x0:x1][ring]
            col = np.median(dark, 0).astype(np.uint8)
            rgb[y0:y1, x0:x1][comp] = col
            fixed += 1
    # dither inside solid dark outline: median-smooth only where the
    # neighbourhood is outline-dark, so colour detail is never touched
    medL = ndi.median_filter(L, size=5)
    dark_zone = band & (medL < 40)
    if dark_zone.any():
        med = np.stack([ndi.median_filter(rgb[..., i], size=3) for i in range(3)], -1)
        noisy = dark_zone & (np.abs(L - medL) > 12)
        rgb[noisy] = med[noisy]
        fixed += int(noisy.sum() > 0)
    return fixed


def detect_white_stroke(rgb, alpha):
    mask = alpha >= 128
    din = ndi.distance_transform_edt(mask)
    ring = mask & (din > 1.5) & (din <= 3.5)
    if ring.sum() < 50:
        return False
    L, S = lum(rgb[ring]), sat(rgb[ring])
    return float(((L > 215) & (S < 40)).mean()) > 0.6


def stroke_stats(rgb, mask):
    """Median width and robust spread of a white sticker stroke (None if none)."""
    L, S = lum(rgb), sat(rgb)
    din = ndi.distance_transform_edt(mask)
    white = mask & (L > 215) & (S < 40)
    edge = mask & (din <= 1.0)
    wl, _ = ndi.label(white, EIGHT)
    ids = np.unique(wl[edge & white])
    outer = np.isin(wl, ids[ids > 0])
    body = mask & ~outer
    if not body.any() or not outer.any():
        return None, None
    d_body = ndi.distance_transform_edt(~body)
    w = d_body[edge]
    w = w[(w > 1.5) & (w < 40)]
    if w.size < 30:
        return None, None
    med = float(np.median(w))
    w = w[w <= 2.2 * med]          # white effects (bursts, speed lines) are not stroke
    lo, hi = np.percentile(w, [10, 90])
    core = w[(w >= lo) & (w <= hi)]
    return med, float(np.std(core))


def rebuild_white_stroke(rgb, mask):
    """Body = everything inside the white sticker stroke; re-stroke uniformly."""
    L, S = lum(rgb), sat(rgb)
    whiteish = mask & (L > 200) & (S < 60)
    # outer white = white connected to the outside edge of the silhouette
    din = ndi.distance_transform_edt(mask)
    seeds = whiteish & (din <= 2.5)
    lab, _ = ndi.label(whiteish, EIGHT)
    ids = np.unique(lab[seeds])
    ids = ids[ids > 0]
    outer_white = np.isin(lab, ids)
    # only the white that is near the edge counts as stroke (protect white
    # costume parts that happen to touch it)
    width_samples = din[outer_white]
    if width_samples.size == 0:
        return rgb, mask, None
    med, _ = stroke_stats(rgb, mask)
    if med is None:
        return rgb, mask, None
    w = float(np.clip(med, 3, 24))
    outer_white &= din <= 1.6 * w + 1
    body = mask & ~outer_white
    body = ndi.binary_opening(body, disk(1))
    body, _ = keep_components(body)
    body = ndi.binary_fill_holes(body) | (body)
    body = smooth_silhouette(body, 0.8)
    wr = int(round(np.median(din[outer_white]) * 2)) if outer_white.any() else int(w)
    wr = int(np.clip(round(w), 3, 24))
    dist_out = ndi.distance_transform_edt(~body)
    new_mask = mask.copy()
    new_mask = body | (dist_out <= wr)
    new_mask = smooth_silhouette(new_mask, 1.0)
    out = rgb.copy()
    stroke = new_mask & ~body
    out[stroke] = (255, 255, 255)
    # body colours near its edge: pull from solid interior where they were white-ish fringe
    return out, new_mask, wr


# ---------------------------------------------------------------------------
# Dark outline rebuild + effect protection (Aaron, Dec 20 2026: "the black
# stroke around Scout is really sketchy and messy" and "there's an outline
# around the blue things Blast Captain is shielding up"). Every character
# gets ONE smooth, solid, uniform black outline; effects (energy shields,
# glows, bursts, sparks, beams) never get an outline at all.
# ---------------------------------------------------------------------------
INK = (14, 14, 18)
MAX_DARK_GAPS = 0.04     # share of non-black pixels inside the outer black stroke
MAX_ROUGH = 1.22         # contour length / smoothed contour length


def effect_mask(rgb, alpha0, mask):
    """Pixels that belong to an effect or prop glow, not to a character.

    Effects are bright and either glowing-saturated (cyan/blue/magenta/gold
    energy) or pure white bursts, or were semi-transparent in the source.
    Only LARGE connected regions count (so eye whites, shoe soles and the
    sticker stroke stay character).
    """
    R, G, B = [rgb[..., i].astype(int) for i in range(3)]
    L, S = lum(rgb), sat(rgb)
    glow = (np.maximum(np.maximum(R, G), B) > 200) & (S > 60) & (L > 140)
    burst = (L > 235) & (S < 25)
    trans = (alpha0 > 15) & (alpha0 < 230)
    cand = mask & (glow | burst | trans)
    cand = ndi.binary_opening(cand, disk(1))
    lab, n = ndi.label(cand, EIGHT)
    if n == 0:
        return np.zeros_like(mask)
    sizes = ndi.sum(cand, lab, range(1, n + 1))
    total = max(int(mask.sum()), 1)
    din = ndi.distance_transform_edt(mask)
    near = ndi.maximum(din <= 6, lab, range(1, n + 1))
    keep = [i + 1 for i in range(n) if sizes[i] >= 0.004 * total and near[i]]
    eff = np.isin(lab, keep)
    return ndi.binary_dilation(eff, disk(2)) & mask


def dark_band_width(rgb, mask, eff=None):
    """Outer black stroke: (width px, gap fraction).

    width = how many 1-px rings in from the edge are at least 85% near-black.
    gaps  = share of pixels inside that band that are NOT near-black (broken,
    speckled or sketchy stroke). Edges next to effects are ignored.
    """
    L, S = lum(rgb), sat(rgb)
    din = ndi.distance_transform_edt(mask)
    black = mask & (L < 40) & (S < 45)
    use = mask.copy()
    if eff is not None and eff.any():
        use &= ndi.distance_transform_edt(~eff) > 6
    w = 0
    for d in range(1, 21):
        ring = use & (din > d - 1) & (din <= d)
        if ring.sum() < 50:
            break
        if black[ring].mean() >= 0.85:
            w = d
        else:
            break
    edge_black = black[use & (din <= 1.0)].mean() if (use & (din <= 1.0)).any() else 0
    if w < 2 or edge_black < 0.6:
        return None, None
    band = use & (din <= w)
    gaps = float((~black[band]).mean())
    return float(w), gaps


def roughness(mask):
    """Contour length divided by the length of a smoothed contour (1.0 = smooth)."""
    def perim(m):
        return float((m & ~ndi.binary_erosion(m, EIGHT)).sum())
    sm = ndi.gaussian_filter(mask.astype(np.float32), 4.0) >= 0.5
    p0, p1 = perim(mask), perim(sm)
    return p0 / max(p1, 1.0)


def rebuild_dark_stroke(rgb, mask, alpha0):
    """Replace a sketchy/broken/speckled black outer stroke with one smooth solid stroke.

    body = the art inside the stroke (the mask eroded by the stroke width,
    smoothed so bumps and nicks disappear); new stroke = body grown by the same
    width, smoothed, filled with solid INK. Where the body is an EFFECT (energy,
    glow, burst) the stroke is not drawn: effects keep a clean soft edge and no
    outline.
    """
    eff = effect_mask(rgb, alpha0, mask)
    med, gaps = dark_band_width(rgb, mask)
    med2, _ = dark_band_width(rgb, mask, eff)
    if med is None and med2 is None:
        return rgb, mask, None, eff
    w = float(np.clip(min(x for x in (med, med2) if x is not None), 3, 8))
    din = ndi.distance_transform_edt(mask)
    body = mask & ((din > w) | eff)
    body = ndi.binary_closing(body, disk(2))
    body = ndi.gaussian_filter(body.astype(np.float32), 2.0) >= 0.5
    body, _ = keep_components(body)
    body = ndi.binary_fill_holes(body) & (mask | ndi.binary_dilation(mask, disk(1)))
    dist_out = ndi.distance_transform_edt(~body)
    grown = ndi.gaussian_filter((dist_out <= w).astype(np.float32), 1.2) >= 0.5
    stroke = grown & ~body
    # no outline next to effects: the stroke stops (with a soft taper) near any effect
    if eff.any():
        d_eff = ndi.distance_transform_edt(~eff)
        stroke &= d_eff > w + 1.5
    new_mask = body | stroke
    new_mask = smooth_silhouette(new_mask, 1.0)
    if eff.any():
        # old black outline left hugging an effect: remove it (effects get no outline)
        d_edge = ndi.distance_transform_edt(new_mask)
        d_eff = ndi.distance_transform_edt(~ndi.binary_erosion(eff, disk(2)))
        sliver = new_mask & ~stroke & (lum(rgb) < 45) & (d_edge <= w + 1) & (d_eff <= w + 3)
        new_mask &= ~sliver
        new_mask = smooth_silhouette(new_mask, 0.8)
    out = rgb.copy()
    out[stroke & new_mask] = INK
    # the body edge that used to sit under the old stroke: recolour from the interior
    ring = body & (ndi.distance_transform_edt(body) <= 1.5) & ~eff & (lum(rgb) > 60)
    out[ring] = INK
    return out, new_mask, w, eff



def clean(img, verbose=False, effects_only=False):
    a0 = np.array(img.convert("RGBA"))
    stats = {}
    # (a) key colour, then the 8 px crop-edge border. Art that really runs
    # to the canvas edge is kept (canvas padded) but thin lines, slivers and
    # fragments inside the old border are cleared.
    stats["key_px"] = key_magenta(a0)
    P = BORDER + 30
    a = np.zeros((a0.shape[0] + 2 * P, a0.shape[1] + 2 * P, 4), np.uint8)
    a[P:-P, P:-P] = a0
    edge = np.zeros(a.shape[:2], bool)
    edge[P:P + BORDER, :] = edge[-P - BORDER:-P, :] = True
    edge[:, P:P + BORDER] = edge[:, -P - BORDER:-P] = True
    m0 = a[..., 3] >= 20
    thick = ndi.binary_opening(m0, disk(SLIVER_W // 2 + 1))
    thick = ndi.binary_dilation(thick, disk(1))
    kill = edge & ~thick
    a[kill, 3] = 0
    stats["border_px_cleared"] = int((kill & m0).sum())
    rgb = a[..., :3].copy()
    alpha = a[..., 3]
    if effects_only:
        # effect / prop layer: keep its own soft alpha, drop specks and any
        # dark outline ring hugging its edge. Never add a stroke.
        m = alpha >= 20
        m, stats["fragments_removed"] = keep_components(m)
        din = ndi.distance_transform_edt(m)
        ring = m & (din <= 8) & (lum(rgb) < 45) & (sat(rgb) < 50)
        stats["effect_outline_px_removed"] = int(ring.sum())
        m &= ~ring
        out_alpha = np.where(m, alpha, 0).astype(np.uint8)
        out_alpha = np.minimum(out_alpha, (ndi.gaussian_filter(m.astype(np.float32), 0.8) * 255).astype(np.uint8))
        rgb[out_alpha == 0] = 0
        return Image.fromarray(np.dstack([rgb, out_alpha]), "RGBA"), stats
    style_white = detect_white_stroke(rgb, alpha)
    stats["white_stroke"] = bool(style_white)
    mask = alpha >= 128
    # (b) components
    mask, stats["fragments_removed"] = keep_components(mask)
    # (c) slivers
    mask, stats["slivers_removed"] = remove_slivers(mask)
    mask, more = keep_components(mask)
    stats["fragments_removed"] += more
    # (d) smooth silhouette
    mask = smooth_silhouette(mask)
    rgb, stats["outline_specks"] = kill_outline_specks(rgb, mask)
    solid = mask & (alpha >= 245)
    solid = ndi.binary_erosion(solid, EIGHT) | (solid & ndi.binary_erosion(mask, disk(2)))
    din = ndi.distance_transform_edt(mask)
    band = mask & ((din <= 2.5) | (alpha < 245))
    rgb = fill_band_colors(rgb, solid & ~band, band)
    # green-screen / key fringe on the edge (never on green art: the colour
    # must differ from the solid pixel a few px inside)
    din = ndi.distance_transform_edt(mask)
    R, G, B = [rgb[..., i].astype(int) for i in range(3)]
    greenish = (G > R + 25) & (G > B + 15)
    gband = mask & (din <= 3.5) & greenish
    if gband.any():
        inner = mask & (din > 4) & ~greenish
        rgb = fill_band_colors(rgb, inner, gband)
        stats["green_fringe_px"] = int(gband.sum())
    stats["specks_in_outline"] = despeckle_outline(rgb, mask)
    # (e) dark outline: one smooth, solid, uniform black stroke; effects get none
    alpha_src = alpha.copy()
    eff = np.zeros_like(mask)
    if not style_white and not effects_only:
        med, gaps = dark_band_width(rgb, mask)
        rough = roughness(mask)
        stats["dark_stroke_px"] = None if med is None else round(med, 1)
        stats["dark_stroke_gaps"] = None if gaps is None else round(gaps, 3)
        stats["rough"] = round(rough, 3)
        if med is not None:
            rgb, mask, wr, eff = rebuild_dark_stroke(rgb, mask, alpha_src)
            if wr is not None:
                stats["dark_stroke_rebuilt"] = round(wr, 1)
    elif effects_only:
        eff = mask.copy()
    # (f) white sticker stroke
    if style_white:
        med, sd = stroke_stats(rgb, mask)
        stats["stroke_px"] = None if med is None else round(med, 1)
        if sd is not None and sd > MAX_STROKE_STD:
            rgb2, mask2, wr = rebuild_white_stroke(rgb, mask)
            changed = int((mask2 ^ mask).sum())
            if wr is not None and changed <= 0.03 * mask.sum():
                rgb, mask = rgb2, mask2
                stats["stroke_rebuilt"] = wr
            else:
                stats["stroke_rebuild_skipped"] = changed
    out_alpha = aa_alpha(mask)
    # effects keep their own soft/translucent alpha (never a hard cut-out edge)
    if eff.any():
        soft = eff & (alpha_src < 245)
        out_alpha = np.where(soft, np.minimum(out_alpha, alpha_src), out_alpha).astype(np.uint8)
        stats["effect_px"] = int(eff.sum())
    rgb[out_alpha == 0] = 0
    out = np.dstack([rgb, out_alpha])
    return Image.fromarray(out, "RGBA"), stats


def check(img):
    """Quality checker. Returns (passed, metrics)."""
    a = np.array(img.convert("RGBA"))
    alpha = a[..., 3]
    vis = alpha > 0
    lab, n = ndi.label(vis, EIGHT)
    sizes = ndi.sum(vis, lab, range(1, n + 1)) if n else np.array([])
    specks = int((sizes < 50).sum())
    big = sizes.max() if n else 0
    fragments = int(((sizes >= 50) & (sizes < KEEP_FRAC * big)).sum())
    mask = alpha >= 128
    dist_to_edge = np.minimum(ndi.distance_transform_edt(mask), ndi.distance_transform_edt(~mask))
    semi = (alpha >= 10) & (alpha <= 245)
    glowing = (sat(a[..., :3]) > 60) | (lum(a[..., :3]) > 235)   # effect glow, allowed to be soft
    far_fringe = int((semi & ~glowing & (dist_to_edge > 2)).sum())
    border = int(alpha[:BORDER].sum() + alpha[-BORDER:].sum() + alpha[:, :BORDER].sum() + alpha[:, -BORDER:].sum() > 0)
    # light fringe outside a dark outline: light, low-sat, semi-transparent
    L, S = lum(a[..., :3]), sat(a[..., :3])
    gray_fringe = int((semi & (L > 110) & (L < 230) & (S < 40) & (not detect_white_stroke(a[..., :3], alpha))).sum())
    m = {"specks": specks, "fragments": fragments, "far_fringe": far_fringe,
         "border_px": border, "gray_fringe": gray_fringe}
    stroke_std = None
    if detect_white_stroke(a[..., :3], alpha):
        _, stroke_std = stroke_stats(a[..., :3], mask)
        m["stroke_std"] = None if stroke_std is None else round(stroke_std, 2)
    fails = []
    if specks > MAX_SPECKS:
        fails.append("specks")
    if fragments:
        fails.append("fragments")
    if far_fringe > MAX_FAR_FRINGE:
        fails.append("fringe")
    if border:
        fails.append("border")
    if gray_fringe > 40:
        fails.append("gray_fringe")
    if stroke_std is not None and stroke_std > MAX_STROKE_STD:
        fails.append("stroke_width")
    if not detect_white_stroke(a[..., :3], alpha):
        med, gaps = dark_band_width(a[..., :3], mask)
        rough = roughness(mask)
        m["rough"] = round(rough, 3)
        if med is not None:
            m["dark_stroke_px"] = round(med, 1)
            m["dark_stroke_gaps"] = round(gaps, 3)
            if gaps > MAX_DARK_GAPS:
                fails.append("dark_stroke")
        if rough > MAX_ROUGH:
            fails.append("rough_outline")
    m["fails"] = fails
    return not fails, m


def qa_sheet(before, after, path, title=""):
    """Before/after on mid-blue and black, plus 3x zooms of the noisiest edges."""
    def on(img, col):
        bg = Image.new("RGBA", img.size, col + (255,))
        bg.alpha_composite(img.convert("RGBA"))
        return bg.convert("RGB")

    if before.size != after.size:
        pb = Image.new("RGBA", after.size, (0, 0, 0, 0))
        pb.paste(before.convert("RGBA"), ((after.width - before.width) // 2, (after.height - before.height) // 2))
        before = pb
    W, H = after.size
    scale = min(1.0, 420 / max(W, H))
    tw, th = int(W * scale), int(H * scale)
    # pick zoom windows: the three edge areas with most change
    b = np.array(before.convert("RGBA"))[..., 3].astype(int)
    c = np.array(after.convert("RGBA"))[..., 3].astype(int)
    diff = ndi.uniform_filter(np.abs(b - c).astype(np.float32), 61)
    zs = 80
    wins = []
    d = diff.copy()
    for _ in range(3):
        y, x = np.unravel_index(np.argmax(d), d.shape)
        x0 = int(np.clip(x - zs // 2, 0, max(W - zs, 0)))
        y0 = int(np.clip(y - zs // 2, 0, max(H - zs, 0)))
        wins.append((x0, y0))
        d[max(y - zs, 0):y + zs, max(x - zs, 0):x + zs] = 0
    Z = zs * 3
    sheet = Image.new("RGB", (tw * 4 + 50, th + 40 + (Z + 20) * 2), (235, 235, 235))
    dr = ImageDraw.Draw(sheet)
    cols = [("BEFORE blue", before, (40, 110, 220)), ("AFTER blue", after, (40, 110, 220)),
            ("BEFORE black", before, (0, 0, 0)), ("AFTER black", after, (0, 0, 0))]
    for i, (lab, im, col) in enumerate(cols):
        sheet.paste(on(im, col).resize((tw, th), Image.LANCZOS), (10 + i * (tw + 10), 30))
        dr.text((10 + i * (tw + 10), 10), lab, fill=(0, 0, 0))
    dr.text((10 + 2 * (tw + 10), th + 32), title, fill=(0, 0, 0))
    y = th + 50
    for row, (im_label, im) in enumerate([("before", before), ("after", after)]):
        for j, (x0, y0) in enumerate(wins):
            for k, col in enumerate([(40, 110, 220), (0, 0, 0)]):
                crop = on(im, col).crop((x0, y0, x0 + zs, y0 + zs)).resize((Z, Z), Image.NEAREST)
                px = 10 + (j * 2 + k) * (Z + 8)
                if px + Z < sheet.width:
                    sheet.paste(crop, (px, y + row * (Z + 20)))
        dr.text((10, y + row * (Z + 20) - 12), f"3x {im_label}", fill=(0, 0, 0))
    sheet.save(path)


def main(argv):
    if argv and argv[0] == "--check":
        ok, m = check(Image.open(argv[1]))
        print(("PASS " if ok else "FAIL ") + json.dumps(m))
        return 0 if ok else 2
    if argv and argv[0] == "--batch":
        src, dst = argv[1], argv[2]
        qa_dir = argv[argv.index("--qa-dir") + 1] if "--qa-dir" in argv else None
        os.makedirs(dst, exist_ok=True)
        results = {}
        for fn in sorted(os.listdir(src)):
            if not fn.lower().endswith(".png"):
                continue
            before = Image.open(os.path.join(src, fn)).convert("RGBA")
            after, st = clean(before)
            after.save(os.path.join(dst, fn), optimize=True)
            ok, m = check(after)
            results[fn] = {"pass": ok, "clean": st, "check": m}
            if qa_dir:
                os.makedirs(qa_dir, exist_ok=True)
                qa_sheet(before, after, os.path.join(qa_dir, fn.replace(".png", "-QA.png")), fn)
            print(("PASS " if ok else "FAIL ") + fn + " " + json.dumps(m))
        with open(os.path.join(dst, "_results.json"), "w") as f:
            json.dump(results, f, indent=1)
        return 0
    src, dst = argv[0], argv[1]
    before = Image.open(src).convert("RGBA")
    after, st = clean(before)
    after.save(dst, optimize=True)
    ok, m = check(after)
    if "--qa" in argv:
        qa_sheet(before, after, argv[argv.index("--qa") + 1], os.path.basename(src))
    print(("PASS " if ok else "FAIL ") + json.dumps({"clean": st, "check": m}))
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
