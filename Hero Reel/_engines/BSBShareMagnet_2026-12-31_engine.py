#!/usr/bin/env python3
"""Boom Squad BSB hero reel 2026-12-31: "The Gimme Magnet" (post Tue 2027-01-12).
Vylex's Flying No-Bots fly a giant GIMME magnet into the Squad's playroom and every toy zooms to it.
Buster (lead): "Hey! Those are our toys!"  Baboom (tug-of-war on the toy chest): "Whoa, it's too strong! Pull harder!"
BeBot spots the GREEDY POWER meter: "Beep boop! That magnet runs on GREEDY!"  Buster: "Then let's SHARE instead!"
Each toy they hand to a friend drains the meter (Baboom: "Here, Buster! You take one!"); the magnet fizzles and CLUNKs,
Vylex throws a tantrum. Dance + Hebrews 13:16 card. BeBot: "Sharing is caring! Beep boop!" Buster: "Join the Squad!"
Lesson: share what you have (Hebrews 13:16).
Music: music/instrumentals/music-level.mp3 (instrumental) from 57.469 s, ~95.7 BPM beat grid (librosa).
In-session PIL engine. Art = Drive "BSB Sprites" numbered frames, loaded ONLY through sprite_layer;
bubbles through speech_bubble. Props/effects drawn with fills only (no outlines)."""
import math, sys, random, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place
from speech_bubble import Bubble, draw_bubble, grade

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
S0 = 57.469
ART = "/tmp/r/art/"
LG = "/tmp/r/fonts/luckiest.ttf"
BGF = "/tmp/r/fonts/bangers.ttf"
LOGO = "/home/claude/boomsquadsocialmedia/bsb-comic-assets/BSB00-v2/bsbv1-logo-tbs-buddies.png"
_beats = json.load(open("/tmp/r/beats_level.json"))["beats"]
BEATS = [b - S0 for b in _beats if b >= S0 - 0.01]


def bt(k):
    return BEATS[k]


BAD_GEO = []
_spr = {}


def S(name, h, flip=False):
    h = int(round(h / 4.0) * 4)
    k = (name, h, flip)
    if k not in _spr:
        im = load_character(ART + name + ".png", height=h)
        _spr[k] = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    return _spr[k]


def put(frame, im, cx, bottom, opacity=1.0, angle=0.0):
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    place(frame, im, (cx - im.width / 2, bottom - im.height), opacity)
    return im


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
    x = (t - t0) / dur
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return 0.6 + 0.48 * math.sin(x * math.pi * 0.62) / math.sin(math.pi * 0.62) - 0.08 * max(0, x - 0.8) / 0.2


_txt = {}


def text_img(s, size, fill=(255, 255, 255), stroke=(20, 30, 80), sw=None, font=LG):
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
    if im.width > W - 110:
        r = (W - 110) / im.width
        im = im.resize((int(im.width * r), int(im.height * r)), Image.BICUBIC)
    place(frame, im, (cx - im.width / 2, cy - im.height / 2), opacity)


def burst(frame, cx, cy, r, color=(255, 255, 255), inner=(255, 220, 90), n=14, rot=0.0):
    """complete star burst on the full frame (never cropped to a box)."""
    if r < 4:
        return
    d = ImageDraw.Draw(frame)
    for col, rr in ((inner, r), (color, r * 0.78)):
        pts = []
        for i in range(n * 2):
            a = rot + i * math.pi / n
            rad = rr if i % 2 == 0 else rr * 0.55
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        d.polygon(pts, fill=col)


def overlay(fr, xy, fill, radius=0):
    lay = Image.new("RGBA", fr.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if radius:
        d.rounded_rectangle(xy, radius=radius, fill=fill)
    else:
        d.rectangle(xy, fill=fill)
    fr.alpha_composite(lay)


def rays(fr, t, c1, c2, cx=540, cy=900):
    d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, fr.width, fr.height], fill=c1)
    n = 18
    for i in range(n):
        a0 = t * 0.6 + i * 2 * math.pi / n
        a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0)),
                   (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=c2)


# ---------------------------------------------------------------- lemon-and-cobalt playroom (snow day indoors)
GROUND = 1650


def playroom():
    im = Image.new("RGBA", (W, H), (255, 222, 96, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 120):
        d.rectangle([x, 0, x + 56, 1400], fill=(255, 236, 150))
    # window with a snowy day outside
    wx0, wy0, wx1, wy1 = 600, 640, 990, 1060
    d.rounded_rectangle([wx0 - 22, wy0 - 22, wx1 + 22, wy1 + 22], radius=26, fill=(255, 255, 255))
    for i in range(wy1 - wy0):
        f = i / (wy1 - wy0)
        d.line([(wx0, wy0 + i), (wx1, wy0 + i)], fill=(int(120 + 80 * f), int(185 + 45 * f), 255))
    d.ellipse([wx0 - 60, wy1 - 90, wx0 + 260, wy1 + 60], fill=(250, 252, 255))
    d.ellipse([wx0 + 160, wy1 - 70, wx1 + 60, wy1 + 70], fill=(240, 246, 255))
    d.rectangle([wx0, wy1 - 10, wx1, wy1], fill=(240, 246, 255))
    d.rectangle([(wx0 + wx1) // 2 - 9, wy0, (wx0 + wx1) // 2 + 9, wy1], fill=(255, 255, 255))
    d.rectangle([wx0, (wy0 + wy1) // 2 - 9, wx1, (wy0 + wy1) // 2 + 9], fill=(255, 255, 255))
    # bunting
    for i in range(9):
        x = 40 + i * 120
        col = [(230, 60, 70), (40, 110, 230), (60, 190, 110)][i % 3]
        d.polygon([(x, 230), (x + 100, 230), (x + 50, 320)], fill=col)
    d.rectangle([0, 222, W, 232], fill=(40, 70, 170))
    # toy shelf on the left
    d.rectangle([60, 1080, 470, 1110], fill=(150, 90, 60))
    d.rectangle([60, 1250, 470, 1280], fill=(150, 90, 60))
    for i, col in enumerate([(230, 60, 70), (40, 110, 230), (60, 190, 110), (255, 160, 40)]):
        d.rounded_rectangle([80 + i * 96, 990, 160 + i * 96, 1080], radius=10, fill=col)
    d.ellipse([110, 1150, 210, 1250], fill=(230, 60, 70))
    d.rounded_rectangle([250, 1170, 440, 1250], radius=18, fill=(40, 110, 230))
    # cobalt baseboard and wooden floor
    d.rectangle([0, 1400, W, 1440], fill=(40, 70, 170))
    for i in range(H - 1440):
        f = i / (H - 1440)
        d.line([(0, 1440 + i), (W, 1440 + i)], fill=(int(214 - 30 * f), int(150 - 25 * f), int(96 - 20 * f)))
    for y in range(1500, H, 90):
        d.rectangle([0, y, W, y + 5], fill=(176, 116, 72))
    # cobalt rug
    d.ellipse([90, 1560, 990, 1800], fill=(50, 95, 220))
    d.ellipse([160, 1590, 920, 1770], fill=(80, 130, 240))
    return im


BG = playroom()


def bgframe(t):
    return BG.copy()


# ---------------------------------------------------------------- toys (props, fills only)
RED, BLUE, GREEN, ORANGE, YEL = (230, 60, 70), (40, 110, 230), (60, 190, 110), (255, 160, 40), (255, 215, 50)


def toy(fr, kind, x, y, s=1.0, ang=0.0):
    lay = Image.new("RGBA", (int(260 * s), int(260 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = 130 * s
    if kind == "ball":
        r = 70 * s
        d.ellipse([c - r, c - r, c + r, c + r], fill=RED)
        d.chord([c - r, c - r * 0.35, c + r, c + r * 0.35], 0, 360, fill=(255, 255, 255))
        d.ellipse([c - r * 0.55, c - r * 0.75, c - r * 0.15, c - r * 0.45], fill=(255, 150, 150))
    elif kind.startswith("block"):
        col, letter = {"blockA": (BLUE, "A"), "blockB": (GREEN, "B"), "blockC": (ORANGE, "C")}[kind]
        r = 62 * s
        d.rounded_rectangle([c - r, c - r, c + r, c + r], radius=int(14 * s), fill=col)
        f = F(int(90 * s))
        l, t_, rr, b = f.getbbox(letter)
        d.text((c - (rr + l) / 2, c - (b + t_) / 2), letter, font=f, fill=(255, 255, 255))
    elif kind == "car":
        d.rounded_rectangle([c - 95 * s, c - 20 * s, c + 95 * s, c + 35 * s], radius=int(18 * s), fill=RED)
        d.rounded_rectangle([c - 55 * s, c - 60 * s, c + 45 * s, c - 10 * s], radius=int(16 * s), fill=RED)
        d.rectangle([c - 42 * s, c - 50 * s, c - 6 * s, c - 18 * s], fill=(190, 230, 255))
        d.rectangle([c + 2 * s, c - 50 * s, c + 34 * s, c - 18 * s], fill=(190, 230, 255))
        for wx in (-55, 55):
            d.ellipse([c + wx * s - 26 * s, c + 14 * s, c + wx * s + 26 * s, c + 66 * s], fill=(40, 40, 60))
            d.ellipse([c + wx * s - 10 * s, c + 30 * s, c + wx * s + 10 * s, c + 50 * s], fill=(200, 200, 210))
    elif kind == "star":
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rad = 85 * s if i % 2 == 0 else 38 * s
            pts.append((c + rad * math.cos(a), c + rad * math.sin(a)))
        d.polygon(pts, fill=YEL)
        d.ellipse([c - 22 * s, c - 14 * s, c - 10 * s, c + 2 * s], fill=(60, 40, 30))
        d.ellipse([c + 10 * s, c - 14 * s, c + 22 * s, c + 2 * s], fill=(60, 40, 30))
        d.chord([c - 16 * s, c, c + 16 * s, c + 22 * s], 0, 180, fill=(60, 40, 30))
    elif kind == "rings":
        d.rectangle([c - 8 * s, c - 95 * s, c + 8 * s, c + 70 * s], fill=(200, 140, 90))
        for i, col in enumerate([RED, ORANGE, YEL, GREEN, BLUE]):
            w = (80 - i * 11) * s
            yy = c + 60 * s - i * 30 * s
            d.ellipse([c - w, yy - 20 * s, c + w, yy + 20 * s], fill=col)
        d.ellipse([c - 18 * s, c - 112 * s, c + 18 * s, c - 76 * s], fill=RED)
    if ang:
        lay = lay.rotate(ang, resample=Image.BICUBIC)
    fr.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))


# ---------------------------------------------------------------- the GIMME magnet (prop) + pull streaks (effect, no outline)
def magnet(fr, cx, cy, s=1.0, ang=0.0, power=1.0, wobble=0.0):
    """horseshoe, open end pointing DOWN (rotate with ang). cx, cy = centre of the arc."""
    P = int(560 * s)
    lay = Image.new("RGBA", (P, P), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = P / 2
    R, w = 170 * s, 82 * s
    red = (225, 40, 55) if power > 0.05 else (150, 60, 70)
    d.pieslice([c - R, c - R - 40 * s, c + R, c + R - 40 * s], 180, 360, fill=red)
    d.pieslice([c - R + w, c - R + w - 40 * s, c + R - w, c + R - w - 40 * s], 180, 360, fill=(0, 0, 0, 0))
    d.rectangle([c - R, c - 40 * s, c - R + w, c + 110 * s], fill=red)
    d.rectangle([c + R - w, c - 40 * s, c + R, c + 110 * s], fill=red)
    d.rectangle([c - R, c + 110 * s, c - R + w, c + 180 * s], fill=(215, 220, 232))
    d.rectangle([c + R - w, c + 110 * s, c + R, c + 180 * s], fill=(215, 220, 232))
    d.rectangle([c - R + 10 * s, c + 118 * s, c - R + 26 * s, c + 172 * s], fill=(250, 252, 255))
    d.rectangle([c + R - w + 10 * s, c + 118 * s, c + R - w + 26 * s, c + 172 * s], fill=(250, 252, 255))
    f = F(int(54 * s), BGF)
    lbl = "GIMME!"
    l, t_, r, b = f.getbbox(lbl)
    d.text((c - (r + l) / 2, c - R - 40 * s + w * 0.18 - t_), lbl, font=f, fill=(255, 255, 255))
    if ang or wobble:
        lay = lay.rotate(ang + wobble, resample=Image.BICUBIC)
    fr.alpha_composite(lay, (int(cx - P / 2), int(cy - P / 2)))


def pull_streaks(fr, tx, ty, t, strength=1.0, spread=520):
    """soft violet streaks rushing into the magnet tips (effect: soft, translucent, no outline)."""
    if strength <= 0.02:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r = random.Random(5)
    for i in range(16):
        a = r.uniform(math.pi * 0.35, math.pi * 1.05)
        ph = (t * 1.6 + r.random()) % 1.0
        dist = spread * (1 - ph)
        L = 90 + 60 * r.random()
        x0, y0 = tx + dist * math.cos(a), ty + dist * math.sin(a)
        x1, y1 = tx + (dist + L) * math.cos(a), ty + (dist + L) * math.sin(a)
        al = int(170 * strength * math.sin(ph * math.pi))
        d.line([(x0, y0), (x1, y1)], fill=(190, 120, 255, al), width=12)
    fr.alpha_composite(lay)


def magnet_crew(fr, cx, cy, t, s=1.0, power=1.0, ang=0.0, wobble=0.0):
    """two Flying No-Bots carry the magnet."""
    bob = 18 * math.sin(t * 6)
    put(fr, S("air-nobots-bsb-1", 300 * s), cx - 250 * s, cy + bob + 40 * s)
    put(fr, S("air-nobots-bsb-1", 300 * s, flip=True), cx + 250 * s, cy - bob + 40 * s)
    magnet(fr, cx, cy + bob * 0.5, s, ang, power, wobble)


def meter(fr, t, level, y=420, label=True):
    x0, x1 = 120, W - 120
    overlay(fr, [x0 - 14, y - 40, x1 + 14, y + 40], (35, 30, 90, 235), 30)
    lw = (x1 - x0 - 20) * max(0.0, min(1.0, level))
    if lw > 4:
        col = (225, 40, 55) if level > 0.34 else (255, 160, 40)
        overlay(fr, [x0 + 10, y - 24, x0 + 10 + lw, y + 24], col + (255,), 20)
    if label:
        put_text(fr, "GREEDY POWER", W / 2, y - 92, 74, fill=(255, 110, 120))


# ---------------------------------------------------------------- timing
YANK = bt(1)            # 0.65 magnet yanks every toy, ball ripped from Buster's hands
SC2 = 2.95              # Vylex
SC3 = bt(7)             # 4.48 tug-of-war
SC4 = 7.95              # BeBot: runs on GREEDY
SC5 = 11.1              # share
SHARES = [bt(20), bt(21), bt(22)]   # 12.77 13.42 14.05
CLUNK = bt(23)          # 14.70 magnet fizzles and drops
SC6 = bt(24)            # 15.33 dance + verse
END0 = 18.0
VO = [("buster1", 0.70), ("baboom1", 4.70), ("bebot1", 8.15), ("buster2", 11.30), ("baboom2", 13.20),
      ("bebot2", 15.50), ("buster3", 18.25)]
VOLEN = {"buster1": 1.99, "baboom1": 3.01, "bebot1": 2.76, "buster2": 1.65, "baboom2": 1.88, "bebot2": 2.29, "buster3": 1.27}

HK = 620
HS = {"buster": 1.0, "baboom": 1.0, "bebot": 0.93}


def hero(name, kind, idx, scale=1.0, flip=False):
    return S(f"{kind}-{name}-bsb-{idx}", HK * HS[name] * scale, flip)


def mouth_of(im, cx, bottom, fx=0.5, fy=0.40):
    return (cx - im.width / 2 + fx * im.width, bottom - im.height + fy * im.height)


def headbox(im, cx, bottom):
    top = bottom - im.height
    return (cx - im.width * 0.36, top, cx + im.width * 0.36, top + im.height * 0.46)


def bubble(fr, t, key, text, mouth, prefer, avoid=None, pad=0.15):
    t0 = dict(VO)[key]
    dur = VOLEN[key] + pad
    if not (t0 <= t < t0 + dur):
        return
    geo = draw_bubble(fr, Bubble(text=text, mouth=mouth, prefer=prefer, font=BGF, font_size=74,
                                 avoid=avoid or []), t - t0)
    g = grade(geo)
    if g is not True and g != "PASS" and not (isinstance(g, tuple) and g[0]):
        BAD_GEO.append((round(t, 2), text, g))


BANNER = (60, 300, W - 60, 590)


def hook_banner(fr, t):
    if t > 2.35:
        return
    op = 1.0 if t < 2.1 else max(0, 1 - (t - 2.1) / 0.25)
    x0, y0, x1, y1 = BANNER
    overlay(fr, [x0, y0, x1, y1], (35, 45, 140, int(240 * op)), 36)
    put_text(fr, "VYLEX'S MAGNET", W / 2, y0 + 82, 108, opacity=op)
    put_text(fr, "GRABS EVERYTHING!", W / 2, y0 + 205, 108, fill=(255, 215, 50), opacity=op)


def speed_lines(fr, x, y, h, t, direction=-1):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r = random.Random(int(t * 30))
    for i in range(6):
        yy = y + h * (0.1 + 0.15 * i) + r.uniform(-10, 10)
        L = r.uniform(140, 280)
        if direction < 0:
            d.rounded_rectangle([x - L, yy - 6, x, yy + 6], radius=6, fill=(255, 255, 255, 200))
        else:
            d.rounded_rectangle([x, yy - 6, x + L, yy + 6], radius=6, fill=(255, 255, 255, 200))
    fr.alpha_composite(lay)


def block_wipe(fr, t, tc, dur=0.18):
    """toy-block transition: coloured squares pop in along a diagonal, then pop out (fills only)."""
    u = (t - tc) / dur
    if not (-1 <= u < 1):
        return fr
    d = ImageDraw.Draw(fr)
    cols = [RED, BLUE, GREEN, ORANGE, YEL]
    sz = 180
    for gy in range(0, H // sz + 1):
        for gx in range(0, W // sz + 1):
            k = (gx + gy) / (W // sz + H // sz)
            if u < 0:
                v = ease_out(min(1, max(0, (u + 1) * 1.6 - k * 0.6)))
            else:
                v = ease_out(min(1, max(0, (1 - u) * 1.6 - (1 - k) * 0.6)))
            if v <= 0.02:
                continue
            h = sz * 0.5 * v * 1.04
            cx, cy = gx * sz + sz / 2, gy * sz + sz / 2
            d.rounded_rectangle([cx - h, cy - h, cx + h, cy + h], radius=int(18 * v), fill=cols[(gx * 3 + gy) % 5])
    return fr


# ---------------------------------------------------------------- scene 1: cold open
MAG1 = (780, 820)
TOYS1 = [("ball", 470, 1450), ("blockA", 240, 1560), ("car", 650, 1590), ("star", 860, 1480), ("rings", 120, 1460),
         ("blockB", 380, 1620), ("blockC", 930, 1610)]


def toy_fly(kind, x0, y0, tx, ty, u, k):
    """toy flying from (x0,y0) into the magnet over time u (s), staggered by k."""
    f = ease_in_out(min(1, max(0, (u - 0.05 * k) / 0.55)))
    x = x0 + (tx - x0) * f + 60 * math.sin(f * math.pi) * (1 if k % 2 else -1)
    y = y0 + (ty - y0) * f - 140 * math.sin(f * math.pi)
    return x, y, f


def stuck_pile(fr, cx, cy, s=1.0, t=0.0, n=7):
    """toys stuck to the magnet tips."""
    spots = [(-150, 30, "blockA", -12), (150, 30, "blockC", 14), (-90, 90, "ball", 0), (80, 100, "car", -8),
             (0, 140, "star", 10), (-170, 130, "rings", -18), (180, 120, "blockB", 20)]
    for i, (dx, dy, kind, a) in enumerate(spots[:n]):
        toy(fr, kind, cx + dx * s, cy + (140 + dy) * s + 6 * math.sin(t * 9 + i), 0.8 * s, a + 4 * math.sin(t * 7 + i))


def scene1(t):
    fr = bgframe(t)
    tx, ty = MAG1[0], MAG1[1] + 170
    # magnet + crew (pulling from frame 0)
    power = 1.0
    pull_streaks(fr, tx, ty, t, 1.0 if t < YANK else 1.0)
    u = t - YANK
    # toys: wobble toward the magnet, then rip loose at YANK
    for k, (kind, x0, y0) in enumerate(TOYS1):
        if t < YANK:
            jit = 8 * math.sin(t * 40 + k)
            toy(fr, kind, x0 + jit + 30 * t, y0 - 40 * t * (k % 3), 0.85, jit)
        else:
            x, y, f = toy_fly(kind, x0 + 30 * YANK, y0 - 40 * YANK * (k % 3), tx, ty, u, k)
            if f < 0.98:
                toy(fr, kind, x, y, 0.85 * (1 - 0.15 * f), u * 400 * (1 if k % 2 else -1))
    magnet_crew(fr, MAG1[0], MAG1[1], t)
    if t >= YANK:
        stuck_pile(fr, MAG1[0], MAG1[1], 1.0, t, n=min(7, int(1 + u / 0.08)))
    # Buster: mid-leap from frame 0, reaching for the red ball; ball is ripped away at YANK
    if t < YANK + 0.35:
        f = t / (YANK + 0.35)
        bx, bb = 150 + 230 * f, 1560 - 160 * math.sin(f * math.pi * 0.9)
        speed_lines(fr, bx - 300, bb - 520, 420, t)
        put(fr, hero("buster", "air", 1), bx, bb)
        if t < YANK:
            toy(fr, "ball", bx + 270, bb - 300, 0.85, t * 300)
        else:
            x, y, f2 = toy_fly("ball", bx + 270, bb - 300, tx, ty, u, 0)
            toy(fr, "ball", x, y, 0.85, u * 500)
    else:
        bim = hero("buster", "react", "ib-1")
        put(fr, bim, 330, GROUND)
        bubble(fr, t, "buster1", "Hey! Those are our toys!", mouth_of(bim, 330, GROUND, 0.53, 0.42), (330, 800),
               avoid=([BANNER] if t < 2.35 else []) + [headbox(bim, 330, GROUND)])
    if YANK <= t < YANK + 0.4:
        k = ease_out((t - YANK) / 0.14)
        burst(fr, tx, ty - 40, 330 * k, color=(255, 255, 255), inner=(200, 140, 255), rot=t * 3)
        put_text(fr, "SHWOOMP!", tx - 40, ty + 220, 120, scale=k, fill=(200, 160, 255))
    hook_banner(fr, t)
    return fr


# ---------------------------------------------------------------- scene 2: Vylex
def scene2(t):
    fr = Image.new("RGBA", (W, H))
    rays(fr, t, (90, 20, 110), (150, 40, 170), cy=1200)
    u = t - SC2
    name = "taunt-vylex-bsb-1" if t >= SC2 + 0.75 else "scheme-vylex-bsb-1"
    put(fr, S(name, 960), 330, 1880 + 60 * (1 - ease_out(u / 0.3)))
    magnet_crew(fr, 790, 1020, t, 0.8)
    stuck_pile(fr, 790, 1020, 0.8, t)
    put_text(fr, "ALL MINE!", W / 2, 400, 120, scale=pop(t, SC2 + 0.05) or 0, fill=(255, 150, 230))
    put_text(fr, "MINE! MINE! MINE!", W / 2, 535, 96, scale=pop(t, SC2 + 0.6) or 0)
    return fr


# ---------------------------------------------------------------- scene 3: tug-of-war on the toy chest
MAG3 = (860, 720)


def chest(fr, cx, ground, s=1.0, jit=0.0):
    d = ImageDraw.Draw(fr)
    w, h = 190 * s, 170 * s
    x0, y0 = cx - w + jit, ground - h * 2
    # toys poking out
    toy(fr, "rings", cx - 60 * s + jit, y0 - 20 * s, 0.75 * s, -10)
    toy(fr, "star", cx + 70 * s + jit, y0 - 10 * s, 0.7 * s, 12)
    d.rounded_rectangle([x0, y0, x0 + 2 * w, ground], radius=int(18 * s), fill=(176, 104, 60))
    d.rectangle([x0, y0 + 40 * s, x0 + 2 * w, y0 + 70 * s], fill=(140, 80, 46))
    d.rectangle([x0, ground - 70 * s, x0 + 2 * w, ground - 40 * s], fill=(140, 80, 46))
    d.rounded_rectangle([cx - 30 * s + jit, y0 + 90 * s, cx + 30 * s + jit, y0 + 150 * s], radius=10, fill=(255, 215, 50))
    return (x0, (y0 + ground) / 2)


def tug_layout(t, pull=0.0):
    """positions for the tug: pull 0..1 = how far the chest has slid toward the magnet."""
    cx = 815 + 40 * pull
    return cx


def scene3(t, with_bebot=False):
    fr = bgframe(t)
    u = t - SC3
    pull = min(1.0, u / 3.2) if not with_bebot else 1.0
    jit = 6 * math.sin(t * 45)
    ccx = tug_layout(t, pull)
    pull_streaks(fr, MAG3[0], MAG3[1] + 150, t, 0.8, 420)
    magnet_crew(fr, MAG3[0], MAG3[1], t, 0.7)
    stuck_pile(fr, MAG3[0], MAG3[1], 0.7, t)
    hx, hy = chest(fr, ccx, GROUND - 10, 0.95, jit)
    # rope from the chest to the heroes' fists
    lean = 9 + 3 * math.sin(t * 12)
    drag = 50 * pull
    bab_x, bus_x = 535 + drag, 150 + drag
    bim = hero("baboom", "atk", 1, 0.95)
    sim = hero("buster", "atk", 1, 0.95)
    bi = put(fr, sim, bus_x, GROUND, angle=lean)
    ai = put(fr, bim, bab_x, GROUND, angle=lean)
    d = ImageDraw.Draw(fr)
    rope_y = GROUND - ai.height * 0.47
    d.line([(bus_x + 60, rope_y + 30), (hx + 10, hy + 10)], fill=(214, 170, 90), width=18)
    d.line([(bus_x + 60, rope_y + 36), (hx + 10, hy + 16)], fill=(184, 140, 70), width=6)
    if not with_bebot:
        for i, (b, word) in enumerate(((bt(8), "HEAVE!"), (bt(10), "HO!"), (bt(12), "HEAVE!"))):
            if b <= t < b + 0.55:
                put_text(fr, word, 800, 1130, 96, scale=pop(t, b, 0.12) or 0, fill=(255, 255, 255))
        bubble(fr, t, "baboom1", "Whoa, it's too strong! Pull harder!",
               (bab_x - 10, GROUND - ai.height * 0.62), (420, 760),
               avoid=[headbox(ai, bab_x, GROUND), headbox(bi, bus_x, GROUND)])
    return fr


# ---------------------------------------------------------------- scene 4: BeBot reads the meter
def scene4(t):
    fr = bgframe(t)
    u = t - SC4
    meter(fr, t, 1.0 - 0.03 * (1 + math.sin(t * 20)) / 2, y=440)
    pull_streaks(fr, 800, 1150, t, 0.7, 380)
    magnet_crew(fr, 800, 1000, t, 0.75)
    stuck_pile(fr, 800, 1000, 0.75, t)
    # "MINE!" sparks flying up into the meter
    for i in range(3):
        ph = ((t - SC4) * 0.8 + i / 3) % 1.0
        put_text(fr, "MINE!", 800 + 150 * math.sin(i * 2.1 + ph * 3), 980 - 400 * ph, 56,
                 opacity=math.sin(ph * math.pi), fill=(255, 150, 160))
    if u < 0.4:
        f = ease_out(u / 0.4)
        put(fr, hero("bebot", "air", 1), -150 + 450 * f, GROUND - 300 * (1 - f))
    else:
        im = hero("bebot", "react", 1, flip=True)
        put(fr, im, 300, GROUND)
        bubble(fr, t, "bebot1", "Beep boop! That magnet runs on GREEDY!", mouth_of(im, 300, GROUND, 0.42, 0.44),
               (330, 780), avoid=[(60, 300, W - 60, 500)])
    return fr


# ---------------------------------------------------------------- scene 5: share!
MAG5 = (830, 720)
BUS5, BAB5, BEB5 = 190, 530, 850


def arc_toy(fr, t, t0, kind, x0, x1, ybase, dur=0.45):
    if t < t0:
        return False
    f = ease_in_out((t - t0) / dur)
    x = x0 + (x1 - x0) * f
    y = ybase - 470 * math.sin(f * math.pi)
    toy(fr, kind, x, y, 0.85, (t - t0) * 360 if f < 1 else 0)
    return f >= 1


def hearts(fr, x, y, t, t0):
    u = t - t0
    if not (0 <= u < 0.8):
        return
    d = ImageDraw.Draw(fr)
    for i in range(5):
        a = -math.pi / 2 + (i - 2) * 0.45
        r = 40 + 260 * ease_out(u / 0.8)
        hx, hy = x + r * math.cos(a), y + r * math.sin(a)
        s = 26 * (1 - u / 0.8) + 8
        col = (255, 90, 140)
        d.ellipse([hx - s, hy - s, hx, hy], fill=col)
        d.ellipse([hx, hy - s, hx + s, hy], fill=col)
        d.polygon([(hx - s, hy - s * 0.45), (hx + s, hy - s * 0.45), (hx, hy + s)], fill=col)


def tantrum_inset(fr, t, t0, t1, cx=830, cy=560):
    if not (t0 <= t < t1):
        return
    f = ease_out((t - t0) / 0.2) * (1 - ease_out((t - (t1 - 0.3)) / 0.3))
    r = int(160 * f)
    if r <= 10:
        return
    ins = Image.new("RGBA", (2 * r, 2 * r))
    rays(ins, t, (90, 20, 110), (150, 40, 170), cx=r, cy=r)
    put(ins, S("tantrum-vylex-bsb-1", min(int(2.3 * r), 960)), r, int(2.3 * r))
    m = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m)), "L"))
    ImageDraw.Draw(fr).ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(255, 255, 255))
    fr.alpha_composite(ins, (cx - r, cy - r))
    put_text(fr, "CURSES!", cx, cy + r + 50, 72, scale=pop(t, t0 + 0.1) or 0, fill=(255, 150, 230))


def puffs(fr, x, y, t, t0):
    u = t - t0
    if not (0 <= u < 0.9):
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(6):
        a = -math.pi / 2 + (i - 2.5) * 0.5
        r = 30 + 180 * ease_out(u / 0.9)
        px, py = x + r * math.cos(a), y + r * math.sin(a) - 60 * u
        s = 40 + 50 * u
        d.ellipse([px - s, py - s, px + s, py + s], fill=(235, 235, 245, int(220 * (1 - u / 0.9))))
    fr.alpha_composite(lay)


def scene5(t):
    fr = bgframe(t)
    level = 1.0
    for i, s in enumerate(SHARES):
        if t >= s + 0.35:
            level = 1.0 - (i + 1) / 3
    meter(fr, t, level, y=440)
    # magnet: hovering until CLUNK, then falls to the floor
    if t < CLUNK:
        wob = 6 * math.sin(t * 30) * (1 - level) * 2
        pull_streaks(fr, MAG5[0], MAG5[1] + 140, t, 0.6 * level, 360)
        magnet_crew(fr, MAG5[0], MAG5[1], t, 0.62, power=level, wobble=wob)
        stuck_pile(fr, MAG5[0], MAG5[1], 0.62, t, n=max(0, int(7 * level + 0.99)))
        if level < 0.9:
            puffs(fr, MAG5[0], MAG5[1] + 80, t, SHARES[1] + 0.35)
    else:
        u = t - CLUNK
        # No-Bots zoom away
        put(fr, S("air-nobots-bsb-1", 186), MAG5[0] - 160 - 600 * u, MAG5[1] - 900 * u)
        put(fr, S("air-nobots-bsb-1", 186, flip=True), MAG5[0] + 160 + 600 * u, MAG5[1] - 900 * u)
        if u < 0.9:
            put_text(fr, "CLUNK!", 380, 580, 104, scale=pop(t, CLUNK + 0.3) or 0, fill=(255, 215, 50))
    if t >= CLUNK:
        u = t - CLUNK
        yy = MAG5[1] + min(1.0, (u / 0.33) ** 2) * (1440 - MAG5[1])
        magnet(fr, 1000, yy, 0.62, ang=(-160 * min(1, u / 0.33)), power=0.0)
        puffs(fr, 1000, min(yy, 1440) - 60, t, CLUNK + 0.33)
    # heroes
    bus_im = hero("buster", "groove", 2) if t >= SHARES[0] - 0.3 else hero("buster", "base", 0)
    put(fr, bus_im, BUS5, GROUND)
    bab_im = hero("baboom", "dance", 0) if t >= SHARES[1] - 0.3 else hero("baboom", "base", 0)
    put(fr, bab_im, BAB5, GROUND)
    beb_im = hero("bebot", "dance", 0) if t >= SHARES[2] - 0.3 else hero("bebot", "base", 0)
    put(fr, beb_im, BEB5, GROUND)
    yb = GROUND - 300
    # shared toys arc between friends on the beat
    if t < SHARES[0]:
        toy(fr, "ball", BUS5 + 120, yb, 0.85)
    elif not arc_toy(fr, t, SHARES[0], "ball", BUS5 + 120, BAB5 - 110, yb):
        pass
    else:
        toy(fr, "ball", BAB5 - 130, GROUND - 40, 0.75)
    if t >= SHARES[1]:
        if arc_toy(fr, t, SHARES[1], "star", BAB5 - 60, BUS5 + 120, yb):
            toy(fr, "star", BUS5 + 140, GROUND - 40, 0.75)
    if t >= SHARES[2] - 0.6:
        if t < SHARES[2]:
            toy(fr, "car", BEB5 - 110, yb + 40, 0.8)
        elif arc_toy(fr, t, SHARES[2], "car", BEB5 - 110, BAB5 + 130, yb + 40):
            toy(fr, "car", BAB5 + 140, GROUND - 40, 0.72)
    for i, s in enumerate(SHARES):
        tgt = [BAB5, BUS5, BAB5][i]
        hearts(fr, tgt, GROUND - 700, t, s + 0.45)
        if s <= t < s + 0.6:
            put_text(fr, "SHARE!", [540, 540, 540][i], 580, 104, scale=pop(t, s, 0.12) or 0, fill=(255, 90, 140))
    heads = [headbox(bus_im, BUS5, GROUND), headbox(bab_im, BAB5, GROUND), headbox(beb_im, BEB5, GROUND)]
    bubble(fr, t, "buster2", "Then let's SHARE instead!", mouth_of(bus_im, BUS5, GROUND, 0.52, 0.42), (330, 780),
           avoid=[(60, 300, W - 60, 500)] + heads)
    bubble(fr, t, "baboom2", "Here, Buster! You take one!", mouth_of(bab_im, BAB5, GROUND, 0.52, 0.40), (540, 780),
           avoid=[(60, 300, W - 60, 500), (690, 400, 1030, 720)] + heads)
    tantrum_inset(fr, t, CLUNK + 0.05, SC6 + 0.25, cx=850, cy=560)
    return fr


# ---------------------------------------------------------------- scene 6: dance + verse
DANCE = {"buster": ("groove", [0, 2]), "baboom": ("dance", [0, 2]), "bebot": ("dance", [0, 2])}
CARD = (70, 430, W - 70, 820)


def beat_index(t):
    k = 0
    for i, b in enumerate(BEATS):
        if b <= t:
            k = i
    return k


def scene6(t):
    fr = bgframe(t)
    for kind, x, a in (("ball", 380, 0), ("star", 700, 10), ("car", 990, 0), ("blockA", 90, -8), ("rings", 560, 0)):
        toy(fr, kind, x, GROUND - 40 + (0 if kind != "rings" else -20), 0.7, a)
    k = beat_index(t)
    bounce = 14 * abs(math.sin(math.pi * (t - BEATS[k]) / max(0.3, BEATS[k + 1] - BEATS[k])))
    pos = {"buster": 190, "baboom": 540, "bebot": 890}
    ims = {}
    for name in ("buster", "baboom", "bebot"):
        kind, fl = DANCE[name]
        im = S(f"{kind}-{name}-bsb-{fl[(k // 2) % len(fl)]}", HK * HS[name] * 0.86)
        put(fr, im, pos[name], GROUND - bounce)
        ims[name] = im
    put_text(fr, "SHARE WHAT YOU HAVE!", W / 2, 330, 104, scale=pop(t, SC6) or 0, fill=(255, 90, 140))
    if t >= 16.05:
        op = ease_out((t - 16.05) / 0.3)
        overlay(fr, list(CARD), (35, 45, 140, int(238 * op)), 30)
        lines = ["\u201cDo not neglect to do good",
                 "and to share",
                 "what you have\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 505 + i * 88, 76, opacity=op, sw=0, font=BGF)
        put_text(fr, "HEBREWS 13:16 (ESV)", W / 2, 775, 54, opacity=op, fill=(255, 215, 50), sw=0, font=BGF)
    im = ims["bebot"]
    bubble(fr, t, "bebot2", "Sharing is caring! Beep boop!", mouth_of(im, pos["bebot"], GROUND - bounce, 0.55, 0.44),
           (720, 950), avoid=[CARD, (60, 260, W - 60, 400)] + [headbox(ims[n], pos[n], GROUND) for n in ims])
    return fr


# ---------------------------------------------------------------- end card
LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((820, int(LOGO_IM.height * 820 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")
ENDBG = Image.new("RGBA", (W, H))
_d = ImageDraw.Draw(ENDBG)
for _i in range(H):
    _f = _i / H
    _d.line([(0, _i), (W, _i)], fill=(int(255 - 205 * _f), int(222 - 132 * _f), int(96 + 124 * _f)))


def endcard(t):
    fr = ENDBG.copy()
    s = ease_out((t - END0) / 0.22)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(640 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1110, 104, scale=pop(t, END0 + 0.08) or 0, fill=(255, 215, 50))
    put_text(fr, "www.theboomsquad.com", W / 2, 1240, 66, scale=pop(t, END0 + 0.16) or 0)
    if t >= END0 + 0.2:
        f = ease_out((t - END0 - 0.2) / 0.3)
        put(fr, hero("buster", "groove", 0, 0.78), 540, 1880 + 300 * (1 - f))
    return fr


FLASHES = [YANK, CLUNK]
SHAKES = [(YANK, 26), (bt(8), 8), (bt(10), 8), (bt(12), 8), (CLUNK + 0.3, 22)]
ZOOM_AT = YANK


def raw(t):
    if t < SC2:
        fr = scene1(t)
    elif t < SC3:
        fr = scene2(t)
    elif t < SC4:
        fr = scene3(t)
    elif t < SC5:
        fr = scene4(t)
    elif t < SC6:
        fr = scene5(t)
    elif t < END0:
        fr = scene6(t)
    else:
        fr = endcard(t)
    for tc in (SC2, SC3, SC4, SC5, END0):
        if tc - 0.18 <= t < tc + 0.18:
            fr = block_wipe(fr, t, tc)
    return fr


FRAME0 = None


def frame(i):
    t = i / FPS
    fr = raw(t)
    z = 1.0
    if ZOOM_AT <= t < SC2:
        z = 1.0 + 0.08 * ease_out((t - ZOOM_AT) / 0.2)
    if z != 1.0:
        nw, nh = int(W * z), int(H * z)
        big = fr.resize((nw, nh), Image.BILINEAR)
        ox, oy = (nw - W) // 2, int((nh - H) * 0.5)
        fr = big.crop((ox, oy, ox + W, oy + H))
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
            fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), 0.5 * (1 - (t - ts) / 0.1))
    if FRAME0 is not None and t >= DUR - 0.35:
        fr = Image.blend(fr, FRAME0, ease_in_out((t - (DUR - 0.35)) / 0.35))
    return fr


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        FRAME0 = frame(0)
        out = sys.argv[2]
        for tt in [float(x) for x in sys.argv[3].split(",")]:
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
    print("bubble problems:", BAD_GEO[:10], len(BAD_GEO))
