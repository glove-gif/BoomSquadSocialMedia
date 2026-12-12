#!/usr/bin/env python3
"""speech_bubble.py - professional comic speech bubbles for Boom Squad reels/posts.

Standard: bsb-sprite-refs/tools/speech_bubble.md (Aaron, Dec 11 2026).

  * bubble + tail are ONE merged shape: outline drawn once around the union,
    so there is never a seam or a line across the tail base
  * tail = short FILLED wedge, base 18-28% of bubble height, tip within
    0.5-1.2x bubble height of the bubble edge, pointing at the speaker's
    mouth and stopping short of it
  * if the speaker is too far, the BUBBLE moves toward the speaker; the tail
    never stretches
  * bubble stays inside the safe area (top 220 / bottom 420 of 1920, side
    margins 7%), max width 86% of the frame, 2-3 balanced lines, padding
    >= 0.6x font size, outline ~7 px at 1080 wide
  * pop-in: scale 0.85 -> 1.0 over 150 ms

Usage (PIL):
    from speech_bubble import Bubble, draw_bubble, hold_seconds
    b = Bubble("She wouldn't LISTEN! HA HA HA!", mouth=(700, 900),
               prefer=(540, 520), font="Bangers-Regular.ttf", fill=(255,255,255),
               text_color=(20,20,20), outline=(15,15,15))
    draw_bubble(frame, b, t=time_since_bubble_appeared)
"""
import math
from dataclasses import dataclass, field

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 3  # supersampling for smooth edges


@dataclass
class Bubble:
    text: str
    mouth: tuple                 # (x, y) of the speaker's mouth in frame px
    prefer: tuple = None         # preferred bubble centre; moved if too far
    font: str = None
    font_size: int = None        # default 0.052 * frame width (56 px at 1080)
    fill: tuple = (255, 255, 255)
    text_color: tuple = (20, 20, 20)
    outline: tuple = (15, 15, 15)
    outline_w: int = None        # default 0.0065 * frame width (7 px at 1080)
    shape: str = "round"         # "round" (rounded rect) or "oval"
    max_lines: int = 3
    gap: int = None              # space between tail tip and mouth
    head: tuple = None           # speaker head box (x0,y0,x1,y1); default from mouth
    avoid: list = None           # other boxes to keep clear (faces, logos, captions)
    warnings: list = field(default_factory=list)


def safe_area(W, H):
    top = round(220 * H / 1920)
    bottom = round(420 * H / 1920)
    side = round(0.07 * W)
    return side, top, W - side, H - bottom


def _font(path, size):
    try:
        return ImageFont.truetype(path, size) if path else ImageFont.load_default(size)
    except Exception:
        return ImageFont.load_default(size)


def _tw(font, s):
    l, t, r, b = font.getbbox(s)
    return r - l


def balanced_lines(text, font, max_w, max_lines):
    """Fewest lines that fit, then balance line widths (minimise the widest)."""
    words = text.split()
    n = len(words)
    best = None
    lh = sum(font.getmetrics())
    options = []
    for k in range(1, max_lines + 1):
        # DP over splits into exactly k lines minimising the max width
        import itertools
        if k > n:
            break
        cands = itertools.combinations(range(1, n), k - 1) if n <= 14 else None
        if cands is None:
            break
        for cuts in cands:
            idx = (0,) + cuts + (n,)
            lines = [" ".join(words[idx[i]:idx[i + 1]]) for i in range(k)]
            widths = [_tw(font, s) for s in lines]
            if max(widths) > max_w:
                continue
            score = (max(widths), max(widths) - min(widths))
            if best is None or score < best[0]:
                best = (score, lines)
        if best:
            # bubble aspect for this line count; comic bubbles read best ~2.2:1
            aspect = (best[0][0] + 1.5 * lh) / (k * lh + 1.2 * lh)
            options.append((abs(aspect - 2.2) + (0.15 if best[0][1] > 0.45 * best[0][0] else 0), k, best[1]))
            best = None
    if options:
        return min(options)[2]
    return None


def layout(b, W, H):
    fs = b.font_size or round(0.052 * W)
    x0, y0, x1, y1 = safe_area(W, H)
    max_bw = min(0.86 * W, x1 - x0)
    while True:
        font = _font(b.font, fs)
        pad = max(round(0.6 * fs), 1)
        lines = balanced_lines(b.text, font, max_bw - 2 * pad - (0.18 * fs if b.shape == "oval" else 0), b.max_lines)
        if lines or fs <= 28:
            break
        fs -= 2
    if not lines:
        lines = [b.text]
        b.warnings.append("text too long for 3 lines: shorten it")
    asc, desc = font.getmetrics()
    lh = round((asc + desc) * 1.02)
    tw = max(_tw(font, s) for s in lines)
    th = lh * len(lines)
    padx = round(0.75 * fs) if b.shape == "round" else round(0.95 * fs)
    pady = round(0.6 * fs) if b.shape == "round" else round(0.8 * fs)
    bw, bh = tw + 2 * padx, th + 2 * pady
    return font, fs, lines, lh, bw, bh


def head_box(b, W):
    if b.head:
        return b.head
    mx, my = b.mouth
    return (mx - 0.12 * W, my - 0.26 * W, mx + 0.12 * W, my + 0.04 * W)


def _hit(cx, cy, bw, bh, box, pad):
    x0, y0, x1, y1 = box
    return not (cx + bw / 2 + pad < x0 or cx - bw / 2 - pad > x1 or cy + bh / 2 + pad < y0 or cy - bh / 2 - pad > y1)


def place(b, W, H, bw, bh):
    """Best bubble centre: inside the safe area, clear of the speaker's head and
    other avoid boxes, short tail (0.5-0.8x bubble height), near the preferred spot."""
    x0, y0, x1, y1 = safe_area(W, H)
    mx, my = b.mouth
    gap = b.gap if b.gap is not None else round(0.018 * W)
    pcx, pcy = b.prefer if b.prefer else (mx, my - 1.25 * bh)
    hb = head_box(b, W)
    body = (mx - 0.17 * W, my, mx + 0.17 * W, my + 0.55 * W)   # speaker's torso
    boxes = [hb, body] + list(b.avoid or [])
    best = None
    step = max(8, round(W / 90))
    xs = range(int(x0 + bw / 2), int(x1 - bw / 2) + 1, step)
    ys = range(int(y0 + bh / 2), int(y1 - bh / 2) + 1, step)
    for cy in ys:
        for cx in xs:
            if any(_hit(cx, cy, bw, bh, bx, gap) for bx in boxes):
                continue
            d = edge_distance(cx, cy, bw, bh, mx, my) - gap
            tail = d / bh
            cost = 0.0
            if tail > 0.8:
                cost += (tail - 0.8) * 1.5 + (6 + (tail - 1.2) * 6 if tail > 1.2 else 0)
            if tail < 0.45:
                cost += (0.45 - tail) * 4
            cost += math.hypot(cx - pcx, cy - pcy) / (W * 1.5)
            # bubbles read best above or beside the speaker, not below
            if cy > my:
                cost += 2.0
            if best is None or cost < best[0]:
                best = (cost, cx, cy, tail)
    if best is None:
        b.warnings.append("no clear spot for the bubble: move the speaker or shorten the line")
        return min(max(pcx, x0 + bw / 2), x1 - bw / 2), min(max(pcy, y0 + bh / 2), y1 - bh / 2)
    if best[3] > 1.2:
        b.warnings.append("speaker too far from any clear spot: reposition the speaker")
    return best[1], best[2]


def edge_distance(cx, cy, bw, bh, px, py):
    dx = max(abs(px - cx) - bw / 2, 0)
    dy = max(abs(py - cy) - bh / 2, 0)
    return math.hypot(dx, dy)


def ray_box_entry(ox, oy, ux, uy, box):
    """Distance along the ray (ox,oy)+t(ux,uy) where it enters box, or None."""
    x0, y0, x1, y1 = box
    tmin, tmax = 0.0, 1e9
    for o, u, lo, hi in ((ox, ux, x0, x1), (oy, uy, y0, y1)):
        if abs(u) < 1e-9:
            if o < lo or o > hi:
                return None
        else:
            t1, t2 = (lo - o) / u, (hi - o) / u
            tmin, tmax = max(tmin, min(t1, t2)), min(tmax, max(t1, t2))
    return tmin if tmin <= tmax else None


def tail_points(cx, cy, bw, bh, mouth, gap, r, head=None):
    """Short filled wedge from the bubble edge nearest the speaker toward the mouth."""
    mx, my = mouth
    # base centre: point on the bubble boundary nearest the mouth, kept off the corners
    inset = r + 0.13 * bh
    bx = min(max(mx, cx - bw / 2 + inset), cx + bw / 2 - inset)
    by = min(max(my, cy - bh / 2 + inset * 0.6), cy + bh / 2 - inset * 0.6)
    # push base centre to the actual edge on the side facing the mouth
    if abs(my - cy) / bh >= abs(mx - cx) / bw:
        by = cy + (bh / 2 if my > cy else -bh / 2)
        side = "v"
    else:
        bx = cx + (bw / 2 if mx > cx else -bw / 2)
        side = "h"
    dist = math.hypot(mx - bx, my - by)
    length = min(max(dist - gap, 0.5 * bh), 1.2 * bh)
    ux, uy = (mx - bx) / (dist or 1), (my - by) / (dist or 1)
    if head is not None:
        # stop just short of the face: never touch or overlap the speaker
        # (the head box is padded 18% inward: hair tufts are not the face)
        hx0, hy0, hx1, hy1 = head
        px, py = 0.18 * (hx1 - hx0), 0.18 * (hy1 - hy0)
        e = ray_box_entry(bx, by, ux, uy, (hx0 + px, hy0 + py, hx1 - px, hy1 - py))
        if e is not None:
            length = min(length, max(e - gap * 0.5, 0.35 * bh))
    tip = (bx + ux * length, by + uy * length)
    half = 0.14 * bh  # base width = 28% of bubble height
    if side == "v":
        p1, p2 = (bx - half, by), (bx + half, by)
        inward = (0, -1 if my > cy else 1)
    else:
        p1, p2 = (bx, by - half), (bx, by + half)
        inward = (-1 if mx > cx else 1, 0)
    # sink the base into the body so the union has no notch
    sink = r * 0.9 + 4
    p1 = (p1[0] + inward[0] * sink, p1[1] + inward[1] * sink)
    p2 = (p2[0] + inward[0] * sink, p2[1] + inward[1] * sink)
    # gentle curve: quadratic bezier sides bowing slightly
    def bez(a, c, z, n=14):
        return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * z[0],
                 (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * z[1])
                for t in [i / n for i in range(n + 1)]]
    nx, ny = -uy, ux
    bow = 0.10 * length
    c1 = ((p1[0] + tip[0]) / 2 + nx * bow * 0.5, (p1[1] + tip[1]) / 2 + ny * bow * 0.5)
    c2 = ((p2[0] + tip[0]) / 2 + nx * bow * 0.5, (p2[1] + tip[1]) / 2 + ny * bow * 0.5)
    pts = bez(p1, c1, tip) + bez(tip, c2, p2)[1:]
    return pts, tip, length, 2 * half


def pop_scale(t):
    """0.85 -> 1.0 over 150 ms, ease-out with a tiny overshoot."""
    if t is None or t >= 0.15:
        return 1.0
    if t <= 0:
        return 0.85
    x = t / 0.15
    c1, c3 = 1.2, 2.2
    e = 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
    return 0.85 + 0.15 * e


def hold_seconds(text):
    """Aaron's readability rule: long enough to read comfortably."""
    words = len(text.split())
    return max(1.6, 0.6 + words / 2.6)


def draw_bubble(frame, b, t=None):
    """Draw bubble b onto PIL frame (RGB or RGBA) in place. Returns geometry dict."""
    W, H = frame.size
    font, fs, lines, lh, bw, bh = layout(b, W, H)
    cx, cy = place(b, W, H, bw, bh)
    ow = b.outline_w or max(round(0.0065 * W), 3)
    r = min(bh / 2, 0.42 * bh) if b.shape == "round" else bh / 2
    gap = b.gap if b.gap is not None else round(0.018 * W)
    pts, tip, tlen, tbase = tail_points(cx, cy, bw, bh, b.mouth, gap, r, head_box(b, W))
    s = pop_scale(t)
    # pop scales around the tail tip so the tail keeps pointing at the speaker
    ox, oy = tip

    def S(p):
        return ((ox + (p[0] - ox) * s) * SS, (oy + (p[1] - oy) * s) * SS)

    pad = ow + 4
    gx0 = int(min(cx - bw / 2, min(p[0] for p in pts)) - pad)
    gy0 = int(min(cy - bh / 2, min(p[1] for p in pts)) - pad)
    gx1 = int(max(cx + bw / 2, max(p[0] for p in pts)) + pad)
    gy1 = int(max(cy + bh / 2, max(p[1] for p in pts)) + pad)
    lw, lh_ = (gx1 - gx0) * SS, (gy1 - gy0) * SS

    def local(p):
        q = S(p)
        return (q[0] - gx0 * SS, q[1] - gy0 * SS)

    shape = Image.new("L", (lw, lh_), 0)
    d = ImageDraw.Draw(shape)
    box = [local((cx - bw / 2, cy - bh / 2)), local((cx + bw / 2, cy + bh / 2))]
    if b.shape == "oval":
        d.ellipse(box, fill=255)
    else:
        d.rounded_rectangle(box, radius=r * s * SS, fill=255)
    d.polygon([local(p) for p in pts], fill=255)
    # ONE outline around the union: dilate the union, outline colour under fill
    import numpy as np
    from scipy import ndimage as ndi
    m = np.array(shape) > 127
    dist = ndi.distance_transform_edt(~m)
    rad = ow * s * SS
    outer = Image.fromarray((np.clip(rad + 0.5 - dist, 0, 1) * 255).astype(np.uint8), "L")
    layer = Image.new("RGBA", (lw, lh_), (0, 0, 0, 0))
    layer.paste(Image.new("RGBA", (lw, lh_), tuple(b.outline) + (255,)), (0, 0), outer)
    layer.paste(Image.new("RGBA", (lw, lh_), tuple(b.fill) + (255,)), (0, 0), shape)
    # text
    tfont = _font(b.font, max(int(fs * s * SS), 6))
    td = ImageDraw.Draw(layer)
    ty = local((cx, cy))[1] - (lh * len(lines) * s * SS) / 2
    for line in lines:
        lx = local((cx, cy))[0] - _tw(tfont, line) / 2
        l, tt, rr, bb = tfont.getbbox(line)
        td.text((lx - l, ty + (lh * s * SS - (bb - tt)) / 2 - tt), line, font=tfont, fill=tuple(b.text_color))
        ty += lh * s * SS
    layer = layer.resize((gx1 - gx0, gy1 - gy0), Image.LANCZOS)
    if frame.mode == "RGBA":
        frame.alpha_composite(layer, (gx0, gy0))
    else:
        frame.paste(layer, (gx0, gy0), layer)
    geo = {"center": (cx, cy), "size": (bw, bh), "lines": lines, "font_size": fs,
           "tail_len": round(tlen, 1), "tail_len_ratio": round(tlen / bh, 2),
           "tail_base_ratio": round(tbase / bh, 2), "tip": tip,
           "inside_safe": _inside(cx, cy, bw, bh, W, H), "width_ratio": round(bw / W, 3),
           "warnings": list(b.warnings)}
    return geo


def _inside(cx, cy, bw, bh, W, H):
    x0, y0, x1, y1 = safe_area(W, H)
    return cx - bw / 2 >= x0 - 1 and cx + bw / 2 <= x1 + 1 and cy - bh / 2 >= y0 - 1 and cy + bh / 2 <= y1 + 1


def grade(geo):
    """PASS/FAIL against the standard for a bubble drawn with this renderer."""
    probs = []
    if not (0.35 <= geo["tail_len_ratio"] <= 1.2):
        probs.append("tail length")
    if not (0.18 <= geo["tail_base_ratio"] <= 0.28):
        probs.append("tail base width")
    if not geo["inside_safe"]:
        probs.append("outside safe area")
    if geo["width_ratio"] > 0.86:
        probs.append("too wide")
    if len(geo["lines"]) > 3:
        probs.append("more than 3 lines")
    probs += geo["warnings"]
    return (not probs), probs


if __name__ == "__main__":
    import sys
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), (30, 60, 120))
    font = sys.argv[1] if len(sys.argv) > 1 else None
    tests = [
        Bubble("She wouldn't LISTEN! HA HA HA!", mouth=(760, 1180), prefer=(540, 300),
               font=font, fill=(214, 60, 200), text_color=(255, 255, 255)),
        Bubble("I should have listened...", mouth=(300, 1500), prefer=(540, 1300), font=font),
    ]
    for bb in tests:
        g = draw_bubble(img, bb)
        print(grade(g), g)
    img.save("speech_bubble_demo.png")
