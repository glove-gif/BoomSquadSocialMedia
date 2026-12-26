#!/usr/bin/env python3
"""Boom Squad BSB hero reel 2026-12-26: "Mad Meter" (post Thu 2027-01-07).
Vylex's No-Bot Brute GROWS every time the heroes get mad. Buster and Scout hit it angrily and it towers over
them; BeBot says "Stay calm!", the Squad breathes in and out, and the Brute shrinks to tiny. BeBot boops it away.
Lesson: be slow to anger (James 1:19). Song: Power Drop (Power Power Up album, lyrics OK) from 104.08 s
("Ready, set, go, go, go! Beep beep boop boop, do the robot! ... Get ready for the power drop!").
In-session PIL engine. Art = Drive "BSB Sprites" numbered frames, loaded ONLY through sprite_layer."""
import math, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
B = 0.418  # one beat of Power Drop (~143.55 BPM), grid starts at 104.08 s
ART = "/tmp/r/art/"
LG = "/tmp/r/fonts/luckiest.ttf"
BGF = "/tmp/r/fonts/bangers.ttf"
LOGO = "/home/claude/boomsquadsocialmedia/bsb-comic-assets/BSB00-v2/bsbv1-logo-tbs-buddies.png"


def bt(k):
    return k * B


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
    if im.width > W - 110:
        r = (W - 110) / im.width
        im = im.resize((int(im.width * r), int(im.height * r)), Image.BICUBIC)
    place(frame, im, (cx - im.width / 2, cy - im.height / 2), opacity)


def burst(frame, cx, cy, r, color=(255, 214, 40), inner=(255, 110, 20), n=14, rot=0.0):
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


def rays(fr, t, c1, c2, cx=540, cy=900, box=None):
    d = ImageDraw.Draw(fr)
    x0, y0, x1, y1 = box or (0, 0, fr.width, fr.height)
    d.rectangle([x0, y0, x1, y1], fill=c1)
    n = 18
    for i in range(n):
        a0 = t * 0.6 + i * 2 * math.pi / n
        a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0)),
                   (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=c2)




# ---------------------------------------------------------------- winter city rooftop, bright day
rng = random.Random(226)
GROUND = 1800


def rooftop():
    a = np.zeros((H, W, 4), np.uint8)
    yy = np.linspace(0, 1, H)[:, None]
    top, low = np.array([70, 150, 235]), np.array([205, 232, 255])
    g = np.clip(yy / 0.62, 0, 1)[..., None] ** 1.3
    a[..., :3] = np.clip(top + (low - top) * g, 0, 255).astype(np.uint8)
    a[..., 3] = 255
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    d.ellipse([800, 150, 990, 340], fill=(255, 236, 150))
    # clouds
    for cx, cy, s in ((220, 300, 1.0), (640, 210, 0.7), (900, 520, 0.8)):
        for dx, dy, r in ((0, 0, 70), (70, -25, 60), (140, 0, 65), (60, 25, 60)):
            d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s], fill=(255, 255, 255))
    # far skyline (lavender) and near skyline (slate) with windows
    for layer, col, wcol, base, seed in ((0, (170, 165, 220), (205, 200, 240), 1330, 3), (1, (95, 105, 160), (255, 220, 120), 1420, 7)):
        r = random.Random(seed)
        x = -20
        while x < W:
            bw = r.randint(90, 170)
            bh = r.randint(260, 560) if layer == 0 else r.randint(180, 420)
            d.rectangle([x, base - bh, x + bw, base + 200], fill=col)
            d.rectangle([x, base - bh - 14, x + bw, base - bh], fill=tuple(min(255, c + 25) for c in col))
            for wy in range(base - bh + 30, base + 100, 54):
                for wx in range(x + 16, x + bw - 24, 38):
                    if r.random() < 0.6:
                        d.rectangle([wx, wy, wx + 18, wy + 26], fill=wcol)
            x += bw + r.randint(6, 22)
    # water tower (left back)
    d.rectangle([60, 1150, 76, 1500], fill=(110, 70, 50)); d.rectangle([224, 1150, 240, 1500], fill=(110, 70, 50))
    d.rectangle([40, 1010, 260, 1170], fill=(160, 95, 60))
    d.polygon([(30, 1010), (150, 920), (270, 1010)], fill=(120, 70, 45))
    for k in range(5):
        d.line([(40, 1040 + k * 30), (260, 1040 + k * 30)], fill=(135, 80, 52), width=4)
    # parapet wall + roof floor with snow patches
    d.rectangle([0, 1480, W, 1560], fill=(185, 95, 70))
    for bx in range(0, W, 90):
        for row in range(2):
            ox = 45 if row else 0
            d.rectangle([bx + ox, 1484 + row * 38, bx + ox + 84, 1518 + row * 38], outline=(150, 72, 55), width=4)
    d.rectangle([0, 1468, W, 1484], fill=(240, 246, 255))
    for i in range(H - 1560):
        f = i / (H - 1560)
        d.line([(0, 1560 + i), (W, 1560 + i)], fill=(int(150 - 30 * f), int(156 - 30 * f), int(170 - 30 * f)))
    for sx, sy, sw in ((80, 1650, 220), (520, 1740, 260), (860, 1620, 180), (300, 1860, 300)):
        d.ellipse([sx, sy, sx + sw, sy + 40], fill=(236, 242, 252))
    # vent pipes
    d.rectangle([930, 1380, 990, 1480], fill=(170, 175, 185)); d.rectangle([915, 1370, 1005, 1392], fill=(140, 145, 155))
    return im


BG = rooftop()
RED = Image.new("RGBA", (W, H), (230, 40, 30, 255))
TEAL = Image.new("RGBA", (W, H), (40, 190, 170, 255))


def tinted(mad, calm=0.0):
    fr = BG.copy()
    if mad > 0.01:
        fr = Image.blend(fr, RED, 0.38 * mad)
    if calm > 0.01:
        fr = Image.blend(fr, TEAL, 0.22 * calm)
    return fr


# ---------------------------------------------------------------- timing (beat grid)
H1 = bt(2)    # 0.836 Buster's flying punch -> Brute grows
H2 = bt(10)   # 4.18 Scout's kick -> grows
H3 = bt(12)   # 5.02 Buster's punch -> grows
H4 = bt(14)   # 5.85 Brute stomps: heroes knocked back
SHR = [bt(23), bt(24), bt(25), bt(26)]   # 9.61 .. 10.87 shrink steps
H5 = bt(30)   # 12.54 BeBot's boop
END0 = 18.0

# brute height and MAD level over time: (time, height, mad)
KEYS = [(0, 560, 0.25), (H1, 720, 0.5), (H2, 840, 0.72), (H3, 960, 0.92), (H4, 960, 1.0),
        (SHR[0], 790, 0.7), (SHR[1], 610, 0.45), (SHR[2], 430, 0.22), (SHR[3], 240, 0.0)]


def keyval(t, idx):
    v = KEYS[0][idx]
    for i, k in enumerate(KEYS):
        if t >= k[0]:
            prev = KEYS[i - 1][idx] if i else k[idx]
            u = ease_out((t - k[0]) / 0.16)
            v = prev + (k[idx] - prev) * u
    return v


def brute_h(t):
    return keyval(t, 1)


def mad(t):
    return keyval(t, 2)


def calm(t):
    return min(1.0, max(0.0, (t - 8.3) / 2.6))


HK = 470  # kid hero height
HS = {"buster": 1.0, "scout": 0.92, "bebot": 0.86}


def hero(name, kind, scale=1.0):
    return S(f"{kind}-{name}-bsb-{ {'atk-scout': 2, 'atk-buster': 1, 'air-buster': 1, 'run-scout': 1, 'run-buster': 1, 'run-bebot': 1, 'air-bebot': 1}.get(kind + '-' + name, 0) }", HK * HS[name] * scale)


def meter(fr, t):
    if t >= 13.2:
        return
    op = 1.0 if t < 12.9 else max(0, 1 - (t - 12.9) / 0.3)
    m = mad(t)
    overlay(fr, [560, 110, 1010, 270], (20, 20, 40, int(220 * op)), 28)
    put_text(fr, "MAD METER", 785, 150, 46, opacity=op, fill=(255, 255, 255), sw=4)
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle([595, 192, 975, 240], radius=22, fill=(60, 60, 80))
    w = int(380 * m)
    if w > 20:
        col = (int(90 + 165 * m), int(220 - 170 * m), 60) if m > 0.15 else (80, 220, 120)
        if m >= 0.99 and int(t * 8) % 2:
            col = (255, 240, 80)
        d.rounded_rectangle([595, 192, 595 + w, 240], radius=22, fill=col)


def anger_aura(fr, cx, bottom, h, m, t):
    if m < 0.05:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for k in range(3):
        r = h * (0.42 + 0.08 * k) * (1 + 0.04 * math.sin(t * 12 + k))
        d.ellipse([cx - r * 0.8, bottom - h * 0.55 - r, cx + r * 0.8, bottom - h * 0.55 + r], fill=(255, 60, 40, int(55 * m)))
    fr.alpha_composite(lay)


def brute(fr, t, cx, name="base-brute-bsb-0", flip=True):
    h = brute_h(t)
    stomp = 10 * abs(math.sin(t * 7)) if h > 300 else 0
    anger_aura(fr, cx, GROUND, h, mad(t), t)
    put(fr, S(name, h, flip), cx, GROUND + 20 - stomp)
    return h


def grow_word(fr, t, t0, x, y):
    if t0 <= t < t0 + 0.7:
        put_text(fr, "GROW!", x, y, 92, scale=pop(t, t0, 0.14) or 0, fill=(255, 120, 220))


def hook_banner(fr, t):
    if t > 2.3:
        return
    op = 1.0 if t < 2.05 else max(0, 1 - (t - 2.05) / 0.25)
    y0, y1 = 330, 600
    overlay(fr, [60, y0, W - 60, y1], (170, 30, 40, int(238 * op)), 36)
    put_text(fr, "GET MAD...", W / 2, y0 + 78, 108, opacity=op)
    put_text(fr, "AND IT GROWS!", W / 2, y0 + 196, 108, fill=(255, 215, 60), opacity=op)


def hit_fx(fr, t, t0, x, y, word, r=200):
    if t0 <= t < t0 + 0.42:
        k = ease_out((t - t0) / 0.14)
        burst(fr, x, y, r * k, rot=t * 3)
        put_text(fr, word, x, y, 104, scale=k)


# ---------------------------------------------------------------- scenes
def scene1(t):
    """0-2.3 cold open: the Brute stomps in; Buster's flying punch BAM at 0.84 s and the Brute GROWS."""
    fr = tinted(mad(t))
    bx = 760 - 60 * min(t, 2.3)
    h = brute(fr, t, bx)
    if t < H1:
        f = ease_out(t / H1)
        put(fr, hero("buster", "air"), 120 + 380 * f, 1560 - 120 * f)
    else:
        u = t - H1
        if u < 0.5:
            put(fr, hero("buster", "air"), 500 - 300 * ease_out(u / 0.5), 1440 + 360 * ease_out(u / 0.5), angle=18 * (1 - u / 0.5))
        else:
            put(fr, hero("buster", "run"), 200, GROUND + 60)
            if u < 1.4:
                put_text(fr, "HUH?!", 210, GROUND - HK - 30, 72, scale=pop(t, H1 + 0.5) or 0, fill=(255, 255, 255))
    hit_fx(fr, t, H1, bx - 110, GROUND - h * 0.42, "BAM!", 180)
    grow_word(fr, t, H1 + 0.18, bx + 120, GROUND - h - 50)
    hook_banner(fr, t)
    meter(fr, t)
    return fr


def scene2(t):
    """2.3-3.8 Vylex explains: his Brute eats anger."""
    fr = Image.new("RGBA", (W, H))
    rays(fr, t, (70, 10, 70), (130, 25, 120), cy=1150)
    u = t - 2.3
    for i in range(4):
        x = (u * 380 + i * 300) % 1300 - 100
        put(fr, S("air-nobots-bsb-1", 260), x, 980 + 60 * math.sin(u * 4 + i) + (i % 2) * 260)
    name = "taunt-vylex-bsb-1" if t >= 3.05 else "scheme-vylex-bsb-1"
    put(fr, S(name, 980), 540, 1880 + 60 * (1 - ease_out(u / 0.3)))
    put_text(fr, "MY BRUTE", W / 2, 400, 108, scale=pop(t, 2.36) or 0, fill=(255, 120, 220))
    put_text(fr, "EATS ANGER!", W / 2, 530, 108, scale=pop(t, 2.5) or 0)
    meter(fr, t)
    return fr


def scene3(t):
    """3.8-6.7 the heroes get mad: Scout's kick and Buster's punch make it bigger; it stomps them back."""
    fr = tinted(mad(t))
    bx = 700
    name = "base-brute-bsb-2" if t >= H4 - 0.1 else "base-brute-bsb-0"
    h = brute(fr, t, bx, name)
    back = ease_out((t - H4) / 0.35) if t >= H4 else 0
    # Scout
    if t < H2 - 0.05:
        f = ease_out((t - 3.8) / 0.32)
        put(fr, hero("scout", "run"), -100 + 380 * f, GROUND + 40)
    elif t < H2 + 0.45:
        put(fr, hero("scout", "atk"), 330, GROUND + 40)
    else:
        put(fr, hero("scout", "base"), 160 - 60 * back, GROUND + 40, angle=10 * back)
    # Buster
    if t < H3 - 0.05:
        put(fr, hero("buster", "run"), 120 + 40 * math.sin(t * 9), GROUND + 60)
    elif t < H3 + 0.45:
        put(fr, hero("buster", "atk"), 430, GROUND + 60)
    else:
        put(fr, hero("buster", "base"), 400 - 70 * back, GROUND + 60, angle=10 * back)
    hit_fx(fr, t, H2, bx - 70, GROUND - h * 0.62, "WHAM!", 170)
    hit_fx(fr, t, H3, bx - 70, GROUND - h * 0.64, "POW!", 170)
    grow_word(fr, t, H2 + 0.18, bx + 150, GROUND - h - 40)
    grow_word(fr, t, H3 + 0.18, bx + 150, max(420, GROUND - h - 40))
    if 4.35 <= t < 5.75:
        put_text(fr, "IT KEEPS", W / 2, 400, 104, scale=pop(t, 4.35) or 0)
        put_text(fr, "GROWING!", W / 2, 520, 104, scale=pop(t, 4.45) or 0, fill=(255, 215, 60))
    if t >= H4:
        burst(fr, bx, GROUND - 40, 260 * ease_out((t - H4) / 0.2) * (1 if t < H4 + 0.4 else 0.0001), color=(255, 240, 200), inner=(255, 150, 80), n=10)
        put_text(fr, "STOMP!", bx, GROUND - 60, 96, scale=(pop(t, H4) or 0) if t < H4 + 0.5 else 0)
        put_text(fr, "UH-OH!", W / 2, 440, 120, scale=pop(t, H4 + 0.15) or 0, fill=(255, 120, 220))
    meter(fr, t)
    return fr


def calm_ring(fr, t):
    """soft breathing circle (an effect: no outline)."""
    if t < 8.3 or t >= 11.3:
        return
    if t < 9.6:
        k = ease_in_out((t - 8.3) / 1.2)
    else:
        k = 1 - ease_in_out((t - 9.6) / 1.3)
    r = 220 + 280 * k
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, a in enumerate((50, 70, 90)):
        rr = r * (1 - 0.18 * i)
        d.ellipse([360 - rr, 1500 - rr, 360 + rr, 1500 + rr], fill=(150, 255, 235, a))
    fr.alpha_composite(lay)


def scene4(t):
    """6.7-11.3 BeBot: "Stay calm!" Breathe in, breathe out; the Brute shrinks on the beat."""
    fr = tinted(mad(t), calm(t))
    bx = 780
    h = brute(fr, t, bx, "base-brute-bsb-0")
    calm_ring(fr, t)
    breathe = 0.0
    if 8.3 <= t < 9.6:
        breathe = ease_in_out((t - 8.3) / 1.2)
    elif 9.6 <= t < 11.0:
        breathe = 1 - ease_in_out((t - 9.6) / 1.3)
    sc = 1 + 0.03 * breathe
    put(fr, hero("scout", "base", sc), 140, GROUND + 40)
    put(fr, hero("buster", "base", sc), 560, GROUND + 60)
    # BeBot flies in, then lands between them
    if t < 7.6:
        f = ease_out((t - 6.7) / 0.6)
        put(fr, hero("bebot", "air"), 1150 - 800 * f, 900 + 400 * f)
    else:
        put(fr, hero("bebot", "base" if t < 10.9 else "dance", sc), 350, GROUND + 70)
    if 6.85 <= t < 8.3:
        put_text(fr, "BEEP BOOP!", W / 2, 400, 104, scale=pop(t, 6.85) or 0, fill=(120, 220, 255))
        put_text(fr, "STAY CALM!", W / 2, 520, 112, scale=pop(t, 7.0) or 0, fill=(255, 255, 255))
    if 8.3 <= t < 9.6:
        put_text(fr, "BREATHE IN...", W / 2, 460, 112, scale=pop(t, 8.32) or 0, fill=(150, 255, 235))
    if 9.6 <= t < 11.3:
        put_text(fr, "BREATHE OUT...", W / 2, 460, 112, scale=pop(t, 9.62) or 0, fill=(150, 255, 235))
    for s in SHR:
        if s <= t < s + 0.5:
            put_text(fr, "SHRINK!", bx + 40, max(700, GROUND - brute_h(t) - 60), 80, scale=pop(t, s, 0.12) or 0, fill=(120, 255, 160))
    meter(fr, t)
    return fr


def scene5(t):
    """11.3-13.2 the tiny Brute; BeBot's boop sends it flying."""
    fr = tinted(0, 1.0)
    bx = 700
    if t < H5:
        put(fr, S("base-brute-bsb-2", 240, True), bx, GROUND + 20 - 30 * abs(math.sin(t * 9)))
    else:
        v = t - H5
        put(fr, S("base-brute-bsb-2", 240, True), bx + 1100 * v, GROUND - 1400 * v + 900 * v * v, angle=-v * 700)
    put(fr, hero("scout", "base"), 140, GROUND + 40)
    put(fr, hero("buster", "base"), 330, GROUND + 60)
    if t < H5 - 0.4:
        f = ease_out((t - 11.3) / (H5 - 0.4 - 11.3))
        put(fr, hero("bebot", "run"), 330 + 210 * f, GROUND + 70)
    else:
        put(fr, hero("bebot", "dance" if t >= H5 else "base"), 545, GROUND + 70)
    if 11.32 <= t < H5:
        put_text(fr, "AWW...", W / 2, 400, 104, scale=pop(t, 11.32) or 0)
        put_text(fr, "SO TINY!", W / 2, 520, 112, scale=pop(t, 11.5) or 0, fill=(255, 215, 60))
    hit_fx(fr, t, H5, bx - 20, GROUND - 160, "BOOP!", 170)
    meter(fr, t)
    return fr


def tantrum_inset(fr, t, t0, t1, cx=790, cy=840):
    if not (t0 <= t < t1):
        return
    f = ease_out((t - t0) / 0.2) * (1 - ease_out((t - (t1 - 0.3)) / 0.3))
    r = int(200 * f)
    if r <= 10:
        return
    ins = Image.new("RGBA", (2 * r, 2 * r))
    rays(ins, t, (70, 10, 70), (130, 25, 120), cx=r, cy=r)
    put(ins, S("tantrum-vylex-bsb-1", min(int(2.3 * r), 960)), r, int(2.3 * r))
    m = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m)), "L"))
    ImageDraw.Draw(fr).ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(255, 255, 255))
    fr.alpha_composite(ins, (cx - r, cy - r))
    put_text(fr, "CURSES!", cx, cy + r + 60, 76, scale=pop(t, t0 + 0.1) or 0, fill=(255, 120, 220))


DANCE = {"bebot": [0, 2, 3], "scout": [0, 2], "buster": [0, 2]}


def scene6(t):
    """13.2-18.0 calm wins: heroes dance on the beat; Vylex tantrum; James 1:19 card."""
    fr = tinted(0, 1.0)
    k = int(t / B)
    bounce = 16 * abs(math.sin(t * math.pi / B))
    for name, x in (("scout", 190), ("bebot", 540), ("buster", 890)):
        fl = DANCE[name]
        put(fr, S(f"dance-{name}-bsb-{fl[(k // 2) % len(fl)]}", HK * HS[name]), x, GROUND + 70 - bounce)
    if t < 14.6:
        put_text(fr, "CALM WINS!", W / 2, 400, 124, scale=pop(t, 13.22) or 0, fill=(120, 255, 160))
    tantrum_inset(fr, t, 13.35, 14.6)
    if t >= 14.6:
        put_text(fr, "BE SLOW", W / 2, 330, 104, scale=pop(t, 14.6) or 0, fill=(255, 215, 60))
        put_text(fr, "TO ANGER!", W / 2, 450, 104, scale=pop(t, 14.7) or 0, fill=(255, 215, 60))
        op = ease_out((t - 14.75) / 0.3)
        overlay(fr, [60, 560, W - 60, 1060], (20, 90, 110, int(235 * op)), 28)
        lines = ["\u201c...let every person be",
                 "quick to hear,",
                 "slow to speak,",
                 "slow to anger\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 630 + i * 86, 70, opacity=op, sw=0, font=BGF)
        put_text(fr, "JAMES 1:19 (ESV)", W / 2, 1000, 56, opacity=op, fill=(255, 215, 60), sw=0, font=BGF)
    return fr


LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((820, int(LOGO_IM.height * 820 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")


def endcard(t):
    fr = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(fr)
    for i in range(H):
        f = i / H
        d.line([(0, i), (W, i)], fill=(int(30 + 30 * f), int(120 + 50 * f), int(200 - 30 * f)))
    s = ease_out((t - END0) / 0.22)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(720 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1180, 104, scale=pop(t, END0 + 0.08) or 0, fill=(255, 215, 60))
    put_text(fr, "www.theboomsquad.com", W / 2, 1315, 66, scale=pop(t, END0 + 0.16) or 0)
    return fr


FLASHES = [H1, H2, H3, H4, H5]
SHAKES = [(H1, 22), (H2, 14), (H3, 16), (H4, 32), (H5, 12)]
ZOOM_AT = 0.95


def raw(t):
    if t < 2.3:
        return scene1(t)
    if t < 3.8:
        return scene2(t)
    if t < 6.7:
        return scene3(t)
    if t < 11.3:
        return scene4(t)
    if t < 13.2:
        return scene5(t)
    if t < END0:
        return scene6(t)
    return endcard(t)


FRAME0 = None
def frame(i):
    t = i / FPS
    fr = raw(t)
    z = 1.0
    if ZOOM_AT <= t < 2.3:
        z = 1.0 + 0.10 * ease_out((t - ZOOM_AT) / 0.2)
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
