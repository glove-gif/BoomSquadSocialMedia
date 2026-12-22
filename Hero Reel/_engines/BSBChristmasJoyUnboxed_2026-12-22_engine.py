#!/usr/bin/env python3
"""Boom Squad BSB hero reel 2026-12-22: "Christmas Joy Unboxed" (post Sun 2026-12-27, Christmas season).
Vylex says Christmas is over and sends No-Bots to box up the treehouse Christmas; Ratchet, Gavel and
Buster unbox the joy. Lesson: Christmas joy keeps going (Luke 2:20).
In-session PIL engine. Art = Drive "BSB Sprites" numbered frames, loaded ONLY through sprite_layer."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
B = 0.6864  # two beats of Deck the Halls (~174.8 BPM) from 94.814 s
ART = "/tmp/r/art/"
LG = "/tmp/r/fonts/luckiest.ttf"
BG_FONT = "/tmp/r/fonts/bangers.ttf"
LOGO = "/home/claude/boomsquadsocialmedia/bsb-comic-assets/BSB00-v2/bsbv1-logo-tbs-buddies.png"


def bt(k):
    return k * B


_spr = {}
def S(name, h):
    h = int(round(h / 4.0) * 4)
    k = (name, h)
    if k not in _spr:
        _spr[k] = load_character(ART + name + ".png", height=h)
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
    if im.width > W - 100:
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


def overlay(fr, xy, fill, radius=0):
    """Real alpha blend of a translucent shape (ImageDraw RGBA on an RGBA frame would overwrite)."""
    lay = Image.new("RGBA", fr.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if radius:
        d.rounded_rectangle(xy, radius=radius, fill=fill)
    else:
        d.rectangle(xy, fill=fill)
    fr.alpha_composite(lay)


# ---------------------------------------------------------------- snowy backyard treehouse world
rng = random.Random(27)
STARS = [(rng.random() * W, rng.random() * 900, rng.uniform(1.5, 4)) for _ in range(90)]
SNOW = [(rng.random() * W, rng.random() * H, rng.uniform(60, 160), rng.uniform(3, 8), rng.random() * 6.28) for _ in range(140)]
LIGHT = [(255, 70, 70), (255, 220, 60), (80, 200, 255), (120, 255, 120), (255, 140, 230)]
GROUND = 1480


def star_shape(d, cx, cy, r, fill, rot=-math.pi / 2):
    pts = []
    for i in range(10):
        a = rot + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    d.polygon(pts, fill=fill)


def world(lit=1.0, t=0.0, has_star=True, show_tree=True):
    """Night backyard: treehouse in a big oak (left), Christmas pine (right), snow."""
    a = np.zeros((H, W, 4), np.uint8)
    yy = np.linspace(0, 1, H)[:, None]
    top = np.array([12, 18, 60]) + np.array([10, 14, 40]) * lit
    bot = np.array([40, 60, 130]) + np.array([30, 30, 50]) * lit
    a[..., :3] = np.clip(top + (bot - top) * yy[..., None] ** 1.3, 0, 255).astype(np.uint8)
    a[..., 3] = 255
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    for (sx, sy, r) in STARS:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 250, 220))
    d.ellipse([830, 150, 960, 280], fill=(250, 245, 215))  # moon
    d.ellipse([800, 135, 925, 260], fill=tuple(int(v) for v in top))
    # distant snowy hills
    d.ellipse([-300, 1250, 700, 1700], fill=(200, 215, 240))
    d.ellipse([400, 1290, 1500, 1720], fill=(185, 202, 235))
    # oak trunk + treehouse
    d.rectangle([150, 760, 250, GROUND + 20], fill=(95, 60, 35))
    d.polygon([(250, 900), (360, 800), (370, 820), (260, 930)], fill=(95, 60, 35))
    d.rectangle([20, 560, 440, 800], fill=(170, 105, 55))
    for yb in range(580, 800, 44):
        d.line([(20, yb), (440, yb)], fill=(140, 85, 45), width=4)
    d.polygon([(0, 570), (230, 400), (460, 570)], fill=(150, 40, 40))
    d.polygon([(0, 570), (230, 400), (460, 570), (430, 560), (230, 425), (30, 560)], fill=(245, 248, 255))
    win = (255, 225, 140) if lit > 0.5 else (60, 50, 70)
    d.rectangle([160, 620, 290, 730], fill=win)
    d.line([(225, 620), (225, 730)], fill=(140, 85, 45), width=6)
    d.line([(160, 675), (290, 675)], fill=(140, 85, 45), width=6)
    # ladder
    for yl in range(820, GROUND, 60):
        d.line([(290, yl), (350, yl)], fill=(120, 75, 40), width=8)
    d.line([(290, 800), (290, GROUND)], fill=(120, 75, 40), width=8)
    d.line([(350, 800), (350, GROUND)], fill=(120, 75, 40), width=8)
    # string lights along the roof edge
    for i in range(14):
        px = 10 + i * 33
        py = 575 + 10 * math.sin(i * 1.3)
        col = LIGHT[(i + int(t * 5)) % 5] if lit > 0.5 else (70, 70, 80)
        d.ellipse([px - 9, py, px + 9, py + 22], fill=col)
    if show_tree:
        # Christmas pine
        cx, base = 820, GROUND + 10
        for k, (wd, y0, y1) in enumerate(((330, 980, 1360), (270, 830, 1150), (200, 700, 950))):
            d.polygon([(cx - wd, y1), (cx, y0), (cx + wd, y1)], fill=(30, 110, 60))
            d.line([(cx - wd, y1), (cx + wd, y1)], fill=(235, 245, 255), width=10)
        d.rectangle([cx - 40, 1360, cx + 40, base], fill=(100, 60, 30))
        for i in range(22):
            ang = i * 2.4
            ry = 760 + (i * 29) % 600
            half = (ry - 700) / 660 * 300
            px = cx + math.sin(ang) * half * 0.85
            col = LIGHT[(i + int(t * 5)) % 5] if lit > 0.5 else (60, 75, 70)
            d.ellipse([px - 12, ry - 12, px + 12, ry + 12], fill=col)
        if has_star:
            star_shape(d, cx, 690, 70, (255, 215, 40) if lit > 0.5 else (150, 130, 60))
    # snow ground
    for i in range(H - GROUND):
        f = i / (H - GROUND)
        d.line([(0, GROUND + i), (W, GROUND + i)], fill=(int(235 - 40 * f), int(242 - 34 * f), int(255 - 20 * f)))
    return im


BG_DARK = world(0.0, has_star=False)
BG_DARK_STAR = world(0.0, has_star=True)


def snow(frame, t, amt=1.0):
    d = ImageDraw.Draw(frame)
    for (sx, sy, sp, r, ph) in SNOW[: int(len(SNOW) * amt)]:
        y = (sy + sp * t) % H
        x = sx + 25 * math.sin(t * 1.5 + ph)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))


def xbox(w=300, h=230, label="CHRISTMAS", lid=0.0):
    """Cardboard storage box with a label. lid: 0 closed .. 1 flaps open."""
    im = Image.new("RGBA", (w + 80, h + 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 120
    d.rectangle([ox, oy, ox + w, oy + h], fill=(196, 150, 95))
    d.rectangle([ox, oy, ox + w, oy + 18], fill=(170, 125, 75))
    d.rectangle([ox + w / 2 - 22, oy, ox + w / 2 + 22, oy + h], fill=(230, 210, 160))  # tape
    lab = text_img(label, 44 if len(label) > 6 else 54, fill=(200, 30, 40), stroke=(255, 255, 255), sw=6)
    im.alpha_composite(lab, (int(ox + w / 2 - lab.width / 2), int(oy + h / 2 - lab.height / 2 + 14)))
    if lid > 0:
        ang = lid * 1.9
        for sgn in (-1, 1):
            hx = ox + (0 if sgn < 0 else w)
            ex = hx + sgn * math.cos(ang) * (-w / 2) * -1 * -1
            pts = [(hx, oy), (ox + w / 2, oy), (ox + w / 2 + sgn * (w / 2) * (1 - math.cos(ang)) * 0, oy - math.sin(ang) * 100)]
            d.polygon([(hx, oy), (ox + w / 2, oy), (ox + w / 2 + sgn * w * 0.1 * lid, oy - 110 * lid), (hx + sgn * 60 * lid, oy - 110 * lid)], fill=(210, 165, 105))
    else:
        d.rectangle([ox - 6, oy - 14, ox + w + 6, oy + 4], fill=(180, 135, 85))
    return im


BOX_CACHE = {}
def box(label="CHRISTMAS", lid=0.0, w=300, h=230):
    k = (label, round(lid, 2), w, h)
    if k not in BOX_CACHE:
        BOX_CACHE[k] = xbox(w, h, label, lid)
    return BOX_CACHE[k]


def put_box(frame, cx, bottom, label="CHRISTMAS", lid=0.0, angle=0.0, w=300, h=230):
    im = box(label, lid, w, h)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    place(frame, im, (cx - im.width / 2, bottom - im.height))


ORN = [(rng.choice(LIGHT), rng.uniform(-1, 1), rng.uniform(0.6, 1.3)) for _ in range(16)]
def spill(frame, cx, cy, u, spread=520):
    """Ornaments, lights and tinsel bursting out of a box (u = seconds since burst)."""
    d = ImageDraw.Draw(frame)
    for i, (col, dx, sp) in enumerate(ORN):
        x = cx + dx * spread * u * sp
        y = cy - 900 * u * sp + 1300 * u * u
        r = 20 + (i % 3) * 6
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        d.ellipse([x - r * 0.4, y - r * 0.6, x - r * 0.05, y - r * 0.25], fill=(255, 255, 255))
        d.rectangle([x - 6, y - r - 8, x + 6, y - r + 2], fill=(220, 200, 120))
    for j in range(3):
        pts = [(cx + (k - 6) * 40 * u * 2.2, cy - 500 * u + 1000 * u * u + 40 * math.sin(k + j)) for k in range(13)]
        d.line(pts, fill=(60, 120, 60), width=5)
        for k, p in enumerate(pts[::2]):
            d.ellipse([p[0] - 10, p[1] - 2, p[0] + 10, p[1] + 22], fill=LIGHT[(k + j) % 5])


def hook_banner(frame, t):
    if t > 2.6:
        return
    op = 1.0 if t < 2.35 else max(0, 1 - (t - 2.35) / 0.25)
    y0, y1 = 236, 520
    overlay(frame, [60, y0, W - 60, y1], (170, 20, 40, int(235 * op)), 36)
    put_text(frame, "VYLEX SAYS", W / 2, y0 + 80, 92, opacity=op)
    put_text(frame, "CHRISTMAS IS OVER?!", W / 2, y0 + 200, 92, fill=(255, 215, 60), opacity=op)


def rays(fr, t, c1, c2, cx=540, cy=900):
    d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, W, H], fill=c1)
    n = 18
    for i in range(n):
        a0 = t * 0.6 + i * 2 * math.pi / n
        a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0)),
                   (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=c2)


# nose-height order (STYLE-NOTES): Gavel a bit taller, Buster, Ratchet shortest
HS = {"gavel": 1.0, "buster": 0.95, "ratchet": 0.84}


# ---------------------------------------------------------------- scenes
def scene1(t):
    """0-2.4 cold open: a No-Bot runs off with the CHRISTMAS box; Ratchet's flying punch bursts it."""
    fr = BG_DARK_STAR.copy()
    hit = bt(1)  # 0.69
    if t < hit:
        nx = 640 - 110 * t
        bob = 12 * abs(math.sin(t * 12))
        put(fr, S("run-nobots-bsb-1", 500), nx, 1800 - bob)
        put_box(fr, nx + 20, 1800 - 470 - bob, lid=0.0)
    else:
        u = t - hit
        put(fr, S("run-nobots-bsb-1", 500), 560 + 700 * u, 1800 - 500 * u + 700 * u * u, angle=-u * 260)
        put_box(fr, 600 + 260 * u, 1500 - 600 * u + 700 * u * u, lid=min(1, u * 5), angle=u * 90)
        spill(fr, 600, 1250, u)
    # Ratchet flies in from the left
    if t < hit:
        f = ease_out(t / hit)
        put(fr, S("air-ratchet-bsb-1", 520), 60 + 280 * f, 1460 - 20 * f)
    else:
        u = t - hit
        put(fr, S("air-ratchet-bsb-1", 520), 340 + 60 * min(u, 1), 1440 - 20 * math.sin(u * 4))
    if hit <= t < hit + 0.5:
        k = ease_out((t - hit) / 0.16)
        burst(fr, 660, 1330, 220 * k, rot=t * 3)
        put_text(fr, "BAM!", 660, 1330, 120, scale=k)
    snow(fr, t, 0.7)
    hook_banner(fr, t)
    return fr


def scene2(t):
    """2.4-4.8 Vylex: Christmas is done, pack it away!"""
    fr = Image.new("RGBA", (W, H))
    rays(fr, t, (60, 10, 60), (120, 20, 110), cy=1100)
    u = t - 2.4
    # stack of packed boxes behind him
    for i, (bx, by) in enumerate(((180, 1880), (900, 1880), (180, 1640), (900, 1640))):
        if u > 0.15 * i:
            put_box(fr, bx, by + 300 * (1 - ease_out((u - 0.15 * i) / 0.25)), label="PACKED")
    name = "taunt-vylex-bsb-1" if u > bt(5) - 2.4 else "scheme-vylex-bsb-1"
    put(fr, S(name, 980), 540, 1860 + 50 * (1 - ease_out(u / 0.3)))
    # Flying No-Bot steals the tree-top star across the top
    dx = -250 + 760 * u
    put(fr, S("air-nobots-bsb-1", 300), dx, 1100)
    d = ImageDraw.Draw(fr)
    star_shape(d, dx + 120, 880, 60, (255, 215, 40))
    if t >= 2.5:
        put_text(fr, "CHRISTMAS IS DONE!", W / 2, 330, 96, scale=pop(t, 2.5) or 0)
    if t >= bt(5) - 0.1:
        put_text(fr, "PACK UP THE JOY!", W / 2, 470, 100, scale=pop(t, bt(5) - 0.1) or 0, fill=(255, 120, 220))
    return fr


ROLL = [("dance-ratchet-bsb-0", "atk-ratchet-bsb-0", "RATCHET", (255, 140, 40), "ratchet"),
        ("dance-gavel-bsb-0", "dance-gavel-bsb-2", "GAVEL", (255, 215, 40), "gavel"),
        ("dance-buster-bsb-0", "dance-buster-bsb-2", "BUSTER", (60, 170, 255), "buster")]


def gift(fr, cx, bottom, w, col, lid_up=0.0):
    d = ImageDraw.Draw(fr)
    h = w * 0.7
    d.rectangle([cx - w / 2, bottom - h, cx + w / 2, bottom], fill=col)
    d.rectangle([cx - 18, bottom - h, cx + 18, bottom], fill=(255, 255, 255))
    ly = bottom - h - 2200 * lid_up
    ang = 0
    d.rectangle([cx - w / 2 - 14, ly - 50, cx + w / 2 + 14, ly], fill=tuple(max(0, c - 30) for c in col))
    d.rectangle([cx - 18, ly - 50, cx + 18, ly], fill=(255, 255, 255))
    d.ellipse([cx - 60, ly - 100, cx - 4, ly - 44], outline=(255, 255, 255), width=12)
    d.ellipse([cx + 4, ly - 100, cx + 60, ly - 44], outline=(255, 255, 255), width=12)


def scene3(t):
    """4.8-7.6 gift-box roll call: lids pop on the beat, heroes spring out."""
    fr = world(1.0, t)
    overlay(fr, [0, 0, W, H], (20, 20, 70, 70))
    snow(fr, t, 0.6)
    if t >= 4.85:
        put_text(fr, "UNBOX THE JOY, GO!", W / 2, 300, 92, scale=pop(t, 4.85) or 0, fill=(255, 215, 60))
    starts = [bt(8), bt(9), bt(10)]  # 5.49, 6.18, 6.86
    xs = [200, 540, 880]
    for i, (a, b, name, col, key) in enumerate(ROLL):
        t0 = starts[i]
        cx = xs[i]
        lid = ease_out((t - t0) / 0.25) if t >= t0 else 0.0
        if t >= t0:
            rise = 1 - ease_out((t - t0) / 0.3)
            fname = a if int((t - t0) / (B / 2)) % 2 == 0 else b
            bounce = 10 * abs(math.sin((t - t0) * math.pi / (B / 2)))
            put(fr, S(fname, 600 * HS[key]), cx, 1560 + 360 * rise - bounce)
        gift(fr, cx, 1760, 300, col, lid)
        if t >= t0 + 0.05:
            put_text(fr, name, cx, 1840, 64, scale=pop(t, t0 + 0.05) or 0)
    return fr


def scene4(t):
    """7.6-10.4 Gavel leaps and punches the Flying No-Bot: the star comes back."""
    fr = BG_DARK.copy()
    hit = bt(13)  # 8.92
    u = t - 7.6
    if t < hit:
        nx = 1150 - 320 * u
        ny = 760 + 25 * math.sin(t * 4)
        put(fr, flipS("air-nobots-bsb-1", 340), nx, ny)
        star_shape(ImageDraw.Draw(fr), nx - 40, ny - 60, 62, (255, 215, 40))
    else:
        v = t - hit
        put(fr, flipS("air-nobots-bsb-1", 300), 640 + 700 * v, 760 - 800 * v + 600 * v * v, angle=v * 500)
        # star arcs back to the tree top
        f = ease_in_out(v / 0.9)
        sx = 600 + (820 - 600) * f
        sy = 700 - 300 * math.sin(f * math.pi) + (690 - 700) * f
        star_shape(ImageDraw.Draw(fr), sx, sy, 62 + 8 * f, (255, 215, 40), rot=-math.pi / 2 + v * 8 * (1 - f))
    if t < hit - 0.25:
        f = ease_out((t - 7.6) / (hit - 0.25 - 7.6))
        put(fr, S("run-gavel-bsb-1" if False else "dance-gavel-bsb-2", 520), -200 + 520 * f, 1700)
    elif t < hit + 0.6:
        f = ease_out((t - (hit - 0.25)) / 0.25)
        put(fr, S("atk-gavel-bsb-1", 560), 360 + 60 * f, 1700 - 760 * f)
    else:
        v = t - hit - 0.6
        put(fr, S("air-gavel-bsb-2", 540), 420, 940 + 700 * ease_in_out(min(v / 0.5, 1)))
    if hit <= t < hit + 0.45:
        k = ease_out((t - hit) / 0.15)
        burst(fr, 640, 680, 200 * k, rot=t * 2)
        put_text(fr, "POW!", 640, 680, 110, scale=k)
    if t >= hit + 0.3:
        put_text(fr, "GOT THE STAR!", W / 2, 330, 104, scale=pop(t, hit + 0.3) or 0, fill=(255, 215, 60))
    if 7.65 <= t < hit:
        put_text(fr, "HANDS OFF THE STAR!", W / 2, 330, 88, scale=pop(t, 7.65) or 0)
    snow(fr, t, 0.6)
    return fr


def scene5(t):
    """10.4-13.0 a No-Bot Brute guards the packed boxes; Buster's kick bursts them; Vylex tantrum."""
    fr = BG_DARK_STAR.copy()
    hit = bt(17)  # 11.67
    if t < hit:
        for i, bx in enumerate((640, 900)):
            put_box(fr, bx, GROUND + 330 - 230 * 0, label="PACKED")
        put_box(fr, 770, GROUND + 330 - 230, label="PACKED")
        put(fr, S("sp-brute-bsb-1", 640), 760, GROUND + 120 - 8 * abs(math.sin(t * 8)))
    else:
        v = t - hit
        put(fr, S("base-brute-bsb-0", 560), 760 + 900 * v, GROUND + 120 - 1400 * v + 1300 * v * v, angle=-v * 480)
        for i, (bx, by) in enumerate(((640, GROUND + 330), (900, GROUND + 330), (770, GROUND + 100))):
            put_box(fr, bx + (i - 1) * 500 * v, by - 700 * v + 1200 * v * v, label="PACKED", lid=min(1, v * 6), angle=(i - 1) * v * 200)
        spill(fr, 770, 1500, v, spread=700)
    if t < hit - 0.2:
        f = ease_in_out((t - 10.4) / (hit - 0.2 - 10.4))
        put(fr, S("run-buster-bsb-1", 560), -220 + 560 * f, GROUND + 330)
    else:
        put(fr, S("atk-buster-bsb-2", 600), 370, GROUND + 330)
    if hit <= t < hit + 0.5:
        k = ease_out((t - hit) / 0.15)
        burst(fr, 640, 1420, 260 * k, rot=t * 2)
        put_text(fr, "KA-BOOM!", 640, 1420, 110, scale=k)
    if 10.45 <= t < hit:
        put_text(fr, "OPEN IT BACK UP!", W / 2, 330, 96, scale=pop(t, 10.45) or 0)
    if t >= 12.05:
        f = ease_out((t - 12.05) / 0.2)
        cx, cy, r = 780, 560, int(220 * f)
        if r > 10:
            ins = Image.new("RGBA", (2 * r, 2 * r))
            rays(ins, t, (60, 10, 60), (120, 20, 110), cx=r, cy=r)
            put(ins, S("tantrum-vylex-bsb-1", min(int(2.3 * r), 1000)), r, int(2.3 * r))
            m = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
            ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m)), "L"))
            ImageDraw.Draw(fr).ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(255, 255, 255))
            fr.alpha_composite(ins, (cx - r, cy - r))
            put_text(fr, "CURSES!", cx, cy + r + 66, 80, scale=pop(t, 12.15) or 0, fill=(255, 120, 220))
    snow(fr, t, 0.6)
    return fr


def scene6(t):
    """13.0-18.0 lights snap back on, heroes dance on the beat; lesson + Luke 2:20."""
    on = bt(19)  # 13.04
    fr = world(1.0 if t >= on else 0.0, t)
    if t >= on:
        g = max(0.0, 1 - (t - on) / 0.5)
        if g > 0:
            overlay(fr, [0, 0, W, H], (255, 240, 180, int(120 * g)))
    k = int(t / (B / 2))
    bounce = 14 * abs(math.sin(t * math.pi / (B / 2)))
    put(fr, S("dance-ratchet-bsb-0" if k % 2 else "atk-ratchet-bsb-0", 470 * HS["ratchet"]), 190, 1880 - bounce)
    put(fr, S("dance-gavel-bsb-0" if k % 2 else "dance-gavel-bsb-2", 470 * HS["gavel"]), 540, 1880 - bounce)
    put(fr, S("dance-buster-bsb-0" if k % 2 else "dance-buster-bsb-2", 470 * HS["buster"]), 890, 1880 - bounce)
    if on <= t < on + 0.4:
        put_text(fr, "CLICK!", 820, 560, 84, scale=ease_out((t - on) / 0.12), fill=(255, 255, 255))
    if t >= 13.25:
        put_text(fr, "CHRISTMAS JOY", W / 2, 260, 100, scale=pop(t, 13.25) or 0)
        put_text(fr, "KEEPS GOING!", W / 2, 385, 104, scale=pop(t, 13.4) or 0, fill=(255, 215, 60))
    if t >= 14.9:
        op = ease_out((t - 14.9) / 0.3)
        overlay(fr, [60, 480, W - 60, 900], (150, 20, 40, int(230 * op)), 28)
        lines = ["\u201cAnd the shepherds returned,",
                 "glorifying and praising God",
                 "for all they had heard and seen,",
                 "as it had been told them.\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 540 + i * 70, 56, opacity=op, sw=0, font=BG_FONT)
        put_text(fr, "LUKE 2:20 (ESV)", W / 2, 845, 52, opacity=op, fill=(255, 215, 60), sw=0, font=BG_FONT)
    snow(fr, t, 0.5)
    return fr


LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((820, int(LOGO_IM.height * 820 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")


def endcard(t):
    fr = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(fr)
    for i in range(H):
        f = i / H
        d.line([(0, i), (W, i)], fill=(int(120 + 40 * f), int(15 + 10 * f), int(35 + 20 * f)))
    for i in range(16):
        px = 40 + i * 68
        d.ellipse([px - 14, 140 + 16 * math.sin(i), px + 14, 176 + 16 * math.sin(i)], fill=LIGHT[(i + int(t * 5)) % 5])
    snow(fr, t, 0.5)
    s = ease_out((t - 18.0) / 0.25)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(720 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1180, 100, scale=pop(t, 18.15) or 0, fill=(255, 215, 60))
    put_text(fr, "www.theboomsquad.com", W / 2, 1310, 64, scale=pop(t, 18.3) or 0)
    return fr


FLASHES = [bt(1), bt(13), bt(17), bt(19)]
SHAKES = [(bt(1), 22), (bt(13), 14), (bt(17), 26)]
ZOOM_AT = bt(1) + 0.3  # punch-in at ~0.99 s


def raw(t):
    if t < 2.4:
        return scene1(t)
    if t < 4.8:
        return scene2(t)
    if t < 7.6:
        return scene3(t)
    if t < 10.4:
        return scene4(t)
    if t < 13.0:
        return scene5(t)
    if t < 18.0:
        return scene6(t)
    return endcard(t)


FRAME0 = None
def frame(i):
    t = i / FPS
    fr = raw(t)
    z = 1.0
    if ZOOM_AT <= t < 2.4:
        z = 1.0 + 0.14 * ease_out((t - ZOOM_AT) / 0.2)
    if z != 1.0:
        nw, nh = int(W * z), int(H * z)
        big = fr.resize((nw, nh), Image.BILINEAR)
        ox, oy = (nw - W) // 2, int((nh - H) * 0.55)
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
