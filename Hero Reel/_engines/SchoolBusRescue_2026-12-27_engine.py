#!/usr/bin/env python3
"""Boom Squad hero reel 2026-12-27: "School Bus Rescue" (post Fri 2027-01-08, back-to-school week after Christmas break).
In-session PIL engine. Art loaded ONLY through sprite_layer (no engine strokes, no glow on sprites).
Song: Hero Bounce (Power Power Up, DistroKid album, lyrics OK) from 51.223 s, ~112.4 BPM, beat 0.534 s
(window "Gavel's got a hammer, Ratchet's got a board, Blast Captain leads us, we follow the Lord! ... Clap your hands!
Stomp your feet! Every hero needs a beat!"). Lesson: a new start can feel scary; be brave, God is with you (Joshua 1:9).
Format: comic-panel action story with diagonal slash wipes, bright winter-morning palette."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
B = 0.534
ART = "/tmp/r/art/"
LG = "/tmp/r/fonts/luckiest.ttf"
BG_FONT = "/tmp/r/fonts/bangers.ttf"
LOGO = "/home/claude/boomsquadsocialmedia/bsb-comic-assets/BSB00-v2/bsbv1-logo-tbs-only.png"

# heights (bbox) by canon: Captain ~1.3x kids, Gavel a bit taller, Ratchet shortest
HG, HR, HC = 520, 440, 680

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

def put_text(frame, s, cx, cy, size, scale=1.0, opacity=1.0, maxw=W - 120, **kw):
    if scale <= 0.01 or opacity <= 0:
        return
    im = text_img(s, size, **kw)
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if im.width > maxw:
        r = maxw / im.width
        im = im.resize((int(im.width * r), int(im.height * r)), Image.BICUBIC)
    place(frame, im, (cx - im.width / 2, cy - im.height / 2), opacity)

def burst(frame, cx, cy, r, color=(255, 214, 40), inner=(255, 120, 20), n=14, rot=0.0):
    """Complete star burst drawn straight onto the frame (no crop box, no outline)."""
    d = ImageDraw.Draw(frame)
    for col, rr in ((inner, r), (color, r * 0.78)):
        pts = []
        for i in range(n * 2):
            a = rot + i * math.pi / n
            rad = rr if i % 2 == 0 else rr * 0.55
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        d.polygon(pts, fill=col)

def dust(frame, cx, cy, k):
    """Soft landing puffs, plain shapes, fade out fully."""
    d = ImageDraw.Draw(frame, "RGBA")
    a = int(200 * (1 - k))
    for i in range(7):
        ang = math.pi + i * math.pi / 6
        r = 40 + 50 * k
        x = cx + math.cos(ang) * 200 * k
        y = cy + math.sin(ang) * 40 * k
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(255, 255, 255, a))

# ---------------------------------------------------------------- bright winter morning
rng = random.Random(127)
SNOW = [(rng.random() * W, rng.random() * H, 2 + rng.random() * 4, 30 + rng.random() * 60) for _ in range(90)]
HOR = 1180

def sky(a, top=(120, 190, 255), bot=(255, 214, 170)):
    yy = np.linspace(0, 1, H)[:, None]
    top, bot = np.array(top), np.array(bot)
    a[..., :3] = np.clip(top + (bot - top) * np.clip(yy[..., None] / 0.62, 0, 1) ** 1.3, 0, 255).astype(np.uint8)
    a[..., 3] = 255

def street_bg():
    a = np.zeros((H, W, 4), np.uint8)
    sky(a)
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    # morning sun
    d.ellipse([760, 520, 980, 740], fill=(255, 236, 170))
    d.ellipse([790, 550, 950, 710], fill=(255, 248, 215))
    # far houses with snowy roofs
    rr = random.Random(11)
    xs = -20
    cols = [(232, 120, 96), (110, 170, 220), (250, 200, 90), (150, 200, 140), (210, 150, 200)]
    while xs < W:
        w = rr.randint(130, 200); h = rr.randint(150, 240)
        c = cols[rr.randint(0, len(cols) - 1)]
        d.rectangle([xs, HOR - h, xs + w, HOR + 4], fill=c)
        d.polygon([(xs - 14, HOR - h), (xs + w / 2, HOR - h - 80), (xs + w + 14, HOR - h)], fill=(246, 249, 255))
        for wx in (xs + w * 0.22, xs + w * 0.6):
            d.rectangle([wx, HOR - h + 50, wx + 36, HOR - h + 92], fill=(255, 240, 200))
        xs += w + rr.randint(16, 50)
    # snowy sidewalk + road
    d.rectangle([0, HOR, W, H], fill=(232, 238, 252))
    d.rectangle([0, 1380, W, 1760], fill=(120, 130, 156))
    for x in range(-40, W, 200):
        d.rectangle([x, 1560, x + 110, 1580], fill=(255, 230, 110))
    d.rectangle([0, 1760, W, H], fill=(240, 244, 255))
    return im

def sky_bg():
    a = np.zeros((H, W, 4), np.uint8)
    sky(a, top=(90, 170, 250), bot=(200, 230, 255))
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    for (cx, cy, s) in ((200, 420, 1.0), (820, 300, 0.8), (600, 760, 1.2)):
        for dx, dy, r in ((-90, 10, 70), (0, -20, 95), (90, 10, 70), (0, 30, 80)):
            d.ellipse([cx + (dx - r) * s, cy + (dy - r * 0.7) * s, cx + (dx + r) * s, cy + (dy + r * 0.7) * s], fill=(255, 255, 255))
    # town far below
    rr = random.Random(5)
    xs = -20
    while xs < W:
        w = rr.randint(60, 110); h = rr.randint(60, 140)
        d.rectangle([xs, 1720 - h, xs + w, 1930], fill=(150, 160, 205))
        d.polygon([(xs - 6, 1720 - h), (xs + w / 2, 1720 - h - 40), (xs + w + 6, 1720 - h)], fill=(246, 249, 255))
        xs += w + rr.randint(6, 30)
    return im

def school_bg():
    a = np.zeros((H, W, 4), np.uint8)
    sky(a, top=(110, 196, 255), bot=(255, 226, 160))
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    # brick school
    d.rectangle([90, 760, 990, HOR + 10], fill=(196, 74, 58))
    for y in range(780, HOR, 34):
        off = 0 if (y // 34) % 2 else 40
        for x in range(90 + off, 990, 80):
            d.line([(x, y), (x, y + 30)], fill=(170, 60, 48), width=3)
        d.line([(90, y), (990, y)], fill=(170, 60, 48), width=3)
    d.polygon([(60, 770), (540, 600), (1020, 770)], fill=(246, 249, 255))
    d.rectangle([470, 470, 610, 640], fill=(196, 74, 58))
    d.polygon([(450, 480), (540, 380), (630, 480)], fill=(246, 249, 255))
    d.ellipse([505, 520, 575, 590], fill=(255, 214, 60))   # bell
    for x in (150, 300, 690, 840):
        for y in (840, 1000):
            d.rectangle([x, y, x + 100, y + 100], fill=(255, 240, 200))
            d.line([(x + 50, y), (x + 50, y + 100)], fill=(170, 60, 48), width=6)
    d.rectangle([470, 1000, 610, HOR + 10], fill=(110, 70, 40))
    d.rounded_rectangle([330, 660 + 140, 750, 660 + 140], radius=10, fill=(30, 40, 90))
    sign = text_img("SCHOOL", 70, fill=(255, 255, 255), sw=6)
    d.rounded_rectangle([340, 770 - 100 + 120, 740, 770 - 100 + 200], radius=14, fill=(30, 50, 110))
    im.alpha_composite(sign, (int(540 - sign.width / 2), int(830 - sign.height / 2)))
    d.rectangle([0, HOR, W, H], fill=(232, 238, 252))
    d.rectangle([0, 1420, W, 1720], fill=(120, 130, 156))
    d.rectangle([0, 1720, W, H], fill=(240, 244, 255))
    return im

STREET = street_bg()
SKY = sky_bg()
SCHOOL = school_bg()

def snowfall(frame, t, op=1.0):
    d = ImageDraw.Draw(frame, "RGBA")
    for (x, y, r, sp) in SNOW:
        yy = (y + sp * t * 3) % H
        xx = (x + 30 * math.sin(t * 1.3 + y)) % W
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, int(190 * op)))

# ---------------------------------------------------------------- school bus prop (drawn here, not a sprite)
_bus = {}
def bus_img(w=760):
    if w not in _bus:
        s = w / 760.0
        im = Image.new("RGBA", (int(800 * s), int(400 * s)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        def R(x0, y0, x1, y1, r, c):
            d.rounded_rectangle([x0 * s, y0 * s, x1 * s, y1 * s], radius=r * s, fill=c)
        R(14, 24, 786, 330, 40, (25, 20, 15))          # dark rim
        R(22, 32, 778, 322, 34, (255, 196, 0))          # yellow body
        R(640, 120, 786, 330, 26, (25, 20, 15))         # hood rim
        R(648, 128, 778, 322, 22, (255, 196, 0))
        d.rectangle([22 * s, 220 * s, 778 * s, 244 * s], fill=(25, 20, 15))   # stripe
        for i in range(5):
            x = 60 + i * 112
            R(x, 64, x + 92, 150, 12, (25, 20, 15))
            R(x + 6, 70, x + 86, 144, 9, (170, 225, 255))
        R(660, 64, 740, 150, 12, (25, 20, 15))
        R(666, 70, 734, 144, 9, (170, 225, 255))
        d.rectangle([764 * s, 250 * s, 786 * s, 282 * s], fill=(255, 245, 200))
        ti = text_img("SCHOOL BUS", int(46 * s), fill=(25, 20, 15), stroke=(255, 196, 0), sw=1)
        im.alpha_composite(ti, (int(330 * s - ti.width / 2), int(185 * s - ti.height / 2)))
        for wx in (170, 610):
            d.ellipse([(wx - 62) * s, 268 * s, (wx + 62) * s, 392 * s], fill=(25, 20, 15))
            d.ellipse([(wx - 30) * s, 300 * s, (wx + 30) * s, 360 * s], fill=(190, 190, 200))
        _bus[w] = im
    return _bus[w]

def put_bus(frame, cx, bottom, w=760, angle=0.0, flip=False):
    im = bus_img(w)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    frame.alpha_composite(im, (int(cx - im.width / 2), int(bottom - im.height)))

# ---------------------------------------------------------------- hook banner
def hook_banner(frame, t):
    if t > 2.5:
        return
    op = 1.0 if t < 2.25 else max(0, 1 - (t - 2.25) / 0.25)
    d = ImageDraw.Draw(frame, "RGBA")
    y0, y1 = 210, 500
    d.rounded_rectangle([60, y0, W - 60, y1], radius=36, fill=(20, 40, 120, int(235 * op)))
    d.rounded_rectangle([60, y0, W - 60, y1], radius=36, outline=(255, 196, 0, int(255 * op)), width=8)
    put_text(frame, "NO-BOTS HIJACKED", W / 2, y0 + 86, 92, opacity=op)
    put_text(frame, "THE SCHOOL BUS!", W / 2, y0 + 206, 108, fill=(255, 205, 30), opacity=op)

def rays(fr, t, c1, c2, cx=540, cy=900):
    d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, W, H], fill=c1)
    n = 18
    for i in range(n):
        a0 = t * 0.6 + i * 2 * math.pi / n
        a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0)),
                   (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=c2)

_dots = None
def halftone(fr, color=(255, 255, 255, 40)):
    global _dots
    if _dots is None:
        _dots = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(_dots)
        for y in range(0, H, 36):
            for x in range((y // 36) % 2 * 18, W, 36):
                r = 3 + 6 * (y / H)
                d.ellipse([x - r, y - r, x + r, y + r], fill=color)
    fr.alpha_composite(_dots)

# ---------------------------------------------------------------- scenes
HIT1 = bt(1.75)          # 0.935 Gavel's flying punch
S2, S3, S4, S5, S6, S7 = bt(4), bt(9), bt(14), bt(20), bt(24), 18.0

def scene1(t):
    """0-2.14 cold open: a No-Bot Brute is shoving the school bus off the road; Gavel's flying punch POW at 0.93 s."""
    fr = STREET.copy()
    if t < HIT1:
        tilt = 6 + 4 * math.sin(t * 18)
        put_bus(fr, 470 + 30 * t, 1640, angle=tilt)
        put(fr, flipS("run-brute-1", 600), 900 - 20 * t, 1730 - 14 * abs(math.sin(t * 14)))
    else:
        u = t - HIT1
        tilt = 6 * math.exp(-u * 6) * math.cos(u * 25)
        put_bus(fr, 500, 1640 - 30 * abs(math.sin(u * 12)) * math.exp(-u * 5), angle=tilt)
        bx, by = 880 + 1150 * u, 1730 - 1500 * u + 1300 * u * u
        if bx < W + 450:
            put(fr, flipS("hit-brute-2", 460), bx, by, angle=-u * 520)
    if t < HIT1 - 0.08:
        f = ease_out(t / (HIT1 - 0.08))
        put(fr, S("run-gavel-1", HG), 120 + 380 * f, 1500 - 260 * math.sin(f * math.pi))
    elif t < HIT1 + bt(2):
        put(fr, S("atk-gavel-2", HG), 560, 1400)
    else:
        put(fr, S("base-gavel-0", HG), 560 - 40 * (t - HIT1 - bt(2)), 1400 + 300 * ease_out((t - HIT1 - bt(2)) / 0.3))
    if HIT1 <= t < HIT1 + 0.6:
        k = ease_out((t - HIT1) / 0.18)
        burst(fr, 780, 1260, 220 * k, rot=t * 3)
        put_text(fr, "POW!", 780, 1260, 130, scale=k)
    snowfall(fr, t)
    hook_banner(fr, t)
    return fr

def scene2(t):
    """2.14-4.81 Ratchet slides in, Blast Captain lands: the Squad is here."""
    fr = STREET.copy()
    put_bus(fr, 560, 1420, w=640)
    u = t - S2
    # Gavel holds center-left
    k = int(u / B)
    put(fr, S("base-gavel-0" if k % 2 else "dance-gavel-5", HG), 250, 1880 - 8 * abs(math.sin(u * math.pi / B)))
    # Ratchet slides in from the right
    f = ease_out((u - 0.15) / 0.45)
    put(fr, flipS("run-ratchet-1" if f < 1 else "base-ratchet-0", HR), 1300 - 450 * f, 1880)
    # Blast Captain drops in from the sky at bt(6)
    land = bt(6)
    if t < land:
        g = ease_in_out((t - S2 - 0.2) / (land - S2 - 0.2))
        put(fr, S("run-captain-1", 640), 560, -100 + 1980 * g, angle=-8)
    else:
        put(fr, S("base-captain-0", HC), 560, 1900)
        if t < land + 0.5:
            dust(fr, 560, 1890, (t - land) / 0.5)
    if t >= S2 + 0.15:
        put_text(fr, "SQUAD, ROLL OUT!", W / 2, 420, 100, scale=pop(t, S2 + 0.15), fill=(255, 205, 30))
    if t >= land + 0.15:
        put_text(fr, "BLAST CAPTAIN IS HERE!", W / 2, 560, 74, scale=pop(t, land + 0.15), fill=(255, 255, 255))
    snowfall(fr, t, 0.7)
    return fr

def scene3(t):
    """4.81-7.48 Vylex on purple rays; Flying No-Bots haul the bus away."""
    fr = Image.new("RGBA", (W, H))
    rays(fr, t, (70, 10, 90), (120, 30, 140), cy=1150)
    halftone(fr)
    u = t - S3
    swap = bt(11.5)
    vy = 1880 + 50 * (1 - ease_out(u / 0.3))
    put(fr, S("taunt-vylex-1" if t < swap else "taunt-vylex-2", 780), 540, vy)
    if t > S3 + 0.3:
        v = t - S3 - 0.3
        x = -380 + 700 * v
        y = 1000 - 260 * v
        put_bus(fr, x, y + 300, w=480, angle=-8 + 4 * math.sin(t * 7))
        put(fr, S("base-drone-0", 230), x - 120, y + 20, angle=-10)
        put(fr, S("base-drone-0", 230), x + 140, y + 20, angle=-10)
    if t >= S3 + 0.15:
        put_text(fr, "NO SCHOOL TODAY!", W / 2, 330, 104, scale=pop(t, S3 + 0.15))
    if t >= swap + 0.05:
        put_text(fr, "FIRST DAY BACK? TOO SCARY!", W / 2, 470, 70, scale=pop(t, swap + 0.05), fill=(255, 140, 230))
    return fr

def scene4(t):
    """7.48-10.68 sky chase: Ratchet BONK, Gavel POW, the bus falls, Blast Captain catches it."""
    fr = SKY.copy()
    hit1, hit2, catch = bt(16.5), bt(18), bt(19)
    u = t - S4
    # bus + drones flying left to right
    bx = 200 + 150 * u
    by = 700 + 20 * math.sin(t * 5)
    if t < hit2:
        put_bus(fr, bx, by + 300, w=560, angle=-4)
    elif t < catch:
        g = (t - hit2) / (catch - hit2)
        put_bus(fr, bx + (620 - bx) * g, by + 300 + 80 * g * g, w=560, angle=-4 + 4 * g)
    else:
        put_bus(fr, 620, 1080 + 10 * math.sin((t - catch) * 20) * math.exp(-(t - catch) * 6), w=560)
    # drone 1 (left) is hit by Ratchet at hit1
    if t < hit1:
        put(fr, S("base-drone-0", 240), bx - 150, by + 40, angle=-8)
    else:
        v = t - hit1
        put(fr, flipS("hit-drone-1", 240), bx - 150 - 900 * v, by + 40 - 900 * v, angle=v * 600)
    if t < hit2:
        put(fr, S("base-drone-0", 240), bx + 170, by + 40, angle=-8)
    else:
        v = t - hit2
        put(fr, S("hit-drone-1", 240), bx + 170 + 900 * v, by + 40 - 800 * v, angle=-v * 500)
    # Ratchet leaps up from the bottom left
    if t < hit1 + 0.5:
        f = ease_out((t - S4 - 0.1) / (hit1 - S4 - 0.1))
        put(fr, S("atk-ratchet-3" if f > 0.7 else "run-ratchet-1", HR), 120 + 180 * f, 2300 - 1060 * f)
    elif t < catch + 1:
        v = t - hit1 - 0.5
        put(fr, S("atk-ratchet-3", HR), 300 - 200 * v, 1240 + 1400 * v * v)
    if hit1 <= t < hit1 + 0.5:
        k = ease_out((t - hit1) / 0.15)
        burst(fr, bx - 150, by - 150, 160 * k, rot=t * 2)
        put_text(fr, "BONK!", bx - 150, by - 150, 110, scale=k)
    # Gavel kicks the right drone
    if t < hit2 + 0.5:
        f = ease_out((t - hit1) / (hit2 - hit1)) if t > hit1 else 0
        put(fr, flipS("atk-gavel-3", HG), 1250 - 380 * f, 2350 - 1080 * f)
    else:
        v = t - hit2 - 0.5
        put(fr, flipS("atk-gavel-3", HG), 870 + 200 * v, 1270 + 1400 * v * v)
    if hit2 <= t < hit2 + 0.5:
        k = ease_out((t - hit2) / 0.15)
        burst(fr, bx + 170, by - 150, 160 * k, rot=t * 2, color=(255, 240, 120))
        put_text(fr, "POW!", bx + 170, by - 150, 110, scale=k)
    # Blast Captain rises to catch it on one finger
    if t >= hit2:
        g = ease_out((t - hit2) / (catch - hit2))
        put(fr, S("dance-captain-1", 760), 560, 2700 - 860 * g)
    if t >= S4 + 0.1 and t < hit2:
        put_text(fr, "GET THAT BUS!", W / 2, 400, 104, scale=pop(t, S4 + 0.1), fill=(255, 205, 30))
    if t >= catch + 0.05:
        put_text(fr, "CAUGHT IT!", W / 2, 400, 120, scale=pop(t, catch + 0.05), fill=(255, 255, 255))
    return fr

def scene5(t):
    """10.68-12.82 the Brute stomps back; three-hero charge KA-BOOM; Vylex tantrum."""
    fr = STREET.copy()
    put_bus(fr, 300, 1420, w=600)
    smash = bt(22)
    if t < smash:
        f = (t - S5) / (smash - S5)
        bxx = 1300 - 380 * ease_in_out(f)
        put(fr, flipS("run-brute-1", 620), bxx, 1820 - 16 * abs(math.sin(t * 10)))
        if t >= S5 + 0.1:
            put_text(fr, "UH-OH! THE BRUTE!", W / 2, 420, 98, scale=pop(t, S5 + 0.1), fill=(255, 140, 230))
    else:
        v = t - smash
        bxx, byy = 920 + 1000 * v, 1820 - 1600 * v + 1200 * v * v
        if bxx < W + 450:
            put(fr, flipS("hit-brute-2", 470), bxx, byy, angle=-v * 500)
    f = ease_out((t - S5 - 0.2) / 0.9)
    off = 0 if t < smash else 40 * min(1, (t - smash) * 4)
    put(fr, S("run-captain-1" if t < smash else "base-captain-0", 640 if t < smash else HC), -460 + 700 * f + off, 1700)
    put(fr, S("run-ratchet-1" if t < smash else "atk-ratchet-3", HR), -300 + 750 * f + off, 1830)
    put(fr, S("run-gavel-1" if t < smash else "atk-gavel-2", HG), -160 + 920 * f + off, 1910)
    if smash <= t < smash + 0.5:
        k = ease_out((t - smash) / 0.15)
        burst(fr, 830, 1160, 210 * k, rot=t * 2)
        put_text(fr, "KA-BOOM!", 830, 1160, 110, scale=k)
    if t >= 12.0:
        f2 = ease_out((t - 12.0) / 0.2)
        cx, cy, r = 790, 660, int(200 * f2)
        if r > 10:
            ins = Image.new("RGBA", (2 * r, 2 * r))
            rays(ins, t, (70, 10, 90), (120, 30, 140), cx=r, cy=r)
            v = S("tantrum-vylex-3", min(2 * r, 700))
            put(ins, v, r, 2 * r + int(0.25 * r))
            m = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
            ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m)), "L"))
            ImageDraw.Draw(fr).ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(255, 255, 255))
            fr.alpha_composite(ins, (cx - r, cy - r))
            put_text(fr, "CURSES!", cx, cy + r + 60, 80, scale=pop(t, 12.1), fill=(255, 120, 220))
    snowfall(fr, t, 0.6)
    return fr

def scene6(t):
    """12.82-18.0 the bus is parked at school; heroes dance on the beat; lesson + Joshua 1:9."""
    fr = SCHOOL.copy()
    put_bus(fr, 760, 1520, w=560, flip=True)
    k = int((t - S6) / B)
    bounce = 14 * abs(math.sin((t - S6) * math.pi / B))
    put(fr, S("dance-gavel-2" if k % 2 else "dance-gavel-5", HG), 200, 1890 - bounce)
    put(fr, S("dance-captain-2" if k % 2 else "dance-captain-1", HC if k % 2 else 700), 540, 1890 - bounce)
    put(fr, flipS("dance-ratchet-1" if k % 2 else "dance-ratchet-3", HR), 880, 1890 - bounce)
    l1, l2, l3, card = S6 + 0.15, bt(26.5), bt(29), bt(30)
    if l1 <= t < l2:
        put_text(fr, "THE BUS IS BACK!", W / 2, 300, 100, scale=pop(t, l1), fill=(255, 205, 30))
    if t >= l2:
        put_text(fr, "NEW START? BE BRAVE!", W / 2, 260, 96, scale=pop(t, l2), fill=(255, 255, 255))
    if t >= l3:
        put_text(fr, "GOD IS WITH YOU!", W / 2, 380, 96, scale=pop(t, l3), fill=(255, 205, 30))
    if t >= card:
        op = ease_out((t - card) / 0.3)
        d = ImageDraw.Draw(fr, "RGBA")
        d.rounded_rectangle([60, 470, W - 60, 790], radius=28, fill=(20, 40, 110, int(230 * op)))
        lines = ["\u201cBe strong and courageous...",
                 "for the LORD your God is with",
                 "you wherever you go.\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 530 + i * 70, 58, opacity=op, sw=0, font=BG_FONT)
        put_text(fr, "JOSHUA 1:9 (ESV)", W / 2, 750, 48, opacity=op, fill=(255, 205, 30), sw=0, font=BG_FONT)
    snowfall(fr, t, 0.4)
    return fr

LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((860, int(LOGO_IM.height * 860 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")

def endcard(t):
    fr = Image.new("RGBA", (W, H))
    rays(fr, t, (20, 40, 120), (40, 70, 170), cy=800)
    halftone(fr, (255, 255, 255, 30))
    s = ease_out((t - S7) / 0.25)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(760 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1110, 100, scale=pop(t, S7 + 0.15), fill=(255, 205, 30))
    put_text(fr, "www.theboomsquad.com", W / 2, 1245, 64, scale=pop(t, S7 + 0.3), fill=(255, 255, 255))
    k = int((t - S7) / B)
    bounce = 12 * abs(math.sin((t - S7) * math.pi / B))
    e = ease_out((t - S7 - 0.2) / 0.3)
    yb = 1900 + 300 * (1 - e)
    put(fr, S("dance-gavel-5" if k % 2 else "dance-gavel-2", 400), 220, yb - bounce)
    put(fr, S("dance-captain-2" if k % 2 else "dance-captain-1", 520 if k % 2 else 540), 540, yb - bounce)
    put(fr, flipS("dance-ratchet-3" if k % 2 else "dance-ratchet-1", 340), 860, yb - bounce)
    snowfall(fr, t, 0.5)
    return fr

SCENES = [(0.0, scene1), (S2, scene2), (S3, scene3), (S4, scene4), (S5, scene5), (S6, scene6), (S7, endcard)]
WIPE = 0.18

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
        # comic slash wipe: new panel cuts in on a diagonal from the right, white slash edge
        prev = SCENES[i - 1][1](t0 - 0.001)
        p = ease_out((t - t0) / WIPE)
        x = W + 500 - (W + 1000) * p
        m = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(m)
        md.polygon([(x, 0), (W + 600, 0), (W + 600, H), (x - 500, H)], fill=255)
        out = prev.copy()
        out.paste(fr, (0, 0), m)
        d = ImageDraw.Draw(out)
        d.line([(x, 0), (x - 500, H)], fill=(255, 255, 255), width=22)
        fr = out
    return fr

FLASHES = [HIT1, bt(16.5), bt(18), bt(22)]
SHAKES = [(HIT1, 24), (bt(16.5), 12), (bt(18), 14), (bt(19), 10), (bt(22), 26), (bt(6), 12)]

FRAME0 = None
def frame(i):
    t = i / FPS
    fr = raw(t).convert("RGB")
    z = 1.0
    if HIT1 + 0.05 <= t < S2:  # punch-in right after the hit (big change by 1.0 s)
        z = 1.0 + 0.12 * ease_out((t - HIT1 - 0.05) / 0.15)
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
