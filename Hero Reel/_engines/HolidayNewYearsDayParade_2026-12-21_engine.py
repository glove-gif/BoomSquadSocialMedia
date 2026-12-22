#!/usr/bin/env python3
"""Boom Squad hero reel 2026-12-21 run 2: run 3: "New Year Parade" (post Fri 2027-01-01, New Year's Day).
In-session PIL engine. Art loaded ONLY through sprite_layer (no engine strokes)."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place
from speech_bubble import Bubble, draw_bubble, grade

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
B = 0.6244  # beat (s), music grid from 116.309 s of Squad Groove
ART = "/tmp/r2/art/"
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

# ---------------------------------------------------------------- daytime parade world
rng = random.Random(11)
BUILD = []
x = -30
while x < W + 40:
    w = rng.randint(150, 230)
    h = rng.randint(380, 640)
    BUILD.append((x, w, h, rng.choice([(236, 120, 90), (110, 170, 220), (250, 200, 110), (170, 130, 210), (120, 200, 160)])))
    x += w + rng.randint(4, 16)
CONF = [(rng.random() * W, rng.random() * H, rng.uniform(80, 220), rng.random() * 6.28,
         rng.choice([(255, 80, 80), (255, 215, 50), (80, 190, 255), (120, 230, 120), (255, 130, 220), (255, 255, 255)])) for _ in range(150)]
FLAGS = [(255, 80, 80), (255, 215, 50), (80, 190, 255), (120, 230, 120)]
GROUND = 1460

def parade_bg(sun=0.0):
    """Bright winter morning street. sun 0..1 = sunrise progress (warmth)."""
    a = np.zeros((H, W, 4), np.uint8)
    yy = np.linspace(0, 1, H)[:, None]
    top = np.array([70, 150, 235]) * (0.85 + 0.15 * sun)
    bot = np.array([255, 196, 150]) * (0.9 + 0.1 * sun)
    a[..., :3] = np.clip(top + (bot - top) * yy[..., None] ** 1.6, 0, 255).astype(np.uint8)
    a[..., 3] = 255
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    sy = 1180 - 420 * sun
    for r, c in ((230, (255, 236, 170)), (170, (255, 214, 110)), (120, (255, 190, 70))):
        d.ellipse([540 - r, sy - r, 540 + r, sy + r], fill=c)
    for (bx, bw, bh, col) in BUILD:
        top_y = GROUND - bh
        d.rectangle([bx, top_y, bx + bw, GROUND], fill=col)
        d.rectangle([bx, top_y, bx + bw, top_y + 26], fill=(250, 250, 255))  # snow on roof
        dark = tuple(max(0, c - 60) for c in col)
        for wy in range(top_y + 70, GROUND - 140, 120):
            for wx in (bx + 28, bx + bw - 78):
                d.rectangle([wx, wy, wx + 50, wy + 70], fill=dark)
                d.rectangle([wx + 6, wy + 6, wx + 44, wy + 64], fill=(255, 240, 200))
    # bunting across the street
    for row, y0 in ((0, 760), (1, 900)):
        pts = [(x, y0 + 60 * math.sin(x / W * math.pi)) for x in range(-20, W + 40, 60)]
        d.line(pts, fill=(80, 60, 60), width=4)
        for i, (px, py) in enumerate(pts[:-1]):
            d.polygon([(px + 6, py), (px + 54, py), (px + 30, py + 52)], fill=FLAGS[(i + row) % 4])
    # snowy street
    for i in range(H - GROUND):
        f = i / (H - GROUND)
        d.line([(0, GROUND + i), (W, GROUND + i)], fill=(int(240 - 40 * f), int(244 - 34 * f), int(255 - 20 * f)))
    d.rectangle([0, GROUND, W, GROUND + 18], fill=(200, 210, 230))
    return im

BG_DAWN = parade_bg(0.0)
BG_SUN = parade_bg(1.0)

def confetti(frame, t, amt=1.0, t0=0.0):
    d = ImageDraw.Draw(frame)
    for (cx, cy, sp, ph, col) in CONF[: int(len(CONF) * amt)]:
        y = (cy + sp * (t - t0)) % H
        x = cx + 30 * math.sin(t * 2 + ph)
        a = t * 4 + ph
        w, h = 14 * abs(math.cos(a)) + 3, 8
        d.polygon([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)], fill=col)

def digit(ch, size=300):
    return text_img(ch, size, fill=(255, 205, 40), stroke=(120, 60, 10), sw=14)

def put_float(frame, cx, bottom, has7=True, glow=0.0, t=0.0):
    """Parade float: red cart with gold wheels and big 2027 numbers."""
    d = ImageDraw.Draw(frame)
    w = 820
    d.rounded_rectangle([cx - w / 2, bottom - 200, cx + w / 2, bottom - 60], radius=30, fill=(200, 30, 50))
    d.rectangle([cx - w / 2, bottom - 200, cx + w / 2, bottom - 172], fill=(255, 215, 60))
    for i in range(12):
        px = cx - w / 2 + 34 + i * 68
        d.ellipse([px - 12, bottom - 132, px + 12, bottom - 108],
                  fill=LIGHT[(i + int(t * 6)) % 5] if glow > 0.5 else (255, 240, 200))
    for wx in (cx - w / 2 + 120, cx + w / 2 - 120):
        d.ellipse([wx - 62, bottom - 124, wx + 62, bottom], fill=(255, 196, 40))
        d.ellipse([wx - 26, bottom - 88, wx + 26, bottom - 36], fill=(160, 90, 20))
    chars = "2027" if has7 else "202"
    for i, ch in enumerate(chars):
        im = digit(ch)
        bob = 8 * math.sin(t * math.pi / B + i) if glow > 0.5 else 0
        place(frame, im, (cx - 330 + i * 190 - im.width / 2 + 60, bottom - 180 - im.height - bob))
    if not has7:
        # empty peg where the 7 was
        d.rectangle([cx + 230 + 40, bottom - 215, cx + 230 + 80, bottom - 185], fill=(120, 60, 10))

LIGHT = [(255, 70, 70), (255, 220, 60), (80, 200, 255), (120, 255, 120), (255, 140, 230)]

def hook_banner(frame, t):
    if t > 2.45:
        return
    op = 1.0 if t < 2.2 else max(0, 1 - (t - 2.2) / 0.25)
    d = ImageDraw.Draw(frame, "RGBA")
    y0, y1 = 236, 520
    d.rounded_rectangle([60, y0, W - 60, y1], radius=36, fill=(25, 40, 130, int(235 * op)))
    put_text(frame, "NO-BOTS CRASHED THE", W / 2, y0 + 78, 84, opacity=op)
    put_text(frame, "NEW YEAR PARADE!", W / 2, y0 + 200, 96, fill=(255, 215, 60), opacity=op)

def rays(fr, t, c1, c2, cx=540, cy=900):
    d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, W, H], fill=c1)
    n = 18
    for i in range(n):
        a0 = t * 0.6 + i * 2 * math.pi / n
        a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0)),
                   (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=c2)

HS = {"buster": 1.0, "ratchet": 0.84, "captain": 1.3}

# ---------------------------------------------------------------- scenes
def scene1(t):
    """0-2.2 cold open: a No-Bot Brute runs off with the 7 of the 2027 float; Buster slams into it."""
    fr = BG_DAWN.copy()
    hit = bt(1)  # 0.62
    put_float(fr, 820, 1560, has7=False, t=t)
    if t < hit:
        bx = 380 - 120 * t
        put(fr, S("base-brute-0", 420), bx, 1820 - 12 * abs(math.sin(t * 12)))
        seven = digit("7", 240)
        place(fr, seven, (bx - seven.width / 2, 1820 - 420 - seven.height + 20 + 10 * math.sin(t * 12)))
    else:
        u = t - hit
        put(fr, S("hit-brute-2", 360), 320 + 380 * u, 1820 - 260 * u + 420 * u * u, angle=-u * 220)
        seven = digit("7", 240).rotate(u * 400, expand=True, resample=Image.BICUBIC)
        sx, sy = 320 + 360 * u, 1250 - 1000 * u + 330 * u * u
        place(fr, seven, (sx - seven.width / 2, sy - seven.height / 2))
        if u > 0.7:
            v = u - 0.7
            put(fr, S("base-drone-0", 280), 1200 - 760 * v, sy + 20, angle=10)
    if t < hit + 0.15:
        f = ease_out(t / (hit + 0.15))
        put(fr, S("run-buster-1", 560), -120 + 250 * f, 1840)
    else:
        put(fr, S("atk-buster-2", 560), 150, 1840)
    if hit <= t < hit + 0.5:
        k = ease_out((t - hit) / 0.16)
        burst(fr, 300, 1560, 210 * k, rot=t * 3)
        put_text(fr, "WHAM!", 300, 1560, 116, scale=k)
    hook_banner(fr, t)
    return fr

def scene2(t):
    """2.2-4.4 Vylex: no new year!"""
    fr = Image.new("RGBA", (W, H))
    rays(fr, t, (40, 20, 90), (90, 30, 140), cy=1100)
    u = t - 2.2
    put(fr, S("scheme-vylex-1", int(740 + 40 * min(u, 2.0))), 400, 1720 + 50 * (1 - ease_out(u / 0.3)))
    # Flying No-Bot carries the 7 across behind
    dx = -200 + 700 * u
    seven = digit("7", 220)
    put(fr, flipS("base-drone-0", 260), dx + 120, 1480)
    place(fr, seven, (dx + 120 - seven.width / 2, 1460))
    if t >= 2.35:
        put_text(fr, "NO NEW YEAR,", W / 2, 360, 104, scale=pop(t, 2.35) or 0)
    if t >= bt(5) - 0.15:
        put_text(fr, "NO FRESH START!", W / 2, 500, 104, scale=pop(t, bt(5) - 0.15) or 0, fill=(255, 215, 60))
    return fr

ROLL = [("dance-buster-1", "atk-buster-2", "BUSTER", (60, 160, 240), "buster"),
        ("dance-ratchet-0", "dance-ratchet-2", "RATCHET", (255, 140, 40), "ratchet"),
        ("dance-captain-2", "dance-captain-2", "BLAST CAPTAIN", (230, 60, 80), "captain")]

def scene3(t):
    """4.4-6.9 parade-balloon roll call."""
    fr = BG_SUN.copy()
    d = ImageDraw.Draw(fr, "RGBA")
    d.rectangle([0, 0, W, H], fill=(30, 60, 140, 110))
    confetti(fr, t, 0.6)
    if t >= 4.45:
        put_text(fr, "PARADE PATROL, GO!", W / 2, 330, 88, scale=pop(t, 4.45) or 0, fill=(255, 215, 60))
    starts = [bt(8), bt(9), bt(10)]  # 5.00, 5.62, 6.24
    for i, (a, b, name, col, key) in enumerate(ROLL):
        t0 = starts[i]
        if t < t0:
            continue
        rise = 260 * (1 - ease_out((t - t0) / 0.35))
        cy = 650 + i * 390 + rise
        side = -1 if i % 2 == 0 else 1
        bx = W / 2 + side * 210
        r = 175
        d = ImageDraw.Draw(fr)
        d.line([(bx, cy + r), (bx + 20, cy + r + 140)], fill=(90, 90, 110), width=4)
        d.ellipse([bx - r, cy - r * 1.1, bx + r, cy + r], fill=col)
        d.polygon([(bx - 18, cy + r - 4), (bx + 18, cy + r - 4), (bx, cy + r + 22)], fill=col)
        d.ellipse([bx - r * 0.55, cy - r * 0.8, bx - r * 0.2, cy - r * 0.4], fill=(255, 255, 255))
        fname = a if int((t - t0) / B) % 2 == 0 else b
        bounce = 10 * abs(math.sin((t - t0) * math.pi / B))
        put(fr, S(fname, 300 * HS[key] if key != "captain" else 360), bx, cy + r * 1.0 - bounce)
        put_text(fr, name, W / 2 - side * 255, cy, 88 if len(name) < 10 else 64, scale=pop(t, t0 + 0.05) or 0)
    return fr

def scene4(t):
    """6.9-9.9 Ratchet's hoverboard chase grabs the 7 back."""
    fr = BG_SUN.copy()
    grab = bt(14)  # 8.74
    u = t - 6.9
    # drone flies right -> left high, carrying the 7
    if t < grab:
        dx = 1150 - 300 * u
        dy = 700 + 30 * math.sin(t * 4)
        seven = digit("7", 220)
        place(fr, seven, (dx - seven.width / 2, dy + 170 - seven.height + 150))
        put(fr, S("base-drone-0", 300), dx, dy + 100)
    else:
        v = t - grab
        put(fr, S("hit-drone-1", 280), 600 - 600 * v, 750 - 700 * v, angle=v * 600)
    # Ratchet rises on the hoverboard from bottom right
    if t < grab:
        f = ease_out(u / (grab - 6.9))
        rx, ry = 1100 - 480 * f, 1800 - 900 * f
    else:
        v = t - grab
        rx, ry = 620 - 120 * min(v, 1), 900 + 420 * ease_out(min(v / 0.4, 1)) + 10 * math.sin(t * 6)
    put(fr, flipS("sp-ratchet-1", 560), rx, ry)
    if t >= grab:
        seven = digit("7", 200)
        place(fr, seven, (rx + 230 - seven.width / 2, ry - 330 - seven.height / 2))
    if grab <= t < grab + 0.45:
        k = ease_out((t - grab) / 0.15)
        burst(fr, 560, 700, 190 * k, rot=t * 2)
        put_text(fr, "SNATCH!", 560, 700, 100, scale=k)
    if t >= grab + 0.3:
        put_text(fr, "GOT THE 7!", W / 2, 360, 104, scale=pop(t, grab + 0.3) or 0, fill=(255, 215, 60))
    return fr

def scene5(t):
    """9.9-12.5 Brute guards the float; Blast Captain charges it off; Vylex tantrum."""
    fr = BG_SUN.copy()
    smash = bt(18)  # 11.24
    put_float(fr, 640, GROUND + 330, has7=False, t=t)
    if t < smash:
        put(fr, flipS("atk-brute-3", 520), 820, GROUND + 230 - 10 * abs(math.sin(t * 8)))
    else:
        v = t - smash
        bx, by = 820 + 900 * v, GROUND + 230 - 1500 * v + 1300 * v * v
        if bx < W + 400:
            put(fr, flipS("hit-brute-2", 420), bx, by, angle=-v * 500)
    # Blast Captain (adult, 1.3x) charges from the left
    if t < smash:
        f = ease_in_out((t - 9.9) / (smash - 9.9))
        put(fr, S("run-captain-1", 600), -250 + 820 * f, GROUND + 250)
    else:
        put(fr, S("dance-captain-2", 690), 520, GROUND + 250)
    if smash <= t < smash + 0.5:
        k = ease_out((t - smash) / 0.15)
        burst(fr, 760, 1450, 260 * k, rot=t * 2)
        put_text(fr, "KA-BOOM!", 760, 1450, 104, scale=k)
    if 9.95 <= t < smash:
        put_text(fr, "MOVE IT, NO-BOT!", W / 2, 380, 92, scale=pop(t, 9.95) or 0, fill=(255, 255, 255))
    if t >= 11.65:
        f = ease_out((t - 11.65) / 0.2)
        cx, cy, r = 780, 560, int(220 * f)
        if r > 10:
            ins = Image.new("RGBA", (2 * r, 2 * r))
            rays(ins, t, (40, 20, 90), (90, 30, 140), cx=r, cy=r)
            put(ins, S("tantrum-vylex-3", min(2 * r, 820)), r, 2 * r + int(0.25 * r))
            m = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
            ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m)), "L"))
            ImageDraw.Draw(fr).ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(255, 255, 255))
            fr.alpha_composite(ins, (cx - r, cy - r))
            put_text(fr, "CURSES!", cx, cy + r + 66, 80, scale=pop(t, 11.75) or 0, fill=(255, 120, 220))
    return fr

def scene6(t):
    """12.5-18.0 the 7 snaps back, sunrise, confetti; lesson + verse."""
    sun = ease_in_out((t - 12.5) / 1.5)
    fr = Image.blend(BG_DAWN, BG_SUN, sun)
    snap = bt(21)  # 13.11
    if t < snap:
        put_float(fr, 640, 1480, has7=False, t=t)
        f = ease_out((t - 12.5) / (snap - 12.5))
        seven = digit("7")
        place(fr, seven, (640 + 290 - seven.width / 2 + 60, (1300 - seven.height) - 700 * (1 - f)))
    else:
        put_float(fr, 640, 1480, has7=True, glow=1.0, t=t)
        confetti(fr, t, 1.0, t0=snap)
    if snap <= t < snap + 0.4:
        put_text(fr, "SNAP!", 930, 960, 84, scale=ease_out((t - snap) / 0.12), fill=(255, 255, 255))
    # dancing heroes on the beat (pose swap every beat, bounce)
    k = int(t / B)
    bounce = 14 * abs(math.sin(t * math.pi / B))
    put(fr, S("dance-ratchet-0" if k % 2 else "dance-ratchet-2", 400 * HS["ratchet"]), 170, 1880 - bounce)
    put(fr, S("dance-buster-1" if k % 2 else "atk-buster-2", 400), 470, 1880 - bounce)
    put(fr, S("dance-captain-2", 400 * HS["captain"]), 820, 1880 - bounce)
    if 12.6 <= t < 14.1:
        put_text(fr, "HAPPY NEW YEAR!", W / 2, 340, 100, scale=pop(t, 12.6) or 0, fill=(255, 215, 60))
    if t >= 14.1:
        put_text(fr, "A FRESH START", W / 2, 300, 100, scale=pop(t, 14.1) or 0)
        put_text(fr, "EVERY MORNING!", W / 2, 425, 100, scale=pop(t, 14.25) or 0, fill=(255, 215, 60))
    if t >= 15.4:
        op = ease_out((t - 15.4) / 0.3)
        d = ImageDraw.Draw(fr, "RGBA")
        d.rounded_rectangle([60, 510, W - 60, 860], radius=28, fill=(20, 40, 120, int(225 * op)))
        lines = ["\u201c...his mercies never come to an end;",
                 "they are new every morning;",
                 "great is your faithfulness.\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 575 + i * 72, 56, opacity=op, sw=0, font=BG_FONT)
        put_text(fr, "LAMENTATIONS 3:22-23 (ESV)", W / 2, 805, 50, opacity=op, fill=(255, 215, 60), sw=0, font=BG_FONT)
    return fr

LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((860, int(LOGO_IM.height * 860 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")

def endcard(t):
    fr = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(fr)
    for i in range(H):
        f = i / H
        d.line([(0, i), (W, i)], fill=(int(20 + 30 * f), int(40 + 20 * f), int(120 + 40 * f)))
    confetti(fr, t, 0.6)
    s = ease_out((t - 18.0) / 0.25)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(700 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1050, 100, scale=pop(t, 18.15) or 0, fill=(255, 215, 60))
    put_text(fr, "www.theboomsquad.com", W / 2, 1185, 64, scale=pop(t, 18.3) or 0, fill=(255, 255, 255))
    return fr

BUBBLES = []
FLASHES = [bt(1), bt(14), bt(18)]
SHAKES = [(bt(1), 22), (bt(14), 14), (bt(18), 26), (bt(21), 10)]
ZOOM_AT = bt(1) + 0.31  # punch-in on the half-beat at 0.94 s

def raw(t):
    if t < 2.2:
        return scene1(t)
    if t < 4.4:
        return scene2(t)
    if t < 6.9:
        return scene3(t)
    if t < 9.9:
        return scene4(t)
    if t < 12.5:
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
    if ZOOM_AT <= t < 2.2:
        z = 1.0 + 0.14 * ease_out((t - ZOOM_AT) / 0.2)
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
