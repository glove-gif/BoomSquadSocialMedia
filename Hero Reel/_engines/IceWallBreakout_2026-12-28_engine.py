#!/usr/bin/env python3
"""Boom Squad hero reel 2026-12-28: "Ice Wall Breakout" (post Sat 2027-01-09, winter).
In-session PIL engine. Art loaded ONLY through sprite_layer (no engine strokes, no glow on sprites).
Song: Power Power Up (Power Power Up album, DistroKid, lyrics OK) from 70.087 s, ~143.5 BPM, beat 0.4194 s
(window = verse 2: "Vylex has a plan and his No-Bots too, but the Boom Squad knows just what to do. With Blast Captain
leading ... together the Boom Squad will stand up tall! Go, go, Boom Squad!").
Lesson: some things are too big to do alone; God made us better together (Ecclesiastes 4:12).
Format: tri-band split-screen "one at a time" fails, then the panels merge for one team hit; diamond iris wipes;
coral-and-ice winter sunset palette."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
B = 0.4194
ART = "/tmp/r/art/"
LG = "/tmp/r/fonts/luckiest.ttf"
BG_FONT = "/tmp/r/fonts/bangers.ttf"
LOGO = "/home/claude/boomsquadsocialmedia/bsb-comic-assets/BSB00-v2/bsbv1-logo-tbs-only.png"

# heights (bbox) by canon: Blast Captain ~1.3x kids, Baboom > Scout
HC, HB, HS = 660, 500, 460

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

def burst(frame, cx, cy, r, color=(255, 255, 255), inner=(120, 230, 255), n=14, rot=0.0):
    """Complete star burst drawn straight onto the frame (no crop box, no outline)."""
    d = ImageDraw.Draw(frame)
    for col, rr in ((inner, r), (color, r * 0.74)):
        pts = []
        for i in range(n * 2):
            a = rot + i * math.pi / n
            rad = rr if i % 2 == 0 else rr * 0.52
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        d.polygon(pts, fill=col)

def dust(frame, cx, cy, k):
    d = ImageDraw.Draw(frame, "RGBA")
    a = int(200 * (1 - k))
    for i in range(7):
        ang = math.pi + i * math.pi / 6
        r = 40 + 50 * k
        x = cx + math.cos(ang) * 200 * k
        y = cy + math.sin(ang) * 40 * k
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(255, 255, 255, a))

def speed_lines(frame, y0, y1, t, op=1.0, col=(255, 255, 255)):
    d = ImageDraw.Draw(frame, "RGBA")
    rr = random.Random(int(t * 30))
    for _ in range(9):
        y = rr.uniform(y0, y1)
        x = rr.uniform(-200, 500)
        d.rounded_rectangle([x, y, x + rr.uniform(160, 380), y + 7], radius=3, fill=col + (int(150 * op),))

# ---------------------------------------------------------------- coral winter sunset park
rng = random.Random(1228)
SNOW = [(rng.random() * W, rng.random() * H, 2 + rng.random() * 4, 30 + rng.random() * 60) for _ in range(80)]
GROUND = 1660

def grad(a, top, bot, stop=0.62):
    yy = np.linspace(0, 1, H)[:, None]
    top, bot = np.array(top), np.array(bot)
    a[..., :3] = np.clip(top + (bot - top) * np.clip(yy[..., None] / stop, 0, 1) ** 1.2, 0, 255).astype(np.uint8)
    a[..., 3] = 255

def draw_playground(d, ox=0):
    # climbing dome (orange) left-centre, slide (red) and swing set inside the wall area on the right
    d.chord([ox + 560, 1320, ox + 820, 1580 + 140], 180, 360, fill=(255, 150, 60))
    for k in range(1, 4):
        d.arc([ox + 560 + k * 30, 1320 + k * 30, ox + 820 - k * 30, 1720 - k * 30], 180, 360, fill=(200, 90, 30), width=8)
    d.line([(ox + 690, 1320), (ox + 690, 1650)], fill=(200, 90, 30), width=8)
    # slide
    d.rectangle([ox + 860, 1180, ox + 884, GROUND], fill=(70, 80, 120))
    d.rectangle([ox + 940, 1180, ox + 964, GROUND], fill=(70, 80, 120))
    d.rectangle([ox + 850, 1170, ox + 974, 1200], fill=(240, 70, 80))
    d.polygon([(ox + 970, 1180), (ox + 1010, 1180), (ox + 1150, GROUND - 10), (ox + 1100, GROUND - 10)], fill=(240, 70, 80))
    # swing set
    d.line([(ox + 500, 1120), (ox + 470, GROUND)], fill=(60, 110, 200), width=14)
    d.line([(ox + 500, 1120), (ox + 530, GROUND)], fill=(60, 110, 200), width=14)
    d.line([(ox + 500, 1120), (ox + 820, 1120)], fill=(60, 110, 200), width=14)
    for sx in (580, 720):
        d.line([(ox + sx, 1120), (ox + sx, 1400)], fill=(90, 90, 110), width=5)
        d.line([(ox + sx + 60, 1120), (ox + sx + 60, 1400)], fill=(90, 90, 110), width=5)
        d.rectangle([ox + sx - 8, 1400, ox + sx + 68, 1414], fill=(255, 210, 70))
    d.line([(ox + 820, 1120), (ox + 790, GROUND)], fill=(60, 110, 200), width=14)

def park_bg(frozen=True):
    a = np.zeros((H, W, 4), np.uint8)
    grad(a, (255, 128, 120), (255, 214, 160))
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    d.ellipse([140, 780, 380, 1020], fill=(255, 238, 190))     # low winter sun
    # far snowy pines in soft violet
    rr = random.Random(3)
    x = -40
    while x < W + 60:
        h = rr.randint(160, 300)
        d.polygon([(x, 1300), (x + 70, 1300 - h), (x + 140, 1300)], fill=(150, 110, 170))
        d.polygon([(x + 40, 1300 - h * 0.55), (x + 70, 1300 - h), (x + 100, 1300 - h * 0.55)], fill=(250, 245, 255))
        x += rr.randint(70, 120)
    d.rectangle([0, 1290, W, H], fill=(236, 242, 255))
    d.ellipse([-200, 1250, 700, 1380], fill=(236, 242, 255))
    draw_playground(d)
    # footpath
    d.polygon([(0, 1780), (W, 1720), (W, 1800), (0, 1860)], fill=(214, 222, 245))
    return im

PARK = park_bg()

# ---------------------------------------------------------------- the ice wall (prop, drawn here: no outline pass)
WX0, WX1, WTOP, WBOT = 430, 1160, 900, 1700
_wr = random.Random(77)
FACETS = []      # list of (poly, colour)
TOP = [(WX0, 1060)]
x = WX0
while x < WX1:
    x += _wr.randint(70, 130)
    TOP.append((min(x, WX1), _wr.randint(WTOP, WTOP + 170)))
cols = [(150, 225, 255), (120, 205, 250), (175, 235, 255), (135, 190, 245), (190, 215, 255)]
for i in range(len(TOP) - 1):
    (x0, y0), (x1, y1) = TOP[i], TOP[i + 1]
    mx, my = (x0 + x1) / 2 + _wr.randint(-30, 30), _wr.randint(1180, 1450)
    FACETS.append(([(x0, y0), (x1, y1), (mx, my)], cols[i % 5]))
    FACETS.append(([(x0, y0), (mx, my), (x0 + _wr.randint(-20, 20), WBOT)], cols[(i + 2) % 5]))
    FACETS.append(([(x1, y1), (mx, my), (x1 + _wr.randint(-20, 20), WBOT)], cols[(i + 3) % 5]))
    FACETS.append(([(mx, my), (x0, WBOT), (x1, WBOT)], cols[(i + 1) % 5]))

def wall_layer(alpha=175):
    lay = Image.new("RGBA", (W + 200, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")
    for poly, c in FACETS:
        d.polygon(poly, fill=c + (alpha,))
    # purple Vylex tint along the base + crisp highlights
    for poly, c in FACETS[::5]:
        d.line([poly[0], poly[1]], fill=(255, 255, 255, 200), width=5)
    d.rectangle([WX0 - 20, WBOT - 70, WX1 + 40, WBOT + 10], fill=(150, 90, 220, 90))
    return lay

WALL = wall_layer()

# cracks radiating from the main impact point
IMPACT = (520, 1260)
_cr = random.Random(9)
CRACKS = []
for i in range(9):
    a = -math.pi * 0.55 + i * math.pi * 1.1 / 8
    pts = [IMPACT]
    px, py = IMPACT
    for j in range(5):
        L = _cr.randint(50, 95)
        a2 = a + _cr.uniform(-0.35, 0.35)
        px += L * math.cos(a2); py += L * math.sin(a2)
        pts.append((px, py))
    CRACKS.append(pts)

def draw_cracks(fr, level, off=(0, 0)):
    if level <= 0:
        return
    d = ImageDraw.Draw(fr, "RGBA")
    for pts in CRACKS:
        n = max(2, int(1 + level * (len(pts) - 1)))
        p = [(x + off[0], y + off[1]) for x, y in pts[:n]]
        d.line(p, fill=(255, 255, 255, 235), width=7, joint="curve")

# shards for the shatter
SHARDS = []
_sr = random.Random(21)
for poly, c in FACETS:
    cx = sum(p[0] for p in poly) / 3
    cy = sum(p[1] for p in poly) / 3
    ang = math.atan2(cy - IMPACT[1], cx - IMPACT[0]) + _sr.uniform(-0.4, 0.4)
    sp = _sr.uniform(900, 1700)
    SHARDS.append((poly, c, cx, cy, sp * math.cos(ang), sp * math.sin(ang) - 600, _sr.uniform(-6, 6)))

def draw_wall(fr, crack=0.0, shatter=-1.0, shake=0.0):
    if shatter < 0:
        fr.alpha_composite(WALL.crop((0, 0, W, H)), (int(shake), 0))
        draw_cracks(fr, crack, (shake, 0))
        return
    k = shatter
    if k > 1.1:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")
    a = int(200 * max(0, 1 - k / 1.1))
    for poly, c, cx, cy, vx, vy, w in SHARDS:
        s = max(0.25, 1 - 0.5 * k)
        ox, oy = cx + vx * k, cy + vy * k + 1400 * k * k
        ca, sa = math.cos(w * k), math.sin(w * k)
        pts = [(ox + ((px - cx) * ca - (py - cy) * sa) * s, oy + ((px - cx) * sa + (py - cy) * ca) * s) for px, py in poly]
        d.polygon(pts, fill=c + (a,))
    fr.alpha_composite(lay)

def snowfall(frame, t, op=1.0):
    d = ImageDraw.Draw(frame, "RGBA")
    for (x, y, r, sp) in SNOW:
        yy = (y + sp * t * 3) % H
        xx = (x + 30 * math.sin(t * 1.3 + y)) % W
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, int(190 * op)))

def crystal_rays(fr, t, c1, c2, cx=540, cy=1000):
    d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, W, H], fill=c1)
    n = 12
    for i in range(n):
        a = t * 0.45 + i * 2 * math.pi / n
        a1 = a + math.pi / n * 0.6
        am = (a + a1) / 2
        d.polygon([(cx, cy), (cx + 2600 * math.cos(a), cy + 2600 * math.sin(a)),
                   (cx + 2900 * math.cos(am), cy + 2900 * math.sin(am)),
                   (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=c2)

_flakes = None
def flake_pattern(fr):
    global _flakes
    if _flakes is None:
        _flakes = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(_flakes, "RGBA")
        for y in range(40, H, 120):
            for x in range((y // 120) % 2 * 60 + 30, W, 120):
                r = 10 + 10 * (y / H)
                for k in range(3):
                    a = k * math.pi / 3
                    d.line([(x - r * math.cos(a), y - r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a))],
                           fill=(255, 255, 255, 38), width=3)
    fr.alpha_composite(_flakes)

# ---------------------------------------------------------------- hook banner
def hook_banner(frame, t):
    if t > 2.3:
        return
    op = 1.0 if t < 2.05 else max(0, 1 - (t - 2.05) / 0.25)
    d = ImageDraw.Draw(frame, "RGBA")
    y0, y1 = 200, 500
    d.rounded_rectangle([60, y0, W - 60, y1], radius=36, fill=(30, 20, 90, int(235 * op)))
    d.rounded_rectangle([60, y0, W - 60, y1], radius=36, outline=(120, 230, 255, int(255 * op)), width=8)
    put_text(frame, "VYLEX'S ICE WALL", W / 2, y0 + 88, 96, opacity=op)
    put_text(frame, "IS UNBREAKABLE?!", W / 2, y0 + 208, 104, fill=(130, 235, 255), opacity=op)

# ---------------------------------------------------------------- timeline
HIT1 = bt(2)                        # 0.84 Blast Captain's flying punch: CLANG
S2, S3, S4, S5, S6 = bt(5), bt(12), bt(22), bt(32), 18.0
BAND_HITS = [bt(13.5), bt(15.5), bt(17.5)]
STAMP = bt(18.5)
TEAM_HIT = bt(27)                   # "together" in the lyric

def scene1(t):
    """0-2.10 cold open: Blast Captain already in flight, punches the ice wall at 0.84 s: CLANG, it holds."""
    fr = PARK.copy()
    shake = 0
    if t >= HIT1:
        u = t - HIT1
        shake = 14 * math.exp(-u * 8) * math.sin(u * 60)
    draw_wall(fr, crack=0 if t < HIT1 else min(0.45, (t - HIT1) * 3), shake=shake)
    if t < HIT1:
        f = t / HIT1
        x = 110 + (200 - 110) * ease_in_out(f * 0.6 + 0.4 * f * f)
        speed_lines(fr, 1050, 1450, t)
        put(fr, S("air-captain-1", 460), x, 1470 - 60 * f)
    else:
        u = t - HIT1
        if u < bt(1.5):
            put(fr, S("air-captain-1", 460), 200 - 60 * u, 1410)
        else:
            v = u - bt(1.5)
            k = ease_out(v / 0.35)
            if v < 0.35:
                put(fr, S("run-captain-1", 520), 200 + 40 * k, 1460 + 200 * k, angle=20 * (1 - k))
            else:
                put(fr, S("base-captain-0", HC), 260, 1880 - 10 * abs(math.sin(v * 8)) * math.exp(-v * 3))
                if v < 0.85:
                    dust(fr, 260, 1870, (v - 0.35) / 0.5)
    if HIT1 <= t < HIT1 + 0.6:
        k = ease_out((t - HIT1) / 0.16)
        burst(fr, IMPACT[0] + 90, IMPACT[1], 190 * k, rot=t * 3)
        put_text(fr, "CLANG!", IMPACT[0] + 110, IMPACT[1], 120, scale=k)
    snowfall(fr, t, 0.8)
    hook_banner(fr, t)
    return fr

def scene2(t):
    """2.10-5.03 Vylex on ice-crystal rays with his Flying No-Bots and the Brute: nobody can break it."""
    fr = Image.new("RGBA", (W, H))
    crystal_rays(fr, t, (40, 20, 90), (60, 60, 150), cy=1150)
    flake_pattern(fr)
    u = t - S2
    swap = bt(8.5)
    put(fr, S("base-brute-0", 520), 230, 1900)
    vy = 1890 + 60 * (1 - ease_out(u / 0.3))
    put(fr, S("taunt-vylex-1" if t < swap else "taunt-vylex-2", 760), 640, vy)
    for i, (bx, by, ph) in enumerate(((180, 1100, 0.0), (900, 980, 1.7))):
        e = ease_out((u - 0.1 - 0.15 * i) / 0.4)
        put(fr, S("base-drone-0", 250) if i == 0 else flipS("base-drone-0", 250),
            bx + (1 - e) * (-500 if i == 0 else 500), by + 26 * math.sin(t * 5 + ph))
    if t >= S2 + 0.12:
        put_text(fr, "NO ONE CAN BREAK", W / 2, 300, 100, scale=pop(t, S2 + 0.12))
        put_text(fr, "MY ICE WALL!", W / 2, 420, 110, scale=pop(t, S2 + 0.2), fill=(130, 235, 255))
    if t >= swap + 0.05:
        put_text(fr, "THE PLAYGROUND IS MINE!", W / 2, 570, 70, scale=pop(t, swap + 0.05), fill=(255, 150, 230))
    return fr

# --- three bands: one hero at a time
BAND_H = 620
BANDS_Y = [20, 650, 1280]

def band_scene(i, t):
    """Full-frame mini scene for band i; the band crops y in [1060, 1680]."""
    fr = PARK.copy()
    hit = BAND_HITS[i]
    shake = 0
    if t >= hit:
        u = t - hit
        shake = 10 * math.exp(-u * 8) * math.sin(u * 60)
    draw_wall(fr, crack=(0.2 if t < hit else 0.45) if i else (0.45 if t < hit else 0.55), shake=shake)
    u = t - (hit - bt(1.5))
    if i == 0:      # Scout shield bash
        if t < hit:
            f = ease_in_out(max(0, u) / bt(1.5))
            put(fr, S("run-scout-1", 400), 80 + 280 * f, 1650)
        elif t < hit + 0.35:
            put(fr, S("sp-scout-1", 420), 330, 1650)
        else:
            put(fr, S("base-scout-0", 400), 220, 1650)
        word = "TINK!"
    elif i == 1:    # Baboom boomerang
        put(fr, S("sp-baboom-1", 440), 190, 1650)
        if t >= hit - bt(1.2):
            g = (t - (hit - bt(1.2))) / bt(1.2)
            if g <= 1:
                bx = 260 + (IMPACT[0] - 30 - 260) * g
                by = 1260 - 80 * math.sin(g * math.pi)
            else:
                v = min(1.0, (t - hit) / 0.6)
                bx = IMPACT[0] - 30 - 300 * v
                by = 1260 - 200 * math.sin(v * math.pi) + 260 * v
            draw_boomerang(fr, bx, by, t * 18)
        word = "BOING!"
    else:           # Blast Captain punch
        if t < hit:
            f = ease_in_out(max(0, u) / bt(1.5))
            put(fr, S("run-captain-1", 500), 60 + 200 * f, 1650)
        elif t < hit + 0.35:
            put(fr, S("air-captain-1", 400), 230, 1500)
        else:
            put(fr, S("base-captain-0", 540), 200, 1660)
        word = "CLANG!"
    return fr, word

def draw_boomerang(fr, x, y, rot):
    im = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(90, 30), (160, 120), (130, 140), (90, 80), (50, 140), (20, 120)], fill=(20, 20, 20))
    d.polygon([(90, 44), (148, 118), (130, 128), (90, 68), (50, 128), (32, 118)], fill=(120, 230, 60))
    im = im.rotate(math.degrees(rot), resample=Image.BICUBIC)
    fr.alpha_composite(im, (int(x - 90), int(y - 90)))

def scene3(t):
    """5.03-9.23 three stacked bands: Scout, Baboom, Blast Captain each try alone; the wall holds."""
    fr = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    for i in range(3):
        t_in = S3 + bt(i * 1.0)
        e = ease_out((t - t_in) / 0.3)
        if e <= 0:
            continue
        sc, word = band_scene(i, t)
        crop = sc.crop((0, 1060, W, 1060 + BAND_H))
        dx = int((1 - e) * (W if i % 2 == 0 else -W))
        fr.alpha_composite(crop, (dx, BANDS_Y[i]))
        hit = BAND_HITS[i]
        if hit <= t:
            k = ease_out((t - hit) / 0.15)
            cy = BANDS_Y[i] + (IMPACT[1] - 1060)
            if t < hit + 0.5:
                burst(fr, IMPACT[0] + dx, cy, 140 * k, rot=t * 2, n=12)
            put_text(fr, word, IMPACT[0] + 140 + dx, BANDS_Y[i] + 110, 96, scale=k,
                     fill=(130, 235, 255) if i != 1 else (170, 255, 110))
    if t >= STAMP:
        d = ImageDraw.Draw(fr, "RGBA")
        k = pop(t, STAMP)
        d.rounded_rectangle([90, 860, W - 90, 1080], radius=30, fill=(30, 20, 90, int(235 * min(1, k))))
        put_text(fr, "ONE AT A TIME?", W / 2, 920, 84, scale=k)
        put_text(fr, "IT WON'T BREAK!", W / 2, 1020, 84, scale=k, fill=(255, 150, 230))
    return fr

def scene4(t):
    """9.23-13.42 Blast Captain calls the team; all three hit together on "together": KA-BOOM, the wall shatters."""
    fr = PARK.copy()
    u = t - S4
    charge = bt(25)
    if t < TEAM_HIT:
        draw_wall(fr, crack=0.6)
    else:
        draw_wall(fr, shatter=(t - TEAM_HIT) * 1.3)
    # the Brute guards the wall until the hit
    if t < TEAM_HIT:
        put(fr, flipS("base-brute-0", 470), 900, 1760)
    else:
        v = t - TEAM_HIT
        bx, by = 900 + 900 * v, 1760 - 1500 * v + 1300 * v * v
        if bx < W + 400:
            put(fr, flipS("hit-brute-2", 440), bx, by, angle=-v * 480)
    if t < charge:
        k = int(u / B)
        e1 = ease_out((u - 0.05) / 0.35)
        put(fr, S("dance-captain-1", HC), 330, 1880 - 8 * abs(math.sin(u * math.pi / B)))
        put(fr, S("run-scout-1", HS) if e1 < 1 else S("base-scout-0", HS), -300 + 400 * e1, 1890)
        put(fr, S("run-baboom-1", HB) if e1 < 1 else S("base-baboom-0", HB), 1300 - (1300 - 590) * e1, 1890)
    elif t < TEAM_HIT + 0.45:
        f = ease_in_out((t - charge) / (TEAM_HIT - charge))
        speed_lines(fr, 1000, 1700, t, 0.8)
        put(fr, S("atk-scout-1", 440), 60 + 300 * f, 1820)
        put(fr, S("air-captain-1", 440), 40 + 300 * f, 1440)
        put(fr, S("air-baboom-1", 420), 120 + 300 * f, 1000)
    else:
        v = t - TEAM_HIT - 0.45
        e = ease_out(v / 0.4)
        put(fr, S("atk-scout-2", HS), 250 + 30 * e, 1890)
        put(fr, S("dance-captain-2", HC), 560, 1890)
        put(fr, S("dance-baboom-3", HB), 860 - 40 * e, 1890)
    if S4 + 0.1 <= t < charge:
        put_text(fr, "SQUAD, TOGETHER!", W / 2, 360, 100, scale=pop(t, S4 + 0.1), fill=(255, 225, 60))
    if charge <= t < TEAM_HIT:
        put_text(fr, "ALL AT ONCE!", W / 2, 360, 104, scale=pop(t, charge), fill=(255, 255, 255))
    if TEAM_HIT <= t < TEAM_HIT + 0.7:
        k = ease_out((t - TEAM_HIT) / 0.16)
        burst(fr, IMPACT[0] + 300, IMPACT[1] - 20, 260 * k, rot=t * 2, n=16, inner=(255, 200, 60), color=(255, 255, 255))
        put_text(fr, "KA-BOOM!", IMPACT[0] + 270, IMPACT[1] - 20, 130, scale=k, fill=(255, 225, 60))
    if t >= TEAM_HIT:
        put_text(fr, "TOGETHER!", W / 2, 360, 124, scale=pop(t, TEAM_HIT + 0.05), fill=(130, 235, 255))
    if t >= 12.15:
        f2 = ease_out((t - 12.15) / 0.2)
        cx, cy, r = 800, 690, int(190 * f2)
        if r > 10:
            ins = Image.new("RGBA", (2 * r, 2 * r))
            crystal_rays(ins, t, (40, 20, 90), (60, 60, 150), cx=r, cy=r)
            vv = S("tantrum-vylex-3", min(2 * r, 700))
            put(ins, vv, r, 2 * r + int(0.25 * r))
            m = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
            ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m)), "L"))
            ImageDraw.Draw(fr).ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(255, 255, 255))
            fr.alpha_composite(ins, (cx - r, cy - r))
            put_text(fr, "CURSES!", cx, cy + r + 56, 76, scale=pop(t, 12.25), fill=(255, 120, 220))
    snowfall(fr, t, 0.6)
    return fr

def scene5(t):
    """13.42-18.0 the playground is free; heroes dance on the beat; lesson + Ecclesiastes 4:12."""
    fr = PARK.copy()
    k = int((t - S5) / B)
    bounce = 14 * abs(math.sin((t - S5) * math.pi / B))
    put(fr, S("base-scout-0" if k % 2 else "atk-scout-2", HS), 190, 1890 - bounce)
    put(fr, S("dance-captain-2" if k % 2 else "dance-captain-1", HC), 540, 1890 - bounce)
    put(fr, S("dance-baboom-2" if k % 2 else "dance-baboom-3", HB), 890, 1890 - bounce)
    l1, l2, card = S5 + 0.1, 14.75, 15.9
    if l1 <= t < l2:
        put_text(fr, "THE WALL IS DOWN!", W / 2, 300, 100, scale=pop(t, l1), fill=(255, 225, 60))
    if t >= l2:
        put_text(fr, "BETTER TOGETHER!", W / 2, 290, 104, scale=pop(t, l2), fill=(255, 255, 255))
    if t >= card:
        op = ease_out((t - card) / 0.3)
        d = ImageDraw.Draw(fr, "RGBA")
        d.rounded_rectangle([60, 400, W - 60, 790], radius=28, fill=(30, 20, 90, int(232 * op)))
        lines = ["\u201c...two will withstand him\u2014",
                 "a threefold cord is",
                 "not quickly broken.\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 470 + i * 78, 64, opacity=op, sw=0, font=BG_FONT)
        put_text(fr, "ECCLESIASTES 4:12 (ESV)", W / 2, 735, 50, opacity=op, fill=(130, 235, 255), sw=0, font=BG_FONT)
    snowfall(fr, t, 0.4)
    return fr

LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((860, int(LOGO_IM.height * 860 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")

def endcard(t):
    fr = Image.new("RGBA", (W, H))
    crystal_rays(fr, t, (20, 60, 140), (40, 110, 190), cy=800)
    flake_pattern(fr)
    s = ease_out((t - S6) / 0.25)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(720 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1080, 100, scale=pop(t, S6 + 0.12), fill=(255, 225, 60))
    put_text(fr, "www.theboomsquad.com", W / 2, 1210, 64, scale=pop(t, S6 + 0.25), fill=(255, 255, 255))
    k = int((t - S6) / B)
    bounce = 12 * abs(math.sin((t - S6) * math.pi / B))
    e = ease_out((t - S6 - 0.15) / 0.3)
    yb = 1900 + 300 * (1 - e)
    put(fr, S("base-scout-0" if k % 2 else "atk-scout-2", 330), 210, yb - bounce)
    put(fr, S("dance-captain-1" if k % 2 else "dance-captain-2", 480), 540, yb - bounce)
    put(fr, S("dance-baboom-3" if k % 2 else "dance-baboom-2", 360), 870, yb - bounce)
    snowfall(fr, t, 0.5)
    return fr

SCENES = [(0.0, scene1), (S2, scene2), (S3, scene3), (S4, scene4), (S5, scene5), (S6, endcard)]
WIPE = 0.2

def scene_at(t):
    for i in range(len(SCENES) - 1, -1, -1):
        if t >= SCENES[i][0]:
            return i
    return 0

def raw(t):
    i = scene_at(t)
    t0, fn = SCENES[i]
    fr = fn(t)
    if i > 0 and t - t0 < WIPE:
        # diamond iris wipe: the new scene opens inside a growing diamond with a white rim
        prev = SCENES[i - 1][1](t0 - 0.001)
        p = ease_out((t - t0) / WIPE)
        r = 40 + 1600 * p
        cx, cy = W / 2, H / 2
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=255)
        out = prev.copy()
        out.paste(fr, (0, 0), m)
        ImageDraw.Draw(out).line([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy), (cx, cy - r)],
                                 fill=(255, 255, 255), width=20)
        fr = out
    return fr

FLASHES = [HIT1, TEAM_HIT] + BAND_HITS
SHAKES = [(HIT1, 22), (TEAM_HIT, 30), (BAND_HITS[0], 8), (BAND_HITS[1], 8), (BAND_HITS[2], 10)]

FRAME0 = None
def frame(i):
    t = i / FPS
    fr = raw(t).convert("RGB")
    z = 1.0
    if HIT1 + 0.04 <= t < S2:       # punch-in right after the CLANG (big change by 1.0 s)
        z = 1.0 + 0.10 * ease_out((t - HIT1 - 0.04) / 0.15)
    if TEAM_HIT <= t < TEAM_HIT + 0.6:
        z = 1.0 + 0.08 * (1 - ease_out((t - TEAM_HIT) / 0.6))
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
        bg = Image.new("RGB", (W, H), (0, 0, 0))
        bg.paste(fr.resize((W + 60, H + 60), Image.BILINEAR), (int(-30 + dx), int(-30 + dy)))
        fr = bg
    for ts in FLASHES:
        if ts <= t < ts + 0.1:
            fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), 0.5 * (1 - (t - ts) / 0.1))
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
