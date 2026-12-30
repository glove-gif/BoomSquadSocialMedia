#!/usr/bin/env python3
"""Boom Squad hero reel 2026-12-30: "Kind Words vs. the Mean Megaphone" (post Mon 2027-01-11, regular style).
In-session PIL engine. Art loaded ONLY through sprite_layer (no engine strokes, no glow passes on sprites).
Song: squad-power-up-instrumental.mp3 (music/instrumentals, instrumental only) from 79.343 s, ~143.5 BPM (beat 0.418 s).
Voices: official ElevenLabs Boom Squad voices (Scout, Baboom, Buster), 7 lines, captions on screen.
Lesson: mean words only make more mean words; kind words heal (Proverbs 16:24).
Format: talky mini-story with equalizer-bar wipes; teal-and-tangerine city plaza that drains to gray-violet
while Vylex's megaphone blasts, and floods back to color when kind words overload it."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
B = 0.418
ART = "/tmp/r/art/"
LG = "/tmp/r/fonts/luckiest.ttf"
BG_FONT = "/tmp/r/fonts/bangers.ttf"
LOGO = "/home/claude/boomsquadsocialmedia/bsb-comic-assets/BSB00-v2/bsbv1-logo-tbs-only.png"
GROUND = 1880
HS, HB, HU, HV = 460, 500, 500, 720      # Scout < Baboom = Buster ; Vylex adult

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

def pop(t, t0, dur=0.2):
    x = (t - t0) / dur
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return 0.6 + 0.5 * math.sin(x * math.pi * 0.75) / math.sin(math.pi * 0.75) - 0.1 * max(0, x - 0.75) / 0.25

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

def put_text(frame, s, cx, cy, size, scale=1.0, opacity=1.0, maxw=W - 140, **kw):
    if scale <= 0.01 or opacity <= 0:
        return
    im = text_img(s, size, **kw)
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if im.width > maxw:
        r = maxw / im.width
        im = im.resize((int(im.width * r), int(im.height * r)), Image.BICUBIC)
    place(frame, im, (cx - im.width / 2, cy - im.height / 2), opacity)

def burst(frame, cx, cy, r, color=(255, 255, 255), inner=(255, 200, 70), n=14, rot=0.0):
    """Complete star burst drawn straight onto the frame (no crop box, no outline)."""
    d = ImageDraw.Draw(frame)
    for col, rr in ((inner, r), (color, r * 0.72)):
        pts = []
        for i in range(n * 2):
            a = rot + i * math.pi / n
            rad = rr if i % 2 == 0 else rr * 0.52
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        d.polygon(pts, fill=col)

def heart_pts(cx, cy, s, rot=0.0):
    pts = []
    for i in range(40):
        a = i / 40 * 2 * math.pi
        x = 16 * math.sin(a) ** 3
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        x, y = x * s / 16, y * s / 16
        c, sn = math.cos(rot), math.sin(rot)
        pts.append((cx + x * c - y * sn, cy + x * sn + y * c))
    return pts

def speed_lines(frame, y0, y1, t, op=1.0, col=(255, 255, 255)):
    d = ImageDraw.Draw(frame, "RGBA")
    rr = random.Random(int(t * 30))
    for _ in range(9):
        y = rr.uniform(y0, y1)
        x = rr.uniform(-200, 500)
        d.rounded_rectangle([x, y, x + rr.uniform(160, 380), y + 7], radius=3, fill=col + (int(150 * op),))

# ---------------------------------------------------------------- teal & tangerine city plaza
def grad(a, top, bot, stop=0.62):
    yy = np.linspace(0, 1, H)[:, None]
    top, bot = np.array(top), np.array(bot)
    a[..., :3] = np.clip(top + (bot - top) * np.clip(yy[..., None] / stop, 0, 1) ** 1.2, 0, 255).astype(np.uint8)
    a[..., 3] = 255

def city_bg():
    a = np.zeros((H, W, 4), np.uint8)
    grad(a, (40, 190, 205), (255, 196, 130))
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    d.ellipse([700, 700, 960, 960], fill=(255, 236, 170))           # warm sun
    rr = random.Random(11)
    # far skyline (soft teal), near skyline (deep teal) with warm windows
    for layer, (base, col, wcol, hmin, hmax) in enumerate(((1420, (90, 170, 190), None, 260, 520),
                                                           (1500, (20, 110, 140), (255, 210, 120), 220, 460))):
        x = -30
        while x < W + 40:
            bw = rr.randint(110, 190)
            h = rr.randint(hmin, hmax)
            d.rectangle([x, base - h, x + bw, base + 40], fill=col)
            if layer == 0 and rr.random() < 0.4:
                d.rectangle([x + bw // 2 - 6, base - h - 60, x + bw // 2 + 6, base - h], fill=col)
            if wcol:
                for wy in range(base - h + 30, base - 10, 54):
                    for wx in range(x + 18, x + bw - 24, 40):
                        if rr.random() < 0.7:
                            d.rectangle([wx, wy, wx + 20, wy + 28], fill=wcol)
            x += bw + rr.randint(6, 20)
    # plaza floor (tangerine tiles) + curb
    d.rectangle([0, 1520, W, H], fill=(255, 170, 90))
    for y in range(1560, H, 70):
        d.line([(0, y), (W, y)], fill=(240, 140, 70), width=4)
    for x in range(-400, W + 400, 140):
        d.line([(W / 2 + (x - W / 2) * 0.35, 1520), (x, H)], fill=(240, 140, 70), width=4)
    d.rectangle([0, 1510, W, 1530], fill=(250, 230, 200))
    # lamp posts
    for lx in (90, 990):
        d.rectangle([lx - 8, 1120, lx + 8, 1515], fill=(30, 60, 80))
        d.ellipse([lx - 30, 1080, lx + 30, 1140], fill=(255, 240, 180))
    return im

CITY = city_bg()
_gl = {}
def city(gloom):
    """Background drained toward gray-violet by the mean words (characters stay full colour)."""
    g = round(min(max(gloom, 0), 1) * 20) / 20
    if g not in _gl:
        a = np.asarray(CITY).astype(np.float32)
        lum = a[..., :3] @ np.array([0.3, 0.59, 0.11])
        gray = np.stack([lum * 0.62 + 40, lum * 0.55 + 34, lum * 0.70 + 55], -1)
        a[..., :3] = a[..., :3] * (1 - g) + gray * g
        _gl[g] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return _gl[g].copy()

# ---------------------------------------------------------------- props (fills only, no outlines)
def megaphone_layer(scale=1.0, kind=0.0):
    """Vylex's Mean Megaphone pointing left. kind 0..1 shifts it from purple to hot pink as it overloads."""
    s = scale
    pad = 120
    w, h = int(420 * s) + 2 * pad, int(380 * s) + 2 * pad
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx, cy = w / 2, h / 2
    mix = lambda a, b: tuple(int(a[i] + (b[i] - a[i]) * kind) for i in range(3))
    body = mix((115, 45, 160), (255, 90, 170))
    dark = mix((50, 20, 70), (150, 30, 90))
    rim = mix((185, 110, 230), (255, 190, 220))
    # handle + narrow end on the right, wide mouth on the left
    d.rounded_rectangle([cx + 120 * s, cy + 10 * s, cx + 160 * s, cy + 140 * s], radius=int(14 * s), fill=dark)
    d.polygon([(cx + 190 * s, cy - 45 * s), (cx + 190 * s, cy + 45 * s), (cx - 130 * s, cy + 170 * s),
               (cx - 130 * s, cy - 170 * s)], fill=body)
    d.rectangle([cx + 170 * s, cy - 55 * s, cx + 210 * s, cy + 55 * s], fill=dark)
    d.ellipse([cx - 180 * s, cy - 175 * s, cx - 80 * s, cy + 175 * s], fill=rim)
    d.ellipse([cx - 165 * s, cy - 150 * s, cx - 95 * s, cy + 150 * s], fill=dark)
    # Vylex "V" emblem
    vx, vy = cx + 40 * s, cy
    d.polygon([(vx - 45 * s, vy - 45 * s), (vx - 20 * s, vy - 45 * s), (vx, vy + 5 * s), (vx + 20 * s, vy - 45 * s),
               (vx + 45 * s, vy - 45 * s), (vx + 8 * s, vy + 50 * s), (vx - 8 * s, vy + 50 * s)],
              fill=mix((235, 60, 200), (255, 240, 120)))
    return lay

_meg = {}
def draw_megaphone(fr, cx, cy, scale=1.0, kind=0.0, shake=0.0):
    k = (round(scale, 2), round(kind, 2))
    if k not in _meg:
        _meg[k] = megaphone_layer(scale, kind)
    lay = _meg[k]
    fr.alpha_composite(lay, (int(cx - lay.width / 2 + shake), int(cy - lay.height / 2)))

def sound_rings(fr, mx, my, t, scale=1.0, col=(205, 180, 235), op=1.0, dirn=-1):
    """Expanding arcs out of the megaphone mouth (dirn -1 = to the left)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(4):
        ph = ((t / (2 * B)) + i / 4) % 1.0
        r = (60 + 520 * ph) * scale
        a = int(200 * (1 - ph) * op)
        box = [mx - r, my - r * 1.15, mx + r, my + r * 1.15]
        if dirn < 0:
            d.arc(box, 130, 230, fill=col + (a,), width=max(4, int(12 * scale)))
        else:
            d.arc(box, -50, 50, fill=col + (a,), width=max(4, int(12 * scale)))
    fr.alpha_composite(lay)

_bub = {}
def mean_bubble(text, r):
    k = ("m", text, int(r))
    if k not in _bub:
        pad = 40
        sz = int(2 * r + 2 * pad)
        lay = Image.new("RGBA", (sz, int(sz * 0.8)), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        cx, cy = sz / 2, sz * 0.4
        for col, rr in (((70, 52, 92), r), ((98, 74, 126), r * 0.8)):
            pts = []
            n = 11
            for i in range(n * 2):
                a = i * math.pi / n
                rad = rr if i % 2 == 0 else rr * 0.74
                pts.append((cx + rad * 1.25 * math.cos(a), cy + rad * 0.8 * math.sin(a)))
            d.polygon(pts, fill=col)
        im = text_img(text, int(r * 0.42), fill=(255, 110, 110), stroke=(30, 15, 40))
        if im.width > r * 1.9:
            q = r * 1.9 / im.width
            im = im.resize((int(im.width * q), int(im.height * q)), Image.BICUBIC)
        lay.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
        _bub[k] = lay
    return _bub[k]

def kind_bubble(text, r):
    k = ("k", text, int(r))
    if k not in _bub:
        pad = 40
        sz = int(2 * r + 2 * pad)
        lay = Image.new("RGBA", (sz, int(sz * 0.8)), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        cx, cy = sz / 2, sz * 0.4
        d.ellipse([cx - r * 1.25, cy - r * 0.78, cx + r * 1.25, cy + r * 0.78], fill=(255, 205, 70))
        d.ellipse([cx - r * 1.12, cy - r * 0.66, cx + r * 1.12, cy + r * 0.66], fill=(255, 232, 130))
        for hx, hy in ((-1.05, -0.55), (1.0, 0.5)):
            d.polygon(heart_pts(cx + hx * r, cy + hy * r, r * 0.22), fill=(255, 90, 160))
        im = text_img(text, int(r * 0.36), fill=(255, 255, 255), stroke=(205, 40, 125))
        if im.width > r * 2.0:
            q = r * 2.0 / im.width
            im = im.resize((int(im.width * q), int(im.height * q)), Image.BICUBIC)
        lay.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
        _bub[k] = lay
    return _bub[k]

def put_bub(fr, lay, x, y, scale=1.0, opacity=1.0, angle=0.0):
    if scale <= 0.02 or opacity <= 0:
        return
    im = lay
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    place(fr, im, (x - im.width / 2, y - im.height / 2), opacity)

def shards(fr, x, y, k, col=(98, 74, 126), seed=1, n=10):
    """Mean bubble breaking into pieces (fills only)."""
    if k >= 1:
        return
    d = ImageDraw.Draw(fr, "RGBA")
    rr = random.Random(seed)
    a = int(255 * (1 - k))
    for i in range(n):
        ang = rr.uniform(0, 2 * math.pi)
        sp = rr.uniform(250, 520)
        px, py = x + math.cos(ang) * sp * k, y + math.sin(ang) * sp * k + 500 * k * k
        s = rr.uniform(14, 30) * (1 - 0.5 * k)
        d.polygon([(px - s, py), (px, py - s * 0.7), (px + s, py + s * 0.2)], fill=col + (a,))

# ---------------------------------------------------------------- captions (spoken lines)
NAMECOL = {"SCOUT": (235, 50, 50), "BABOOM": (90, 200, 40), "BUSTER": (40, 150, 230)}
CAPS = [(0.30, 2.62, "SCOUT", ["SHIELDS UP! HERE COME", "THE MEAN WORDS!"]),
        (5.05, 8.20, "BABOOM", ["WHOA! MEAN WORDS JUST", "MAKE MORE MEAN WORDS!"]),
        (8.55, 11.05, "SCOUT", ["THEN LET'S FIGHT BACK", "WITH KIND WORDS!"]),
        (11.15, 12.92, "BUSTER", ["YOU'RE AWESOME, BABOOM!"]),
        (13.00, 14.58, "BABOOM", ["YOU'RE THE BEST, BUSTER!"]),
        (15.20, 18.22, "SCOUT", ["KIND WORDS ARE SWEET, JUST", "LIKE THE BIBLE SAYS!"])]
CAP_Y = 640

def captions(fr, t):
    for t0, t1, who, lines in CAPS:
        if t0 <= t < t1:
            op = min(1.0, (t - t0) / 0.12, (t1 - t) / 0.12)
            sc = 0.92 + 0.08 * ease_out((t - t0) / 0.15)
            n = len(lines)
            hgt = 70 * n + 40
            y0 = CAP_Y - hgt / 2
            d = ImageDraw.Draw(fr, "RGBA")
            d.rounded_rectangle([70, y0, W - 70, y0 + hgt], radius=30, fill=(18, 22, 48, int(225 * op)))
            tag = text_img(who, 40, fill=(255, 255, 255), stroke=NAMECOL[who], sw=0)
            tw = tag.width + 36
            d.rounded_rectangle([100, y0 - 34, 100 + tw, y0 + 18], radius=18, fill=NAMECOL[who] + (int(255 * op),))
            place(fr, tag, (118, y0 - 30), op)
            for i, s in enumerate(lines):
                put_text(fr, s, W / 2, y0 + 20 + 35 + i * 70, 58, scale=sc, opacity=op, maxw=W - 190,
                         fill=(255, 255, 255), sw=0, font=LG)

# ---------------------------------------------------------------- hook banner
def hook_banner(frame, t):
    if t > 2.35:
        return
    op = 1.0 if t < 2.1 else max(0, 1 - (t - 2.1) / 0.25)
    d = ImageDraw.Draw(frame, "RGBA")
    y0, y1 = 190, 470
    d.rounded_rectangle([60, y0, W - 60, y1], radius=36, fill=(60, 20, 90, int(238 * op)))
    put_text(frame, "VYLEX'S MEGAPHONE", W / 2, y0 + 82, 94, opacity=op)
    put_text(frame, "MAKES WORDS MEAN!", W / 2, y0 + 196, 100, fill=(255, 120, 120), opacity=op)

# ---------------------------------------------------------------- timeline
S2, S3, S4, S5, S6 = 2.70, 4.55, 8.40, 15.50, 18.25
HIT1 = bt(2)            # 0.836 first mean word slams Scout's shield
PUNCH = bt(12)          # 5.016 Buster punches "GO AWAY!" -> it splits into three
KIND_T = [9.95, 11.25, 13.05]          # kind words launched (Scout, Buster, Baboom)
KIND_FLY = 0.75
POP = bt(35)            # 14.63 the megaphone overloads: KA-BOOM of hearts

SCOUT_X = 380
SHIELD_X = SCOUT_X + 150
FLY = [  # (text, r, y, x at t=0, speed px/s, hits shield?)
    ("NO FAIR!", 120, 1010, 1010, 820, False),
    ("GRRR!", 150, 1440, SHIELD_X + 0.836 * 700, 700, True),
    ("UGH!", 110, 1380, SHIELD_X + bt(4) * 950, 950, True),
    ("HMPH!", 110, 1500, SHIELD_X + bt(5.5) * 950, 950, True),
]

def scene1(t):
    """0-2.70 cold open: mean-word bubbles already streaking in; Scout dashes in and plants her shield: BWOMP."""
    fr = city(0.45)
    sound_rings(fr, 1180, 1250, t, 1.3, op=0.8)
    if t < HIT1:
        f = t / HIT1
        speed_lines(fr, 1450, 1820, t)
        put(fr, S("run-scout-1", HS), 140 + (SCOUT_X - 140) * ease_out(f * 0.8 + 0.2 * f), GROUND - 8 * math.sin(f * 9))
    else:
        u = t - HIT1
        rec = 18 * math.exp(-u * 9)
        put(fr, S("sp-scout-1", HS), SCOUT_X - rec, GROUND)
    for i, (txt, r, y, x0, sp, hits) in enumerate(FLY):
        x = x0 - sp * t
        ty = (x0 - SHIELD_X) / sp
        yy = y + 18 * math.sin(t * 7 + i)
        if hits and t >= ty:
            k = (t - ty) / 0.45
            shards(fr, SHIELD_X + 40, yy, k, seed=i)
            if t < ty + 0.25:
                burst(fr, SHIELD_X + 30, yy, (150 if i == 1 else 95) * ease_out((t - ty) / 0.1), rot=t * 3,
                      inner=(255, 225, 110), color=(255, 255, 255))
            continue
        if x < -300:
            continue
        put_bub(fr, mean_bubble(txt, r), x, yy, angle=6 * math.sin(t * 5 + i))
    hook_banner(fr, t)
    return fr

def vylex_rays(fr, t, c1, c2, cx=540, cy=1000):
    d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, W, H], fill=c1)
    n = 14
    for i in range(n):
        a = t * 0.4 + i * 2 * math.pi / n
        a1 = a + math.pi / n * 0.6
        am = (a + a1) / 2
        d.polygon([(cx, cy), (cx + 2600 * math.cos(a), cy + 2600 * math.sin(a)),
                   (cx + 2900 * math.cos(am), cy + 2900 * math.sin(am)),
                   (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=c2)

def scene2(t):
    """2.70-4.55 Vylex on gray-violet rays with his Mean Megaphone and Flying No-Bots."""
    fr = Image.new("RGBA", (W, H))
    vylex_rays(fr, t, (70, 55, 95), (95, 78, 125), cx=300, cy=1250)
    u = t - S2
    e = ease_out(u / 0.3)
    put(fr, S("taunt-vylex-1" if u < bt(3) else "taunt-vylex-2", HV), 300, GROUND + 80 * (1 - e))
    mx, my = 790, 1240
    blow = 1 + 0.05 * math.sin(t * math.pi / B) ** 2
    draw_megaphone(fr, mx, my, 1.0 * blow)
    sound_rings(fr, mx + 260, my, t, 1.1, dirn=1)
    for i, (bx, by, ph) in enumerate(((820, 870, 0.0), (300, 760, 1.9))):
        e2 = ease_out((u - 0.15 - 0.15 * i) / 0.4)
        im = S("base-drone-0", 230) if i else flipS("base-drone-0", 230)
        put(fr, im, bx + (1 - e2) * (600 if i == 0 else -600), by + 24 * math.sin(t * 5 + ph))
    put_bub(fr, mean_bubble("BLAH!", 90), 960, 1560 + 20 * math.sin(t * 6), scale=pop(t, S2 + 0.5))
    if t >= S2 + 0.12:
        put_text(fr, "MEAN WORDS", W / 2, 300, 110, scale=pop(t, S2 + 0.12))
        put_text(fr, "FOR EVERYONE!", W / 2, 425, 104, scale=pop(t, S2 + 0.22), fill=(255, 120, 120))
    return fr

SPLIT = [("UGH!", -360, -110), ("HMPH!", 0, -230), ("NO!", 330, -110)]
BIG = (620, 1060)

def scene3(t):
    """4.55-8.40 Buster punches the big mean word; it splits into three more. Baboom: mean words make more."""
    gl = 0.45 if t < PUNCH else 0.45 + 0.2 * ease_out((t - PUNCH) / 0.6)
    fr = city(gl)
    sound_rings(fr, 1200, 1000, t, 1.0, op=0.6)
    # Baboom watches from the right
    put(fr, flipS("base-baboom-0", HB), 860, GROUND)
    if t < PUNCH:
        put_bub(fr, mean_bubble("GO AWAY!", 170), BIG[0], BIG[1] + 14 * math.sin(t * 5), angle=4 * math.sin(t * 4))
        f = (t - S3) / (PUNCH - S3)
        if f < 0.45:
            put(fr, S("run-buster-1", HU), 80 + 220 * ease_out(f / 0.45), GROUND)
        else:
            g = ease_in_out((f - 0.45) / 0.55)
            put(fr, S("air-buster-1", 480), 300 + 70 * g, GROUND - 520 * math.sin(g * math.pi * 0.62))
    else:
        u = t - PUNCH
        if u < 0.35:
            put(fr, S("air-buster-1", 480), 370 - 40 * u, GROUND - 420 + 900 * u * u)
        else:
            put(fr, S("base-buster-0", HU), 330, GROUND - 12 * abs(math.sin((u - 0.35) * 8)) * math.exp(-(u - 0.35) * 3))
        if u < 0.4:
            k = ease_out(u / 0.12)
            burst(fr, BIG[0] - 60, BIG[1] + 20, 230 * k, rot=t * 2, n=14, inner=(120, 200, 255), color=(255, 255, 255))
        for j, (txt, dx, dy) in enumerate(SPLIT):
            e = ease_out((u - 0.05) / 0.45)
            x = BIG[0] + dx * e
            y = BIG[1] + dy * e + 16 * math.sin(t * 6 + j * 2)
            put_bub(fr, mean_bubble(txt, 105), x, y, scale=0.4 + 0.6 * e, angle=8 * math.sin(t * 5 + j))
        if u < 0.5:
            put_text(fr, "POW!", BIG[0] - 40, BIG[1] + 20, 130, scale=ease_out(u / 0.12), fill=(120, 210, 255))
    return fr

MEG = (840, 1130)
HOVER = [("UGH!", 210, 980, 0), ("HMPH!", 520, 900, 1), ("NO!", 330, 1150, 2), ("GRRR!", 620, 1180, 3)]

def kind_level(t):
    return sum(1 for k in KIND_T if t >= k + KIND_FLY)

def scene4(t):
    """8.40-15.50 Scout: fight back with KIND words. Three kind words fly into the megaphone; it overloads: KA-BOOM."""
    lv = kind_level(t)
    gl = max(0.0, 0.65 - 0.17 * lv) if t < POP else max(0.0, 0.14 * (1 - ease_out((t - POP) / 0.5)))
    fr = city(gl)
    # Vylex's megaphone hovers on the right, blasting at the heroes; swells and turns pink with every kind word
    if t < POP:
        sc = 0.62 + 0.09 * lv + 0.02 * math.sin(t * 20) * (lv / 3)
        sh = 6 * math.sin(t * 40) * (lv / 3)
        draw_megaphone(fr, MEG[0], MEG[1], sc, kind=lv / 3, shake=sh)
        sound_rings(fr, MEG[0] - 110, MEG[1], t, 0.9, op=0.7 * (1 - lv / 3))
        for i, (bx, by, ph) in enumerate(((990, 1000, 0.3), (700, 960, 2.1))):
            put(fr, S("base-drone-0", 180) if i else flipS("base-drone-0", 180), bx, by + 20 * math.sin(t * 5 + ph))
    else:
        v = t - POP
        for i, (bx, by, vx) in enumerate(((990, 1000, 900), (700, 960, -700))):
            put(fr, S("hit-drone-1", 200) if i == 0 else flipS("hit-drone-1", 200),
                bx + vx * v, by - 900 * v + 1200 * v * v, angle=-400 * v * (1 if i else -1))
    # mean words hovering over the plaza; each kind word turns one of them into a heart
    for i, (txt, x, y, ph) in enumerate(HOVER):
        yy = y + 16 * math.sin(t * 5 + ph)
        if i < lv or t >= POP:
            tt = (KIND_T[i] + KIND_FLY) if i < lv else POP
            k = ease_out((t - tt) / 0.35)
            ImageDraw.Draw(fr).polygon(heart_pts(x, yy - 60 * k, 70 * k), fill=(255, 95, 165))
            continue
        put_bub(fr, mean_bubble(txt, 95), x, yy, angle=6 * math.sin(t * 4 + ph))
    # heroes
    u = t - S4
    e = ease_out(u / 0.35)
    bob = lambda ph: 6 * abs(math.sin((t + ph) * math.pi / B))
    put(fr, S("atk-buster-1" if KIND_T[1] - 0.05 <= t < KIND_T[1] + 0.6 else "base-buster-0", HU),
        -200 + 370 * e, GROUND - (bob(0.1) if t >= POP else 0))
    put(fr, S("atk-scout-1" if KIND_T[0] - 0.05 <= t < KIND_T[0] + 0.6 else "base-scout-0", HS), 505, GROUND)
    put(fr, S("sp-baboom-1" if KIND_T[2] - 0.05 <= t < KIND_T[2] + 0.6 else "base-baboom-0", HB),
        1280 - (1280 - 850) * e, GROUND)
    # kind words fly into the megaphone
    starts = [(560, 1500), (300, 1460), (720, 1420)]
    words = ["THANK YOU!", "YOU'RE AWESOME!", "YOU'RE THE BEST!"]
    for i, kt in enumerate(KIND_T):
        if kt <= t < kt + KIND_FLY:
            f = ease_in_out((t - kt) / KIND_FLY)
            sx, sy = starts[i]
            x = sx + (MEG[0] - 120 - sx) * f
            y = sy + (MEG[1] - sy) * f - 260 * math.sin(f * math.pi)
            put_bub(fr, kind_bubble(words[i], 118), x, y, scale=1.2 - 0.45 * f)
        if kt + KIND_FLY <= t < kt + KIND_FLY + 0.3:
            k = ease_out((t - kt - KIND_FLY) / 0.12)
            burst(fr, MEG[0] - 140, MEG[1], 120 * k, rot=t * 3, inner=(255, 120, 190), color=(255, 240, 160), n=10)
    if t >= POP:
        v = t - POP
        if v < 0.6:
            k = ease_out(v / 0.15)
            burst(fr, MEG[0], MEG[1], 330 * k, rot=t * 2, n=18, inner=(255, 110, 180), color=(255, 240, 150))
            put_text(fr, "KA-BOOM!", 700, MEG[1] - 10, 130, scale=k, fill=(255, 230, 80))
        rr = random.Random(5)
        d = ImageDraw.Draw(fr)
        for j in range(26):
            ang = rr.uniform(0, 2 * math.pi)
            sp = rr.uniform(500, 1200)
            px = MEG[0] + math.cos(ang) * sp * v
            py = MEG[1] + math.sin(ang) * sp * v - 300 * v + 900 * v * v
            if -50 < px < W + 50 and -50 < py < H + 50:
                col = [(255, 95, 165), (255, 220, 80), (80, 220, 230)][j % 3]
                d.polygon(heart_pts(px, py, 26, rot=v * 3 + j), fill=col)
        # Vylex tantrum inset
        if v >= 0.15:
            f2 = ease_out((v - 0.15) / 0.2)
            cx, cy, r = 225, 1010, int(160 * f2)
            if r > 10:
                ins = Image.new("RGBA", (2 * r, 2 * r))
                vylex_rays(ins, t, (70, 55, 95), (95, 78, 125), cx=r, cy=r)
                vv = S("tantrum-vylex-3", min(2 * r, 700))
                put(ins, vv, r, 2 * r + int(0.22 * r))
                m = Image.new("L", (2 * r, 2 * r), 0)
                ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
                ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m)), "L"))
                ImageDraw.Draw(fr).ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(255, 255, 255))
                fr.alpha_composite(ins, (cx - r, cy - r))
                put_text(fr, "CURSES!", cx, cy + r + 50, 70, scale=pop(t, POP + 0.3), fill=(255, 120, 220))
    if S4 + 0.1 <= t < POP:
        put_text(fr, "KIND WORDS" if t >= 9.9 else "MEAN WORDS", W / 2, 300, 110, scale=pop(t, S4 + 0.1 if t < 9.9 else 9.9),
                 fill=(255, 225, 80) if t >= 9.9 else (255, 120, 120))
        put_text(fr, "ATTACK!" if t >= 9.9 else "EVERYWHERE!", W / 2, 420, 96, scale=pop(t, S4 + 0.2 if t < 9.9 else 10.0))
    return fr

def scene5(t):
    """15.50-18.25 colour is back; heroes dance on the beat; lesson + Proverbs 16:24."""
    fr = city(0.0)
    k = int((t - S5) / B)
    bounce = 14 * abs(math.sin((t - S5) * math.pi / B))
    d = ImageDraw.Draw(fr)
    rr = random.Random(7)
    for j in range(14):
        x = rr.uniform(60, W - 60)
        y = (rr.uniform(0, H) + 160 * (t - S5)) % 1500 + 150
        d.polygon(heart_pts(x, y, rr.uniform(14, 26), rot=t + j), fill=[(255, 95, 165), (255, 220, 80)][j % 2])
    put(fr, S("dance-buster-1" if k % 2 else "dance-buster-2", HU), 200, GROUND - bounce)
    put(fr, S("base-scout-0" if k % 2 else "atk-scout-1", HS), 540, GROUND - bounce)
    put(fr, S("dance-baboom-2" if k % 2 else "dance-baboom-3", HB), 880, GROUND - bounce)
    put_text(fr, "KIND WORDS WIN!", W / 2, 320, 112, scale=pop(t, S5 + 0.05), fill=(255, 225, 80))
    card = 16.3
    if t >= card:
        op = ease_out((t - card) / 0.3)
        d2 = ImageDraw.Draw(fr, "RGBA")
        d2.rounded_rectangle([60, 790, W - 60, 1150], radius=28, fill=(18, 22, 48, int(232 * op)))
        lines = ["\u201cGracious words are like a",
                 "honeycomb, sweetness to the",
                 "soul and health to the body.\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 862 + i * 76, 64, opacity=op, sw=0, font=BG_FONT)
        put_text(fr, "PROVERBS 16:24 (ESV)", W / 2, 1100, 50, opacity=op, fill=(255, 205, 80), sw=0, font=BG_FONT)
    return fr

LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((860, int(LOGO_IM.height * 860 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")

def endcard(t):
    fr = Image.new("RGBA", (W, H))
    vylex_rays(fr, t, (20, 130, 150), (40, 170, 185), cx=540, cy=760)
    d = ImageDraw.Draw(fr)
    rr = random.Random(3)
    for j in range(16):
        x = rr.uniform(40, W - 40)
        y = (rr.uniform(0, H) + 120 * (t - S6)) % 1400 + 100
        d.polygon(heart_pts(x, y, rr.uniform(12, 22), rot=t + j), fill=[(255, 95, 165), (255, 220, 80)][j % 2])
    s = ease_out((t - S6) / 0.25)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(700 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1080, 100, scale=pop(t, S6 + 0.1), fill=(255, 225, 60))
    put_text(fr, "www.theboomsquad.com", W / 2, 1205, 64, scale=pop(t, S6 + 0.2), fill=(255, 255, 255))
    k = int((t - S6) / B)
    bounce = 12 * abs(math.sin((t - S6) * math.pi / B))
    e = ease_out((t - S6 - 0.1) / 0.3)
    yb = 1900 + 300 * (1 - e)
    put(fr, S("dance-buster-2" if k % 2 else "dance-buster-1", 360), 200, yb - bounce)
    put(fr, S("atk-scout-1" if k % 2 else "base-scout-0", 330), 540, yb - bounce)
    put(fr, S("dance-baboom-3" if k % 2 else "dance-baboom-2", 360), 880, yb - bounce)
    return fr

SCENES = [(0.0, scene1), (S2, scene2), (S3, scene3), (S4, scene4), (S5, scene5), (S6, endcard)]
WIPE = 0.24

def scene_at(t):
    for i in range(len(SCENES) - 1, -1, -1):
        if t >= SCENES[i][0]:
            return i
    return 0

BARS = 12
def raw(t):
    i = scene_at(t)
    t0, fn = SCENES[i]
    fr = fn(t)
    if i > 0 and t - t0 < WIPE:
        # equalizer-bar wipe: the new scene rises up in bouncing bars, like a sound meter
        prev = SCENES[i - 1][1](t0 - 0.001)
        p = (t - t0) / WIPE
        m = Image.new("L", (W, H), 0)
        dm = ImageDraw.Draw(m)
        bw = W / BARS
        out = prev.copy()
        caps = []
        for b in range(BARS):
            delay = ((b * 5) % BARS) / BARS * 0.45
            q = ease_out((p - delay) / 0.55)
            if q <= 0:
                continue
            top = H - H * 1.05 * q
            dm.rectangle([b * bw, top, (b + 1) * bw + 1, H], fill=255)
            caps.append((b * bw, top))
        out.paste(fr, (0, 0), m)
        dd = ImageDraw.Draw(out)
        for (x, top) in caps:
            if top > 0:
                dd.rectangle([x + 6, top - 18, x + bw - 6, top - 4], fill=(255, 225, 80))
        fr = out
    captions(fr, t)
    return fr

FLASHES = [HIT1, PUNCH, POP]
SHAKES = [(HIT1, 22), (PUNCH, 18), (POP, 30), (bt(4), 8), (bt(5.5), 8)]

FRAME0 = None
def frame(i):
    t = i / FPS
    fr = raw(t).convert("RGB")
    z = 1.0
    if HIT1 + 0.04 <= t < S2:       # punch-in right after the first hit (big change by 1.0 s)
        z = 1.0 + 0.09 * ease_out((t - HIT1 - 0.04) / 0.15)
    if POP <= t < POP + 0.6:
        z = 1.0 + 0.08 * (1 - ease_out((t - POP) / 0.6))
    if z != 1.0:
        nw, nh = int(W * z), int(H * z)
        big = fr.resize((nw, nh), Image.BILINEAR)
        ox, oy = (nw - W) // 2, int((nh - H) * 0.6)
        fr = big.crop((ox, oy, ox + W, oy + H))
    dx = dy = 0
    for (ts, amp) in SHAKES:
        if ts <= t < ts + 0.3:
            a = amp * (1 - (t - ts) / 0.3)
            dx += a * math.sin(t * 97); dy += a * math.cos(t * 71)
    if dx or dy:
        bg = Image.new("RGB", (W, H), (0, 0, 0))
        bg.paste(fr.resize((W + 60, H + 60), Image.BILINEAR), (int(-30 + dx), int(-30 + dy)))
        fr = bg
    for ts in FLASHES:
        if ts <= t < ts + 0.1:
            fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), 0.45 * (1 - (t - ts) / 0.1))
    if FRAME0 is not None and t >= DUR - 0.35:
        fr = Image.blend(fr, FRAME0, ease_in_out((t - (DUR - 0.35)) / 0.35))
    return fr

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        out = sys.argv[2]
        os.makedirs(out, exist_ok=True)
        for tt in [float(x) for x in sys.argv[3].split(",")]:
            frame(int(round(tt * FPS))).save(f"{out}/t{tt:05.2f}.png")
    elif mode == "video":
        import subprocess
        FRAME0 = frame(0)
        out = sys.argv[2]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                              "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(N):
            p.stdin.write(frame(i).tobytes())
            if i % 100 == 0:
                print("frame", i, flush=True)
        p.stdin.close(); p.wait()
