#!/usr/bin/env python3
"""Boom Squad hero reel 2026-12-21 run 2: "Christmas Tree Rescue" (post Sat 2026-12-26).
In-session PIL engine. Art loaded ONLY through sprite_layer (no engine strokes)."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place
from speech_bubble import Bubble, draw_bubble, grade

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
B = 0.3422  # beat (s), music grid from 96.200 s of Joy to the World
ART = "/tmp/r/art/"
LG = "/tmp/r/fonts/luckiest.ttf"
BG_FONT = "/tmp/r/fonts/bangers.ttf"
LOGO = "/home/claude/boomsquadsocialmedia/bsb-comic-assets/BSB00-v2/bsbv1-logo-tbs-only.png"

def bt(k):
    return k * B

_spr = {}
def S(name, h):
    h = int(round(h / 4.0) * 4)
    k = (name, h)
    if k not in _spr:
        ext = ".png" if "vylex" in name else ".webp"
        _spr[k] = load_character(ART + name + ext, height=h)
    return _spr[k]

def flipS(name, h):
    k = ("flip", name, int(round(h / 4.0) * 4))
    if k not in _spr:
        _spr[k] = S(name, h).transpose(Image.FLIP_LEFT_RIGHT)
    return _spr[k]

def put(frame, im, cx, bottom, opacity=1.0, angle=0.0):
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    place(frame, im, (cx - im.width / 2, bottom - im.height), opacity)
    return (cx - im.width / 2, bottom - im.height, cx + im.width / 2, bottom)

_fonts = {}
def F(size, path=LG):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]

def ease_out(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3

def ease_in_out(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)

def pop(t, t0, dur=0.18):
    """0.6 -> 1.08 -> 1.0 pop scale."""
    x = (t - t0) / dur
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return 0.6 + 0.48 * math.sin(x * math.pi * 0.62) / math.sin(math.pi * 0.62) * (1 if x < 0.8 else 1) - (0.08 * max(0, x - 0.8) / 0.2)

_txt = {}
def text_img(s, size, fill=(255, 255, 255), stroke=(15, 15, 15), sw=None, font=LG):
    k = (s, size, fill, stroke, sw, font)
    if k not in _txt:
        f = F(size, font)
        sw_ = sw if sw is not None else max(4, size // 9)
        l, t, r, b = f.getbbox(s, stroke_width=sw_)
        im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4 - l, 4 - t), s, font=f, fill=fill, stroke_width=sw_, stroke_fill=stroke)
        _txt[k] = im
    return _txt[k]

def put_text(frame, s, cx, cy, size, scale=1.0, opacity=1.0, **kw):
    if scale <= 0.01 or opacity <= 0:
        return
    im = text_img(s, size, **kw)
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if im.width > W - 100:  # keep inside safe margins
        r = (W - 100) / im.width
        im = im.resize((int(im.width * r), int(im.height * r)), Image.BICUBIC)
    place(frame, im, (cx - im.width / 2, cy - im.height / 2), opacity)

def burst(frame, cx, cy, r, color=(255, 214, 40), inner=(255, 120, 20), n=14, rot=0.0):
    d = ImageDraw.Draw(frame)
    for col, rr in ((inner, r), (color, r * 0.78)):
        pts = []
        for i in range(n * 2):
            a = rot + i * math.pi / n
            rad = rr if i % 2 == 0 else rr * 0.55
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        d.polygon(pts, fill=col)

# ---------------------------------------------------------------- backgrounds
rng = random.Random(7)
HOUSES = []
x = -40
while x < W + 40:
    w = rng.randint(170, 260)
    h = rng.randint(220, 380)
    HOUSES.append((x, w, h, rng.choice([(70, 40, 90), (40, 50, 100), (90, 45, 60), (45, 70, 90)])))
    x += w + rng.randint(-10, 20)
STARS = [(rng.randint(0, W), rng.randint(0, 1100), rng.random()) for _ in range(140)]
SNOW = [(rng.random() * W, rng.random() * H, rng.uniform(2, 6), rng.uniform(40, 120), rng.random() * 6.28) for _ in range(170)]

def town_bg(lit=0.0):
    im = Image.new("RGBA", (W, H))
    a = np.zeros((H, W, 4), np.uint8)
    yy = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([12, 16, 52]), np.array([70, 40, 110])
    a[..., :3] = (top + (bot - top) * yy[..., None] ** 1.2).astype(np.uint8)
    a[..., 3] = 255
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    for sx, sy, s in STARS:
        r = 1.5 + s * 2
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 230))
    d.ellipse([800, 170, 960, 330], fill=(255, 248, 210))
    d.ellipse([835, 160, 995, 320], fill=(22, 24, 64))  # crescent
    gy = 1430
    for (hx, hw, hh, col) in HOUSES:
        d.rectangle([hx, gy - hh, hx + hw, gy], fill=col)
        d.polygon([(hx - 18, gy - hh), (hx + hw / 2, gy - hh - 110), (hx + hw + 18, gy - hh)], fill=(235, 242, 255))
        for wy in (gy - hh + 50, gy - hh + 150):
            if wy + 70 > gy - 10:
                continue
            for wx in (hx + 30, hx + hw - 80):
                c_off = np.array([40, 40, 70]); c_on = np.array([255, 214, 110])
                c = tuple((c_off + (c_on - c_off) * lit).astype(int))
                d.rectangle([wx, wy, wx + 50, wy + 70], fill=c)
    # snowy ground
    for i in range(H - gy):
        f = i / (H - gy)
        c = (int(225 - 40 * f), int(235 - 35 * f), int(255 - 20 * f))
        d.line([(0, gy + i), (W, gy + i)], fill=c)
    d.ellipse([-200, gy - 40, W + 200, gy + 80], fill=(232, 240, 255))
    return im

BG_DARK = town_bg(0.0)
BG_LIT = town_bg(1.0)

def snow(frame, t, amt=1.0):
    d = ImageDraw.Draw(frame)
    for (sx, sy, r, sp, ph) in SNOW[: int(len(SNOW) * amt)]:
        y = (sy + sp * t) % H
        x = sx + 18 * math.sin(t * 1.3 + ph)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))

# ---------------------------------------------------------------- the tree prop
TR = random.Random(3)
ORN = [(TR.uniform(-0.8, 0.8), TR.uniform(0.12, 0.92), TR.choice([(220, 30, 40), (255, 196, 40), (40, 120, 230), (230, 60, 160)])) for _ in range(22)]
LIGHT_COLS = [(255, 70, 70), (255, 220, 60), (80, 200, 255), (120, 255, 120), (255, 140, 230)]

def tree_img(h, lit=1.0, star=1.0, t=0.0):
    w = int(h * 0.72)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = (w + 40) / 2
    top = 20 + h * 0.10
    trunk_h = h * 0.10
    base = 20 + h - trunk_h
    d.rectangle([cx - h * 0.06, base - 4, cx + h * 0.06, 20 + h], fill=(110, 60, 30))
    tiers = 4
    for i in range(tiers):
        f0 = i / tiers
        ty0 = top + (base - top) * f0 * 0.85
        ty1 = top + (base - top) * (f0 + 1 / tiers) + 10
        half = (w / 2) * (0.38 + 0.62 * (i + 1) / tiers)
        d.polygon([(cx, ty0 - 30), (cx - half, ty1), (cx + half, ty1)], fill=(18, 92, 48))
        d.polygon([(cx, ty0 - 18), (cx - half * 0.9, ty1 - 8), (cx + half * 0.15, ty1 - 8)], fill=(34, 128, 64))
    def on_tree(u, v):
        y = top + (base - top) * v
        half = (w / 2) * (0.25 + 0.75 * v)
        return cx + u * half * 0.8, y
    # garland light strings (4 rows), lit progressively
    for row in range(4):
        v0 = 0.18 + row * 0.2
        row_on = min(max(lit * 4 - row, 0), 1)
        for j in range(9):
            u = -1 + j * 0.25
            x, y = on_tree(u * 0.95, v0 + 0.06 * u)
            col = LIGHT_COLS[(j + row) % 5]
            tw = 0.75 + 0.25 * math.sin(t * 9 + j * 1.7 + row)
            if row_on > 0.5:
                c = tuple(int(cc * tw) for cc in col)
                r = h * 0.017
            else:
                c = (60, 60, 70)
                r = h * 0.012
            d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    for (u, v, col) in ORN:
        x, y = on_tree(u, v)
        r = h * 0.022
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        d.ellipse([x - r * 0.45, y - r * 0.6, x - r * 0.05, y - r * 0.2], fill=(255, 255, 255))
    # star
    sr = h * 0.075 * (0.7 + 0.3 * star)
    sc = (255, 220, 60) if star > 0.5 else (150, 140, 110)
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = sr if i % 2 == 0 else sr * 0.45
        pts.append((cx + rr * math.cos(a), top - 26 + rr * math.sin(a)))
    d.polygon(pts, fill=sc)
    return im

def put_tree(frame, cx, bottom, h, lit=1.0, star=1.0, t=0.0, angle=0.0, chain_top=None):
    im = tree_img(h, lit, star, t)
    if chain_top is not None:
        d = ImageDraw.Draw(frame)
        d.line([chain_top, (cx, bottom - h - 10)], fill=(170, 170, 185), width=8)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    frame.alpha_composite(im, (int(cx - im.width / 2), int(bottom - im.height + (20 if not angle else 0))))

# ---------------------------------------------------------------- hook banner
def hook_banner(frame, t):
    if t > 2.45:
        return
    op = 1.0 if t < 2.2 else max(0, 1 - (t - 2.2) / 0.25)
    d = ImageDraw.Draw(frame, "RGBA")
    y0, y1 = 236, 520
    d.rounded_rectangle([60, y0, W - 60, y1], radius=36, fill=(206, 20, 40, int(235 * op)))
    put_text(frame, "VYLEX STOLE THE", W / 2, y0 + 78, 92, opacity=op)
    put_text(frame, "TOWN'S CHRISTMAS TREE!", W / 2, y0 + 200, 80, fill=(255, 230, 90), opacity=op)

# ---------------------------------------------------------------- scenes
def scene1(t):
    """0-2.05 cold open: Flying No-Bot lifts the tree away; Gavel leaps off a rooftop and smashes it."""
    fr = BG_DARK.copy()
    snow(fr, t)
    hit = bt(2)  # 0.684
    if t < hit:
        dx, dy = 700 + 60 * t, 850 - 80 * t
        put_tree(fr, dx, dy + 600, 520, lit=0.0, star=0.0, t=t, angle=5 * math.sin(t * 5), chain_top=(dx, dy - 20))
        put(fr, S("base-drone-0", 300), dx, dy, angle=-8)
    else:
        u = t - hit
        dx, dy = 740 + 900 * u, 795 - 700 * u
        if dx < W + 300:
            put(fr, S("hit-drone-1", 300), dx, dy, angle=-u * 600)
        tx = 740 - 80 * u
        ty = 1395 + 700 * u * u * 1.6
        put_tree(fr, tx, ty, 520, lit=0.0, star=0.0, t=t, angle=8 + 45 * u)
    # Gavel: already dashing in from frame 0, hammer smash on the beat
    if t < hit - 0.12:
        f = ease_out(t / (hit - 0.12))
        put(fr, S("run-gavel-1", 560), 60 + 300 * f, 1120 - 40 * math.sin(f * math.pi))
    elif t < hit + bt(3):
        put(fr, S("sp-gavel-2", 700), 430, 1085)
    else:
        u = t - hit - bt(3)
        put(fr, S("run-gavel-1", 560), 400 + 260 * u, 1120 + 380 * min(u * 2, 1))
    if hit <= t < hit + 0.5:
        k = ease_out((t - hit) / 0.18)
        burst(fr, 700, 700, 200 * k, rot=t * 3)
        put_text(fr, "POW!", 700, 700, 120, scale=k, fill=(255, 255, 255))
    hook_banner(fr, t)
    return fr

def rays(fr, t, c1, c2, cx=540, cy=900):
    d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, W, H], fill=c1)
    n = 18
    for i in range(n):
        a0 = t * 0.6 + i * 2 * math.pi / n
        a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0)),
                   (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=c2)

def scene2(t):
    """2.05-4.10 Vylex taunts, No-Bot Brute stomps in."""
    fr = Image.new("RGBA", (W, H))
    rays(fr, t, (90, 10, 90), (150, 30, 150), cy=1100)
    u = t - 2.05
    zs = 1.0 + 0.04 * u
    vy = 1700 + 60 * (1 - ease_out(u / 0.3))
    put(fr, S("taunt-vylex-2", int(760 * zs)), 380, vy)
    st = bt(9)  # 3.08 brute stomp
    if t >= 2.6:
        bx = 1300 - 520 * ease_out((t - 2.6) / (st - 2.6))
        by = 1760 - (0 if t >= st else 40 * abs(math.sin((t - 2.6) * 9)))
        put(fr, S("base-brute-0", 520), bx, by)
    if st <= t < st + 0.45:
        put_text(fr, "STOMP!", 800, 1150, 96, scale=ease_out((t - st) / 0.15), fill=(255, 220, 60))
    if t >= 2.15:
        put_text(fr, "NO TREE,", W / 2, 360, 110, scale=pop(t, 2.15) or 0, fill=(255, 255, 255))
    if t >= 2.6:
        put_text(fr, "NO LIGHTS!", W / 2, 500, 110, scale=pop(t, 2.6) or 0, fill=(255, 230, 90))
    return fr

ROLL = [("dance-gavel-1", "dance-gavel-3", "GAVEL", (210, 30, 40), 1.0),
        ("dance-baboom-1", "dance-baboom-3", "BABOOM", (230, 170, 20), 0.94),
        ("atk-scout-2", "atk-scout-2", "SCOUT", (40, 110, 220), 0.88)]

def scene3(t):
    """4.10-6.50 ornament roll call."""
    fr = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(fr)
    for i in range(H):
        f = i / H
        d.line([(0, i), (W, i)], fill=(int(10 + 20 * f), int(70 - 30 * f), int(40 + 10 * f)))
    # string of lights across the top, blinking on the beat
    k = int(t / B)
    for j in range(14):
        x = 40 + j * 77
        y = 205 + 25 * math.sin(j * 0.8)
        col = LIGHT_COLS[(j + k) % 5]
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=col)
    if t >= 4.15:
        put_text(fr, "TREE RESCUE SQUAD!", W / 2, 330, 84, scale=pop(t, 4.15) or 0, fill=(255, 230, 90))
    starts = [bt(13), bt(15), bt(17)]  # 4.45, 5.13, 5.82
    for i, (a, b, name, col, hs) in enumerate(ROLL):
        t0 = starts[i]
        if t < t0:
            continue
        cy = 640 + i * 400
        side = -1 if i % 2 == 0 else 1
        bx = W / 2 + side * 200
        s = ease_out((t - t0) / 0.22)
        swing = 6 * math.sin((t - t0) * 6) * math.exp(-(t - t0) * 2)
        r = 175 * (0.4 + 0.6 * s)
        # hanger + bauble
        d.line([(bx, cy - r - 60), (bx, cy - r)], fill=(220, 200, 120), width=5)
        d.rectangle([bx - 26, cy - r - 18, bx + 26, cy - r + 6], fill=(212, 175, 55))
        d.ellipse([bx - r, cy - r, bx + r, cy + r], fill=col)
        dark = tuple(max(0, c - 70) for c in col)
        d.ellipse([bx - r * 0.95, cy - r * 0.2, bx + r * 0.95, cy + r * 0.95], fill=dark)
        d.ellipse([bx - r * 0.95, cy - r * 0.95, bx + r * 0.95, cy + r * 0.55], fill=col)
        d.ellipse([bx - r * 0.55, cy - r * 0.7, bx - r * 0.25, cy - r * 0.4], fill=(255, 255, 255))
        fname = a if (int((t - t0) / (2 * B)) % 2 == 0) else b
        bounce = 10 * abs(math.sin((t - t0) * math.pi / (2 * B)))
        put(fr, S(fname, 330 * hs), bx, cy + r * 0.9 - bounce, angle=swing)
        put_text(fr, name, W / 2 - side * 250, cy, 92, scale=pop(t, t0 + 0.05) or 0, fill=(255, 255, 255))
    if t >= bt(18) + 0.1:
        pass
    return fr

def scene4(t):
    """6.50-9.40 Baboom's boomerang knocks a second Flying No-Bot; Scout guards the tree."""
    fr = BG_DARK.copy()
    snow(fr, t)
    u = t - 6.5
    throw = bt(20)  # 6.84
    hit = bt(23)    # 7.87
    land = bt(26)   # 8.90
    # drone carrying tree from left to right, high
    if t < hit:
        dx, dy = 300 + 260 * (t - 6.5), 560 + 25 * math.sin(t * 5)
        put_tree(fr, dx, dy + 560, 480, lit=0.0, star=0.0, t=t, angle=4 * math.sin(t * 4), chain_top=(dx, dy - 30))
        put(fr, flipS("base-drone-0", 320), dx, dy + 30)
    else:
        v = t - hit
        dx, dy = 660 + 800 * v, 560 - 600 * v
        if dx < W + 300:
            put(fr, flipS("hit-drone-1", 300), dx, dy, angle=v * 700)
        # tree drops into place at x=560, ground 1640
        if t < land:
            f = (t - hit) / (land - hit)
            tx = 660 - 100 * f
            ty = 1120 + (1640 - 1120) * f * f
            put_tree(fr, tx, ty, 480, lit=0.0, star=0.0, t=t, angle=10 * (1 - f))
        else:
            sq = 1 + 0.05 * math.exp(-(t - land) * 8) * math.cos((t - land) * 30)
            put_tree(fr, 560, 1640, int(480 * sq), lit=0.0, star=0.0, t=t)
    # boomerang
    if throw <= t < hit:
        f = (t - throw) / (hit - throw)
        bx = 330 + (660 + 20 - 330) * f
        by = 1150 + (560 - 1150) * f - 160 * math.sin(f * math.pi)
        dd = ImageDraw.Draw(fr)
        a = t * 30
        L = 70
        p = [(bx + L * math.cos(a), by + L * math.sin(a)), (bx, by), (bx + L * math.cos(a + 1.9), by + L * math.sin(a + 1.9))]
        dd.line(p, fill=(150, 240, 80), width=22, joint="curve")
    if hit <= t < hit + 0.45:
        k = ease_out((t - hit) / 0.15)
        burst(fr, 680, 600, 170 * k, rot=t * 2)
        put_text(fr, "BONK!", 680, 600, 104, scale=k)
    # Baboom lower left
    if t < throw + 0.6:
        bf = "sp-baboom-2" if t >= throw - 0.05 else "atk-baboom-2"
        hb = 560 if bf == "sp-baboom-2" else 520
        bxx = 420 if bf == "sp-baboom-2" else 250
        put(fr, S(bf, hb), bxx, 1800)
    else:
        put(fr, S("dance-baboom-1", 520), 230, 1800)
    # Scout dashes in to guard the tree
    if t >= hit:
        f = ease_out((t - hit) / 0.6)
        if t < land:
            put(fr, flipS("run-scout-1", 470), 1200 - 330 * f, 1800)
        else:
            put(fr, flipS("sp-scout-1", 470), 860, 1800)
    if land <= t < land + 0.4:
        put_text(fr, "THUD!", 560, 1500, 80, scale=ease_out((t - land) / 0.12), fill=(255, 230, 90))
    # Baboom speech bubble (voice line 6.55-8.25)
    if 6.55 <= t < 8.25:
        geo = draw_bubble(fr, Bubble(text="Boomerang, go!", mouth=(262, 1430) if t < throw - 0.05 else (360, 1430),
                                     prefer=(380, 1000), font=LG, font_size=64,
                                     head=(130, 1250, 460, 1480)), t - 6.55)
        BUBBLES.append(("baboom", round(t, 2), grade(geo)))
    return fr

def scene5(t):
    """9.40-12.0 Brute charges the tree; Gavel's hammer KA-BOOM; Vylex tantrum."""
    fr = BG_DARK.copy()
    snow(fr, t)
    smash = bt(32)  # 10.95
    put_tree(fr, 380, 1640, 480, lit=0.0, star=0.0, t=t)
    put(fr, S("atk-scout-2", 450), 150, 1800)
    # brute charging from right
    if t < smash:
        f = (t - 9.4) / (smash - 9.4)
        bx = 1250 - 330 * ease_in_out(f)
        put(fr, flipS("atk-brute-3", 560), bx, 1790 - 14 * abs(math.sin(t * 10)))
    else:
        v = t - smash
        bx, by = 900 + 900 * v, 1790 - 1500 * v + 1200 * v * v
        if bx < W + 400:
            put(fr, flipS("hit-brute-2", 420), bx, by, angle=-v * 500)
    # Gavel
    if t < smash - 0.25:
        f = ease_out((t - 9.4) / 0.7)
        gx = -200 + 760 * f
        put(fr, S("run-gavel-1", 600), gx, 1790)
        mouth = (gx + 96, 1790 - 384)
    else:
        put(fr, S("sp-gavel-2", 660), 680, 1790)
        mouth = (584, 1790 - 376)
    if smash <= t < smash + 0.5:
        k = ease_out((t - smash) / 0.15)
        burst(fr, 860, 1350, 260 * k, rot=t * 2)
        put_text(fr, "KA-BOOM!", 860, 1350, 104, scale=k)
    if 9.55 <= t < 11.25:
        geo = draw_bubble(fr, Bubble(text="Hammer time, No-Bots!", mouth=mouth, prefer=(560, 900),
                                     font=LG, font_size=56,
                                     head=(mouth[0] - 120, mouth[1] - 190, mouth[0] + 110, mouth[1] + 30)), t - 9.55)
        BUBBLES.append(("gavel", round(t, 2), grade(geo)))
    # Vylex tantrum inset (top right) after the smash
    if t >= 11.2:
        f = ease_out((t - 11.2) / 0.2)
        cx, cy, r = 790, 560, int(230 * f)
        if r > 10:
            ins = Image.new("RGBA", (2 * r, 2 * r))
            rays(ins, t, (90, 10, 90), (150, 30, 150), cx=r, cy=r)
            v = S("tantrum-vylex-3", 2 * r * 1.0 if 2 * r * 1.0 < 820 else 820)
            put(ins, v, r, 2 * r + int(0.25 * r))
            m = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
            ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m)), "L"))
            ImageDraw.Draw(fr).ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(255, 255, 255))
            fr.alpha_composite(ins, (cx - r, cy - r))
            put_text(fr, "CURSES!", cx, cy + r + 70, 84, scale=pop(t, 11.3) or 0, fill=(255, 120, 220))
    return fr

def scene6(t):
    """12.0-18.0 the lights come back on; lesson + verse."""
    lit_t = (t - 12.32) / (bt(39) - 12.32)  # rows pop on beats 36..39
    win = ease_in_out((t - 13.7) / 0.7)
    fr = Image.blend(BG_DARK, BG_LIT, win) if win > 0 else BG_DARK.copy()
    snow(fr, t, 0.7)
    star = 1.0 if t >= bt(40) else 0.0
    lit = min(max(lit_t, 0), 1) if t >= 12.32 else 0
    zoom = 1.0
    put_tree(fr, 540, 1560, 640, lit=lit, star=star, t=t)
    if bt(40) <= t < bt(40) + 0.45:
        put_text(fr, "DING!", 540, 880, 80, scale=ease_out((t - bt(40)) / 0.12), fill=(255, 240, 120))
    # dancing heroes, pose swaps every 2 beats, bounce on the beat
    k = int(t / (2 * B))
    bounce = 14 * abs(math.sin(t * math.pi / B))
    put(fr, S("dance-baboom-1" if k % 2 else "dance-baboom-3", 470 * 0.94), 190, 1850 - bounce)
    put(fr, S("atk-scout-2", 470 * 0.88), 905, 1850 - bounce)
    # Gavel front centre-left between Baboom and tree trunk
    put(fr, S("dance-gavel-3" if k % 2 else "dance-gavel-1", 470), 548, 1850 - bounce)
    # message lines
    if 12.3 <= t < 13.6:
        put_text(fr, "THE LIGHTS ARE BACK!", W / 2, 330, 84, scale=pop(t, 12.3) or 0, fill=(255, 230, 90))
    if t >= 13.7:
        put_text(fr, "LET YOUR", W / 2, 300, 120, scale=pop(t, 13.7) or 0, fill=(255, 255, 255))
        put_text(fr, "LIGHT SHINE!", W / 2, 430, 120, scale=pop(t, 13.85) or 0, fill=(255, 220, 60))
    if t >= 15.0:
        op = ease_out((t - 15.0) / 0.3)
        d = ImageDraw.Draw(fr, "RGBA")
        d.rounded_rectangle([60, 520, W - 60, 930], radius=28, fill=(10, 20, 60, int(215 * op)))
        lines = ["\u201c...let your light shine before others,",
                 "so that they may see your good works",
                 "and give glory to your Father",
                 "who is in heaven.\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 578 + i * 70, 54, opacity=op, sw=0, font=BG_FONT)
        put_text(fr, "MATTHEW 5:16 (ESV)", W / 2, 875, 50, opacity=op, fill=(255, 220, 60), sw=0, font=BG_FONT)
    return fr

LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((860, int(LOGO_IM.height * 860 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")

def endcard(t):
    fr = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(fr)
    for i in range(H):
        f = i / H
        d.line([(0, i), (W, i)], fill=(int(14 + 20 * f), int(20 + 10 * f), int(70 + 40 * f)))
    k = int(t / B)
    for j in range(16):
        for (y0, sgn) in ((210, 1), (1520, -1)):
            x = 30 + j * 68
            y = y0 + sgn * 20 * math.sin(j * 0.9)
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=LIGHT_COLS[(j + k) % 5])
    snow(fr, t, 0.5)
    s = ease_out((t - 18.0) / 0.25)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(700 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1050, 100, scale=pop(t, 18.15) or 0, fill=(255, 220, 60))
    put_text(fr, "www.theboomsquad.com", W / 2, 1185, 64, scale=pop(t, 18.3) or 0, fill=(255, 255, 255))
    return fr

BUBBLES = []
FLASHES = [bt(2), bt(23), bt(32)]
SHAKES = [(bt(2), 22), (bt(9), 14), (bt(23), 16), (bt(32), 26), (bt(26), 8)]

def raw(t):
    if t < 2.05:
        return scene1(t)
    if t < 4.10:
        return scene2(t)
    if t < 6.50:
        return scene3(t)
    if t < 9.40:
        return scene4(t)
    if t < 12.0:
        return scene5(t)
    if t < 18.0:
        return scene6(t)
    return endcard(t)

FRAME0 = None
def frame(i):
    global FRAME0
    t = i / FPS
    fr = raw(t)
    # punch-in zoom on beat 3 in the cold open (big change by 1.0 s)
    z = 1.0
    if bt(3) <= t < 2.05:
        z = 1.0 + 0.14 * ease_out((t - bt(3)) / 0.2)
    if z != 1.0:
        nw, nh = int(W * z), int(H * z)
        big = fr.resize((nw, nh), Image.BILINEAR)
        ox, oy = (nw - W) // 2, int((nh - H) * 0.45)
        fr = big.crop((ox, oy, ox + W, oy + H))
    # shake
    dx = dy = 0
    for (ts, amp) in SHAKES:
        if ts <= t < ts + 0.3:
            a = amp * (1 - (t - ts) / 0.3)
            dx += a * math.sin(t * 97); dy += a * math.cos(t * 71)
    if dx or dy:
        bg = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        bg.alpha_composite(fr.resize((W + 60, H + 60), Image.BILINEAR), (int(-30 + dx), int(-30 + dy)))
        fr = bg
    fr = fr.convert("RGB")
    for ts in FLASHES:
        if ts <= t < ts + 0.1:
            fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), 0.55 * (1 - (t - ts) / 0.1))
    # loop: last 0.35 s dissolve back into the opening frame
    if FRAME0 is not None and t >= DUR - 0.35:
        fr = Image.blend(fr, FRAME0, ease_in_out((t - (DUR - 0.35)) / 0.35))
    return fr

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        FRAME0 = frame(0)
        out = sys.argv[2]
        ts = [float(x) for x in sys.argv[3].split(",")]
        for tt in ts:
            frame(int(round(tt * FPS))).save(f"{out}/t{tt:05.2f}.png")
    elif mode == "video":
        import subprocess
        FRAME0 = frame(0)
        out = sys.argv[2]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                              "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(N):
            p.stdin.write(frame(i).tobytes())
            if i % 60 == 0:
                print("frame", i, flush=True)
        p.stdin.close(); p.wait()
        import json
        bad = [b for b in BUBBLES if not b[2][0]]
        print("bubbles graded", len(BUBBLES), "bad", len(bad), json.dumps(BUBBLES[:1] + BUBBLES[-1:], default=str)[:600])
