#!/usr/bin/env python3
"""Boom Squad BSB hero reel 2026-12-24: "10-Second Challenge" (post Tue 2027-01-05, Christmas season, 12th day).
Vylex bets the Squad will quit; Baboom, Gavel and BeBot must stop 10 No-Bots in 10 seconds in a snowy,
Christmas-lit training yard. Lesson: never quit doing good (Galatians 6:9). Song: Rock the Squad (Power Power Up
album, lyrics OK) from 118.73 s: air-guitar break into "Who are we? Boom Squad! Who made us? God did!
What do we do? We never quit!".
In-session PIL engine. Art = Drive "BSB Sprites" numbered frames, loaded ONLY through sprite_layer."""
import math, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
B = 0.4086  # one beat of Rock the Squad (~146.8 BPM), grid starts at 118.73 s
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


# ---------------------------------------------------------------- snowy Christmas training yard at dusk
rng = random.Random(105)
SNOW = [(rng.random() * W, rng.random() * H, rng.uniform(60, 150), rng.uniform(3, 7), rng.random() * 6.28) for _ in range(130)]
LIGHT = [(255, 70, 70), (255, 220, 60), (80, 200, 255), (120, 255, 120), (255, 140, 230)]
GROUND = 1500


def yard(t=0.0, warm=0.0):
    a = np.zeros((H, W, 4), np.uint8)
    yy = np.linspace(0, 1, H)[:, None]
    top = np.array([20, 70, 110]) * (1 - warm) + np.array([60, 40, 120]) * warm
    mid = np.array([250, 140, 90]) * (1 - warm) + np.array([255, 190, 110]) * warm
    g = np.clip(yy / 0.72, 0, 1)[..., None] ** 1.6
    a[..., :3] = np.clip(top + (mid - top) * g, 0, 255).astype(np.uint8)
    a[..., 3] = 255
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    # far snowy hills with tiny pines
    d.ellipse([-400, 1180, 700, 1700], fill=(214, 226, 244))
    d.ellipse([350, 1220, 1500, 1720], fill=(198, 212, 238))
    for px in range(30, W, 95):
        h = 90 + (px * 37) % 60
        base = 1290 + (px * 13) % 60
        d.polygon([(px - 30, base), (px, base - h), (px + 30, base)], fill=(30, 80, 70))
    # training-yard fence with Christmas string lights
    d.rectangle([0, 1300, W, 1322], fill=(120, 75, 40))
    d.rectangle([0, 1390, W, 1412], fill=(120, 75, 40))
    for px in range(20, W, 120):
        d.rectangle([px, 1270, px + 26, GROUND], fill=(140, 90, 50))
        d.rectangle([px - 4, 1262, px + 30, 1276], fill=(245, 248, 255))
    for i in range(24):
        px = 10 + i * 46
        py = 1325 + 14 * math.sin(i * 0.9)
        col = LIGHT[(i + int(t * 4)) % 5]
        d.ellipse([px - 9, py, px + 9, py + 22], fill=col)
    # wreath on the yard sign
    d.rectangle([380, 1110, 700, 1250], fill=(150, 40, 40))
    d.rectangle([400, 1130, 680, 1230], fill=(250, 236, 210))
    d.rectangle([530, 1250, 550, 1300], fill=(120, 75, 40))
    lab = text_img("TRAINING YARD", 44, fill=(170, 30, 40), stroke=(255, 255, 255), sw=4)
    im.alpha_composite(lab, (int(540 - lab.width / 2), int(1180 - lab.height / 2)))
    # snow ground
    for i in range(H - GROUND):
        f = i / (H - GROUND)
        d.line([(0, GROUND + i), (W, GROUND + i)], fill=(int(238 - 40 * f), int(244 - 34 * f), int(255 - 20 * f)))
    return im


BG = yard(0.0)


def snow(frame, t, amt=1.0, box=None):
    d = ImageDraw.Draw(frame)
    x0, y0, x1, y1 = box or (0, 0, W, H)
    for (sx, sy, sp, r, ph) in SNOW[: int(len(SNOW) * amt)]:
        y = y0 + (sy + sp * t) % (y1 - y0)
        x = x0 + (sx + 25 * math.sin(t * 1.5 + ph)) % (x1 - x0)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))


# ---------------------------------------------------------------- challenge HUD (timer + counter)
HITS = []  # (time, count) filled below
CLOCK0 = 9.6  # seconds left on frame 0; hits zero at t = 9.6


def count_at(t):
    c = 0
    for (ts, n) in HITS:
        if t >= ts:
            c = n
    return c


def hud(fr, t):
    if t >= 10.9:
        return
    op = 1.0 if t < 10.5 else max(0, 1 - (t - 10.5) / 0.4)
    stop = HITS[-1][0]
    left = max(0.0, CLOCK0 - min(t, stop))
    # timer panel (left)
    overlay(fr, [70, 120, 470, 290], (15, 20, 40, int(215 * op)), 30)
    frac = left / 10.0
    d = ImageDraw.Draw(fr)
    col = (255, 215, 60) if left > 3 else (255, 80, 70)
    d.arc([92, 138, 226, 272], -90, -90 + 360 * frac, fill=col, width=16)
    put_text(fr, f"{left:0.1f}", 345, 205, 92, opacity=op, fill=col)
    # counter panel (right)
    c = count_at(t)
    last = max([ts for ts, n in HITS if ts <= t], default=-9)
    sc = 1.0 + 0.35 * max(0.0, 1 - (t - last) / 0.25)
    overlay(fr, [610, 120, 1010, 290], (15, 20, 40, int(215 * op)), 30)
    put_text(fr, "NO-BOTS", 810, 158, 40, opacity=op, fill=(255, 140, 230), sw=4)
    put_text(fr, f"{c}/10", 810, 232, 88, scale=sc, opacity=op, fill=(255, 255, 255) if c < 10 else (120, 255, 120))


def plus_one(fr, t, t0, x, y):
    if t0 <= t < t0 + 0.55:
        u = (t - t0) / 0.55
        put_text(fr, "+1", x, y - 120 * u, 76, scale=pop(t, t0, 0.12) or 0, opacity=1 - max(0, u - 0.6) / 0.4,
                 fill=(120, 255, 120))


def hit_fx(fr, t, t0, x, y, word, r=200):
    if t0 <= t < t0 + 0.42:
        k = ease_out((t - t0) / 0.14)
        burst(fr, x, y, r * k, rot=t * 3)
        put_text(fr, word, x, y, 104, scale=k)


def knocked(fr, name, h, t, t0, x, y, dirx=1, flip=False):
    """A No-Bot flying off-screen after a hit."""
    v = t - t0
    if v < 0 or v > 1.2:
        return
    put(fr, S(name, h, flip), x + dirx * 1100 * v, y - 1300 * v + 1100 * v * v, angle=-dirx * v * 520)


# heights by nose order (STYLE-NOTES): Gavel a bit taller than Baboom; BeBot the small robot
HS = {"gavel": 1.0, "baboom": 0.94, "bebot": 0.86}


def hook_banner(fr, t):
    if t > 2.45:
        return
    op = 1.0 if t < 2.2 else max(0, 1 - (t - 2.2) / 0.25)
    y0, y1 = 330, 600
    overlay(fr, [60, y0, W - 60, y1], (20, 110, 70, int(238 * op)), 36)
    put_text(fr, "10 NO-BOTS.", W / 2, y0 + 78, 104, opacity=op)
    put_text(fr, "10 SECONDS. GO!", W / 2, y0 + 196, 104, fill=(255, 215, 60), opacity=op)


# ---------------------------------------------------------------- scenes
H1, H2 = bt(2), bt(4)       # 0.82, 1.63 Baboom
H3, H4 = bt(12), bt(14)     # 4.90, 5.72 Gavel panel
H5, H6 = bt(15), bt(16)     # 6.13, 6.54 BeBot panel
H7 = bt(17)                 # 6.95 Baboom panel
H8, H9 = bt(19), bt(20)     # 7.76, 8.17 flying No-Bots
H10 = bt(23)                # 9.40 the Brute (team-up)
HITS[:] = [(H1, 1), (H2, 2), (H3, 3), (H4, 4), (H5, 5), (H6, 6), (H7, 7), (H8, 8), (H9, 9), (H10, 10)]


def scene1(t):
    """0-2.45 cold open: No-Bots charge across the snowy yard; Baboom's flying kick takes out #1 and #2."""
    fr = BG.copy()
    # No-Bot 1 charging left
    if t < H1:
        put(fr, S("run-nobots-bsb-1", 470, flip=True), 760 - 140 * t, 1840 - 10 * abs(math.sin(t * 14)))
    knocked(fr, "run-nobots-bsb-1", 440, t, H1, 640, 1700, 1, flip=True)
    # No-Bot 2 runs in behind
    if t < H2:
        put(fr, S("run-nobots-bsb-2", 450, flip=True), 1180 - 330 * t, 1850 - 10 * abs(math.sin(t * 14 + 1)))
    knocked(fr, "run-nobots-bsb-2", 420, t, H2, 650, 1700, 1, flip=True)
    # Baboom
    if t < H1:
        f = ease_out(t / H1)
        put(fr, S("air-baboom-bsb-1", 560), 230 + 230 * f, 1620 - 40 * f)
    elif t < H2 - 0.2:
        u = t - H1
        put(fr, S("air-baboom-bsb-1", 560), 460 - 40 * min(u * 3, 1), 1590 + 230 * ease_out(u / 0.4))
    else:
        put(fr, S("atk-baboom-bsb-2", 600 * HS["baboom"]), 420, 1880)
    hit_fx(fr, t, H1, 650, 1460, "WHAM!")
    hit_fx(fr, t, H2, 690, 1500, "BAM!", 180)
    plus_one(fr, t, H1, 760, 1250)
    plus_one(fr, t, H2, 790, 1270)
    snow(fr, t, 0.6)
    hook_banner(fr, t)
    hud(fr, t)
    return fr


def scene2(t):
    """2.45-4.5 Vylex bets they'll quit; a wave of No-Bots pours in behind him."""
    fr = Image.new("RGBA", (W, H))
    rays(fr, t, (70, 10, 70), (130, 25, 120), cy=1150)
    u = t - 2.45
    for i in range(6):
        x = -200 + ((u * 420 + i * 230) % 1500)
        put(fr, S("run-nobots-bsb-1" if i % 2 else "run-nobots-bsb-2", 300), x, 1900 - 20 * abs(math.sin(u * 12 + i)))
    name = "taunt-vylex-bsb-1" if t >= bt(8) else "scheme-vylex-bsb-1"
    put(fr, S(name, 960), 540, 1830 + 60 * (1 - ease_out(u / 0.3)))
    if t >= 2.55:
        put_text(fr, "BET YOU'LL QUIT!", W / 2, 440, 104, scale=pop(t, 2.55) or 0, fill=(255, 120, 220))
    if t >= bt(8) + 0.05:
        put_text(fr, "GIVE UP, SQUAD!", W / 2, 570, 92, scale=pop(t, bt(8) + 0.05) or 0)
    hud(fr, t)
    return fr


PANELS = [  # (y0, y1, bg colour, hero)
    (330, 860, (40, 150, 210), "gavel"),
    (880, 1390, (90, 200, 120), "bebot"),
    (1410, 1890, (250, 170, 60), "baboom"),
]


def panel_bg(fr, y0, y1, col, t, i):
    d = ImageDraw.Draw(fr)
    d.rectangle([40, y0, W - 40, y1], fill=(15, 15, 15))
    d.rectangle([52, y0 + 12, W - 52, y1 - 12], fill=col)
    # speed lines
    lc = tuple(min(255, c + 40) for c in col)
    for k in range(9):
        yy = y0 + 40 + ((k * 61 + t * 900 + i * 50) % (y1 - y0 - 80))
        d.line([(60, yy), (W - 60, yy)], fill=lc, width=6)
    # snowy floor strip
    d.rectangle([52, y1 - 70, W - 52, y1 - 12], fill=(240, 246, 255))


def scene3(t):
    """4.5-7.35 three comic panels slide in on the beat: Gavel (#3,#4), BeBot (#5,#6), Baboom (#7)."""
    fr = BG.copy()
    overlay(fr, [0, 0, W, H], (10, 10, 40, 150))
    starts = [4.5, bt(13) - 0.15, bt(16) + 0.05]
    for i, (y0, y1, col, hero) in enumerate(PANELS):
        s0 = starts[i]
        if t < s0:
            continue
        off = int((1 - ease_out((t - s0) / 0.22)) * (W + 60)) * (1 if i % 2 == 0 else -1)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        panel_bg(pan, y0, y1, col, t, i)
        floor = y1 - 30
        ph = (y1 - y0) - 60
        if hero == "gavel":
            hits = (H3, H4)
            gname = "atk-gavel-bsb-1" if any(0 <= t - h < 0.35 for h in hits) else "run-gavel-bsb-1"
            put(pan, S(gname, ph * 0.92 * HS["gavel"]), 300, floor)
            for j, h in enumerate(hits):
                if t < h:
                    put(pan, S("run-nobots-bsb-2", ph * 0.72, flip=True), 760 - 260 * max(0, t - (h - 0.8)), floor)
                    break
            for h in hits:
                v = t - h
                if 0 <= v < 0.8:
                    put(pan, S("run-nobots-bsb-2", ph * 0.66, flip=True), 560 + 900 * v, floor - 900 * v + 600 * v * v, angle=-v * 500)
                hit_fx(pan, t, h, 560, y0 + (y1 - y0) * 0.45, "POW!", 150)
        elif hero == "bebot":
            hits = (H5, H6)
            bname = "air-bebot-bsb-1"
            bx = 280 + 60 * math.sin(t * 6)
            put(pan, S(bname, ph * 0.95 * HS["bebot"]), bx, floor - 20 - 25 * abs(math.sin(t * 5)))
            for h in hits:
                if t < h:
                    put(pan, S("air-nobots-bsb-1", ph * 0.6, flip=True), 760 - 200 * max(0, t - (h - 0.4)), floor - 120)
                    break
            for h in hits:
                v = t - h
                if 0 <= v < 0.8:
                    put(pan, S("air-nobots-bsb-1", ph * 0.55, flip=True), 600 + 900 * v, floor - 120 - 800 * v + 500 * v * v, angle=-v * 600)
                hit_fx(pan, t, h, 560, y0 + (y1 - y0) * 0.45, "BONK!", 150)
        else:
            h = H7
            aname = "atk-baboom-bsb-2" if 0 <= t - h < 0.4 else ("run-baboom-bsb-1" if t < h else "dance-baboom-bsb-0")
            put(pan, S(aname, ph * 0.92 * HS["baboom"]), 320, floor)
            if t < h:
                put(pan, S("run-nobots-bsb-1", ph * 0.72, flip=True), 760 - 200 * max(0, t - (h - 0.6)), floor)
            v = t - h
            if 0 <= v < 0.8:
                put(pan, S("run-nobots-bsb-1", ph * 0.66, flip=True), 580 + 900 * v, floor - 900 * v + 600 * v * v, angle=-v * 500)
            hit_fx(pan, t, h, 580, y0 + (y1 - y0) * 0.45, "KAPOW!", 150)
        lab = {"gavel": "GAVEL", "bebot": "BEBOT", "baboom": "BABOOM"}[hero]
        put_text(pan, lab, 880, y0 + 70, 58, fill=(255, 255, 255))
        fr.alpha_composite(pan, (off, 0))
    for (ts, n) in HITS[2:7]:
        plus_one(fr, t, ts, 900, {3: 600, 4: 600, 5: 1120, 6: 1120, 7: 1640}[n])
    hud(fr, t)
    return fr


def scene4(t):
    """7.35-9.6 two Flying No-Bots (#8, #9), then the No-Bot Brute: team-up KA-BOOM for #10 just in time."""
    fr = BG.copy()
    u = t - 7.35
    # Brute stomps in
    if t < H10:
        bx = 1300 - 520 * ease_out(u / 0.6)
        put(fr, S("sp-brute-bsb-1" if t > 8.6 else "base-brute-bsb-0", 820), bx, 1880 - 14 * abs(math.sin(t * 7)))
    else:
        v = t - H10
        put(fr, S("base-brute-bsb-0", 760), 780 + 900 * v, 1880 - 1500 * v + 1300 * v * v, angle=-v * 300)
    # flying No-Bots overhead
    for h, y in ((H8, 760), (H9, 940)):
        if t < h:
            put(fr, S("air-nobots-bsb-1", 300, flip=True), 1150 - 900 * max(0, (t - (h - 0.7))), y)
        else:
            knocked(fr, "air-nobots-bsb-1", 280, t, h, 500, y, -1, flip=True)
        hit_fx(fr, t, h, 500, y - 150, "ZAP!" if h == H8 else "BOP!", 160)
    plus_one(fr, t, H8, 380, 560)
    plus_one(fr, t, H9, 380, 740)
    # heroes: BeBot air, Gavel and Baboom on the ground
    put(fr, S("air-bebot-bsb-1", 420 * HS["bebot"]), 300 + 40 * math.sin(t * 5), 1100 - 20 * math.sin(t * 6))
    team = t >= H10 - 0.25
    put(fr, S("atk-gavel-bsb-1" if team else "run-gavel-bsb-1", 560 * HS["gavel"]), 200 + (120 if team else 0), 1880)
    put(fr, S("atk-baboom-bsb-0" if not team else "atk-baboom-bsb-2", 560 * HS["baboom"]), 430 + (60 if team else 0), 1880)
    if 7.4 <= t < 8.5:
        put_text(fr, "UH-OH! A BRUTE!", W / 2, 420, 96, scale=pop(t, 7.4) or 0, fill=(255, 120, 220))
    if 8.45 <= t < H10:
        put_text(fr, "DON'T QUIT!", W / 2, 420, 116, scale=pop(t, 8.45) or 0, fill=(255, 215, 60))
    hit_fx(fr, t, H10, 700, 1450, "KA-BOOM!", 280)
    snow(fr, t, 0.6)
    hud(fr, t)
    return fr


def scene5(t):
    """9.6-18.2 DONE! Heroes dance on the beat to "Who are we? Boom Squad!"; Vylex tantrum; Galatians 6:9."""
    fr = yard(t, warm=min(1.0, (t - 9.6) / 1.0))
    k = int(t / B)
    bounce = 16 * abs(math.sin(t * math.pi / B))
    put(fr, S("dance-gavel-bsb-0" if k % 2 else "dance-gavel-bsb-2", 560 * HS["gavel"]), 200, 1890 - bounce)
    put(fr, S("dance-baboom-bsb-0" if k % 2 else "dance-baboom-bsb-2", 560 * HS["baboom"]), 540, 1890 - bounce)
    put(fr, S("dance-bebot-bsb-0" if k % 2 else "dance-bebot-bsb-2", 560 * HS["bebot"]), 880, 1890 - bounce)
    # DONE stamp + time
    if t < 11.6:
        put_text(fr, "10/10! JUST IN TIME!", W / 2, 520, 86, scale=pop(t, 9.62) or 0, fill=(120, 255, 120))
    # Vylex tantrum inset
    if 9.9 <= t < 12.6:
        f = ease_out((t - 9.9) / 0.2) * (1 - ease_out((t - 12.3) / 0.3))
        cx, cy, r = 780, 820, int(200 * f)
        if r > 10:
            ins = Image.new("RGBA", (2 * r, 2 * r))
            rays(ins, t, (70, 10, 70), (130, 25, 120), cx=r, cy=r)
            put(ins, S("tantrum-vylex-bsb-1", min(int(2.3 * r), 960)), r, int(2.3 * r))
            m = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
            ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m)), "L"))
            ImageDraw.Draw(fr).ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(255, 255, 255))
            fr.alpha_composite(ins, (cx - r, cy - r))
            put_text(fr, "CURSES!", cx, cy + r + 60, 76, scale=pop(t, 10.0) or 0, fill=(255, 120, 220))
    # sung call-and-response (on the vocal)
    LY = [(9.61, 10.83, "WHO ARE WE?", (255, 255, 255)), (10.83, 12.91, "BOOM SQUAD!", (255, 215, 60)),
          (12.91, 14.11, "WHO MADE US?", (255, 255, 255)), (14.11, 16.17, "GOD DID!", (255, 215, 60)),
          (16.17, 17.21, "WHAT DO WE DO?", (255, 255, 255)), (17.21, 18.3, "WE NEVER QUIT!", (120, 255, 120))]
    for (a, b, s, col) in LY:
        if a <= t < b:
            put_text(fr, s, W / 2, 330 if t >= 10.9 else 400, 112, scale=pop(t, a) or 0, fill=col)
    # verse card
    if t >= 12.9:
        op = ease_out((t - 12.9) / 0.3)
        overlay(fr, [60, 560, W - 60, 1030], (20, 110, 70, int(235 * op)), 28)
        lines = ["\u201cAnd let us not grow weary",
                 "of doing good, for in due season",
                 "we will reap, if we do",
                 "not give up.\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 622 + i * 82, 64, opacity=op, sw=0, font=BGF)
        put_text(fr, "GALATIANS 6:9 (ESV)", W / 2, 972, 56, opacity=op, fill=(255, 215, 60), sw=0, font=BGF)
    snow(fr, t, 0.45)
    hud(fr, t)
    return fr


LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((820, int(LOGO_IM.height * 820 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")
END0 = 18.2


def endcard(t):
    fr = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(fr)
    for i in range(H):
        f = i / H
        d.line([(0, i), (W, i)], fill=(int(20 + 10 * f), int(100 + 30 * f), int(70 + 20 * f)))
    for i in range(16):
        px = 40 + i * 68
        d.ellipse([px - 14, 140 + 16 * math.sin(i), px + 14, 176 + 16 * math.sin(i)], fill=LIGHT[(i + int(t * 4)) % 5])
    snow(fr, t, 0.5)
    s = ease_out((t - END0) / 0.22)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(720 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1180, 104, scale=pop(t, END0 + 0.1) or 0, fill=(255, 215, 60))
    put_text(fr, "www.theboomsquad.com", W / 2, 1315, 66, scale=pop(t, END0 + 0.22) or 0)
    return fr


FLASHES = [H1, H2, H10]
SHAKES = [(H1, 22), (H2, 12), (H10, 28)]
ZOOM_AT = 0.95  # punch-in right after the first hit


def raw(t):
    if t < 2.45:
        return scene1(t)
    if t < 4.5:
        return scene2(t)
    if t < 7.35:
        return scene3(t)
    if t < 9.6:
        return scene4(t)
    if t < END0:
        return scene5(t)
    return endcard(t)


FRAME0 = None
def frame(i):
    t = i / FPS
    fr = raw(t)
    z = 1.0
    if ZOOM_AT <= t < 2.45:
        z = 1.0 + 0.12 * ease_out((t - ZOOM_AT) / 0.2)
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
