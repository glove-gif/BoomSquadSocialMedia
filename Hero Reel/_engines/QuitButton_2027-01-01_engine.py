#!/usr/bin/env python3
"""Boom Squad hero reel 2027-01-01: "The Quit Button" (post Wed 2027-01-13, regular style).
In-session PIL engine. Art loaded ONLY through sprite_layer (no engine strokes, no glow passes on sprites).
Song: hero-spark-instrumental.mp3 (music/instrumentals, instrumental only) from 85.333 s, ~122 BPM (beat 0.492 s).
Voices: official ElevenLabs Boom Squad voices (Baboom, Ratchet, Gavel), 7 lines, captions on screen.
Lesson: don't quit when it gets hard; do your best with all your heart (Colossians 3:23).
Format: hero training-day obstacle course with stopwatch (clock-sweep) wipes; cobalt-to-peach sunrise stadium,
mint bleachers, red running track. Vylex's giant glowing QUIT button is the villain prop."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
B = 0.492
ART = "/tmp/r/art/"
LG = "/tmp/r/fonts/luckiest.ttf"
BG_FONT = "/tmp/r/fonts/bangers.ttf"
LOGO = "/home/claude/boomsquadsocialmedia/bsb-comic-assets/BSB00-v2/bsbv1-logo-tbs-only.png"
GROUND = 1860
HG, HB, HR, HV, HBR = 530, 500, 440, 720, 700   # Gavel > Baboom > Ratchet ; Vylex adult ; Brute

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
    if r < 2:
        return
    d = ImageDraw.Draw(frame)
    for col, rr in ((inner, r), (color, r * 0.72)):
        pts = []
        for i in range(n * 2):
            a = rot + i * math.pi / n
            rad = rr if i % 2 == 0 else rr * 0.52
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        d.polygon(pts, fill=col)

def star_pts(cx, cy, r, rot=0.0):
    pts = []
    for i in range(10):
        a = rot - math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return pts

def speed_lines(frame, y0, y1, t, op=1.0, col=(255, 255, 255)):
    d = ImageDraw.Draw(frame, "RGBA")
    rr = random.Random(int(t * 30))
    for _ in range(9):
        y = rr.uniform(y0, y1)
        x = rr.uniform(-200, 500)
        d.rounded_rectangle([x, y, x + rr.uniform(160, 380), y + 7], radius=3, fill=col + (int(150 * op),))

# ---------------------------------------------------------------- sunrise stadium (cobalt -> peach, mint, red track)
TRACK_Y = 1500
def stadium_bg():
    a = np.zeros((H, W, 4), np.uint8)
    yy = np.linspace(0, 1, H)[:, None]
    top, bot = np.array((40, 80, 200)), np.array((255, 190, 150))
    a[..., :3] = np.clip(top + (bot - top) * np.clip(yy[..., None] / 0.62, 0, 1) ** 1.1, 0, 255).astype(np.uint8)
    a[..., 3] = 255
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    d.ellipse([130, 760, 430, 1060], fill=(255, 226, 150))            # rising sun
    # floodlight towers
    for lx in (120, 960):
        d.rectangle([lx - 10, 820, lx + 10, 1260], fill=(30, 50, 110))
        d.rounded_rectangle([lx - 70, 760, lx + 70, 840], radius=12, fill=(30, 50, 110))
        for k in range(4):
            d.ellipse([lx - 58 + k * 30, 775, lx - 34 + k * 30, 799], fill=(255, 250, 215))
    # mint bleachers in 3 tiers with little pennants
    for i, (y, col) in enumerate(((1080, (120, 220, 190)), (1190, (90, 200, 170)), (1300, (60, 175, 150)))):
        d.rectangle([0, y, W, y + 110], fill=col)
        for x in range(0, W, 60):
            d.rectangle([x + 4, y + 16, x + 44, y + 30], fill=(255, 255, 255) if i % 2 else (230, 250, 240))
    rr = random.Random(3)
    for x in range(30, W, 90):
        c = [(255, 90, 90), (255, 210, 60), (70, 150, 255)][rr.randint(0, 2)]
        d.polygon([(x, 1040), (x + 50, 1040), (x + 25, 1075)], fill=c)
    d.line([(0, 1040), (W, 1040)], fill=(255, 255, 255), width=4)
    # "HERO TRAINING" banner on the bleachers
    d.rounded_rectangle([230, 1110, 850, 1180], radius=16, fill=(255, 210, 60))
    # red running track with white lanes
    d.rectangle([0, 1410, W, H], fill=(225, 75, 60))
    d.rectangle([0, 1405, W, 1420], fill=(250, 240, 230))
    for y in (1520, 1650, 1790):
        d.rectangle([0, y, W, y + 8], fill=(255, 240, 230))
    return im

STAD = stadium_bg()
ban = text_img("HERO TRAINING DAY", 52, fill=(30, 50, 110), sw=0)
STAD.alpha_composite(ban, (int(540 - ban.width / 2), int(1145 - ban.height / 2)))

def stadium(scroll=0.0):
    fr = STAD.copy()
    if scroll:
        # moving lane dashes on the track so it feels like running
        d = ImageDraw.Draw(fr)
        for y in (1580, 1720):
            off = (-scroll) % 220
            for x in range(-220, W + 220, 220):
                d.rectangle([x + off, y, x + off + 90, y + 10], fill=(255, 150, 130))
    return fr

def hurdle(fr, x, base=GROUND - 40, s=1.0):
    d = ImageDraw.Draw(fr)
    hw, hh = 190 * s, 210 * s
    d.rectangle([x - hw / 2, base - hh, x - hw / 2 + 16 * s, base], fill=(250, 250, 250))
    d.rectangle([x + hw / 2 - 16 * s, base - hh, x + hw / 2, base], fill=(250, 250, 250))
    for k in range(4):
        c = (255, 210, 50) if k % 2 == 0 else (30, 30, 40)
        d.rectangle([x - hw / 2 + k * hw / 4, base - hh, x - hw / 2 + (k + 1) * hw / 4, base - hh + 38 * s], fill=c)

# ---------------------------------------------------------------- props (fills only, no outlines)
_glow = {}
def glow_layer(r, col):
    """Soft glow on a canvas padded 3x the radius so it fades to zero on every side (Rule 6)."""
    k = (int(r), col)
    if k not in _glow:
        sz = int(r * 6)
        lay = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
        yy, xx = np.mgrid[0:sz, 0:sz]
        dd = np.hypot(xx - sz / 2, yy - sz / 2) / r
        al = np.clip(1 - dd / 2.6, 0, 1) ** 2 * 200
        arr = np.zeros((sz, sz, 4), np.uint8)
        arr[..., 0], arr[..., 1], arr[..., 2] = col
        arr[..., 3] = al.astype(np.uint8)
        _glow[k] = Image.fromarray(arr, "RGBA")
    return _glow[k]

_btn = {}
def button_layer(s, cracked=0.0):
    k = (round(s, 2), round(cracked, 1))
    if k not in _btn:
        pad = 60
        w, h = int(420 * s) + 2 * pad, int(360 * s) + 2 * pad
        lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        cx, by = w / 2, h - pad
        # pedestal
        d.rounded_rectangle([cx - 200 * s, by - 110 * s, cx + 200 * s, by], radius=int(22 * s), fill=(70, 70, 95))
        d.rounded_rectangle([cx - 180 * s, by - 100 * s, cx + 180 * s, by - 20 * s], radius=int(16 * s), fill=(110, 110, 140))
        # dome
        d.chord([cx - 160 * s, by - 330 * s, cx + 160 * s, by - 20 * s], 180, 360, fill=(215, 30, 50))
        d.chord([cx - 130 * s, by - 300 * s, cx + 100 * s, by - 90 * s], 190, 280, fill=(255, 95, 105))
        d.rectangle([cx - 165 * s, by - 178 * s, cx + 165 * s, by - 150 * s], fill=(160, 20, 40))
        q = text_img("QUIT", int(92 * s), fill=(255, 255, 255), stroke=(120, 10, 25), sw=max(2, int(6 * s)))
        lay.alpha_composite(q, (int(cx - q.width / 2), int(by - 250 * s - q.height / 2)))
        if cracked > 0:
            dl = ImageDraw.Draw(lay)
            pts = [(cx - 20 * s, by - 330 * s), (cx + 10 * s, by - 260 * s), (cx - 30 * s, by - 220 * s),
                   (cx + 25 * s, by - 170 * s)]
            dl.line(pts[:2 + int(cracked * 2)], fill=(40, 10, 20), width=max(3, int(10 * s)))
        _btn[k] = lay
    return _btn[k]

def draw_button(fr, cx, bottom, s=1.0, t=0.0, glow=1.0, cracked=0.0):
    if glow > 0:
        g = glow_layer(int(120 * s), (255, 60, 80))
        pul = 0.75 + 0.25 * math.sin(t * math.pi / B) ** 2
        place(fr, g, (cx - g.width / 2, bottom - 170 * s - g.height / 2), glow * pul)
    lay = button_layer(s, cracked)
    fr.alpha_composite(lay, (int(cx - lay.width / 2), int(bottom - lay.height + 60)))

_sign = {}
def sign_layer(text, col):
    k = (text, col)
    if k not in _sign:
        f = text_img(text, 74, fill=(255, 255, 255), stroke=(40, 15, 60), sw=6)
        w, h = f.width + 80, f.height + 60
        lay = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle([20, 20, 20 + w, 20 + h], radius=22, fill=col)
        d.rounded_rectangle([34, 34, 6 + w, 6 + h], radius=16, fill=tuple(min(255, c + 35) for c in col))
        lay.alpha_composite(f, (int(20 + w / 2 - f.width / 2), int(20 + h / 2 - f.height / 2)))
        _sign[k] = lay
    return _sign[k]

def put_sign(fr, text, col, x, y, scale=1.0, angle=0.0, opacity=1.0):
    if scale <= 0.02:
        return
    im = sign_layer(text, col)
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    place(fr, im, (x - im.width / 2, y - im.height / 2), opacity)

def shards(fr, x, y, k, col=(120, 60, 170), seed=1, n=12):
    if k >= 1 or k < 0:
        return
    d = ImageDraw.Draw(fr, "RGBA")
    rr = random.Random(seed)
    a = int(255 * (1 - k))
    for i in range(n):
        ang = rr.uniform(0, 2 * math.pi)
        sp = rr.uniform(250, 560)
        px, py = x + math.cos(ang) * sp * k, y + math.sin(ang) * sp * k + 600 * k * k
        s = rr.uniform(16, 34) * (1 - 0.5 * k)
        d.polygon([(px - s, py), (px, py - s * 0.7), (px + s, py + s * 0.2)], fill=col + (a,))

# ---------------------------------------------------------------- captions (spoken lines)
NAMECOL = {"BABOOM": (70, 190, 40), "RATCHET": (240, 120, 20), "GAVEL": (215, 165, 0)}
CAPS = [(0.15, 2.45, "BABOOM", ["LAST LAP, SQUAD!", "DON'T STOP NOW!"]),
        (5.05, 7.85, "RATCHET", ["PHEW! MAYBE I'LL", "JUST PUSH QUIT..."]),
        (7.95, 10.65, "GAVEL", ["NO WAY, RATCHET!", "HEROES DON'T QUIT!"]),
        (10.75, 12.55, "BABOOM", ["COME ON! GIVE IT", "ALL YOU'VE GOT!"]),
        (12.65, 14.75, "RATCHET", ["OKAY, OKAY!", "FULL POWER!"]),
        (14.95, 17.75, "GAVEL", ["WORK WITH ALL YOUR HEART,", "LIKE THE BIBLE SAYS!"])]
CAP_Y = 650

def captions(fr, t):
    for t0, t1, who, lines in CAPS:
        if t0 <= t < t1:
            op = min(1.0, (t - t0) / 0.12, (t1 - t) / 0.12)
            sc = 0.92 + 0.08 * ease_out((t - t0) / 0.15)
            n = len(lines)
            hgt = 70 * n + 40
            y0 = CAP_Y - hgt / 2
            d = ImageDraw.Draw(fr, "RGBA")
            d.rounded_rectangle([70, y0, W - 70, y0 + hgt], radius=30, fill=(16, 26, 70, int(225 * op)))
            tag = text_img(who, 40, fill=(255, 255, 255), stroke=NAMECOL[who], sw=0)
            tw = tag.width + 36
            d.rounded_rectangle([100, y0 - 34, 100 + tw, y0 + 18], radius=18, fill=NAMECOL[who] + (int(255 * op),))
            place(fr, tag, (118, y0 - 30), op)
            for i, s in enumerate(lines):
                put_text(fr, s, W / 2, y0 + 20 + 35 + i * 70, 58, scale=sc, opacity=op, maxw=W - 190,
                         fill=(255, 255, 255), sw=0, font=LG)

# ---------------------------------------------------------------- hook banner
def hook_banner(frame, t):
    if t > 2.6:
        return
    op = 1.0 if t < 2.35 else max(0, 1 - (t - 2.35) / 0.25)
    d = ImageDraw.Draw(frame, "RGBA")
    y0, y1 = 170, 450
    d.rounded_rectangle([60, y0, W - 60, y1], radius=36, fill=(200, 25, 50, int(240 * op)))
    put_text(frame, "VYLEX WANTS THE", W / 2, y0 + 82, 94, opacity=op)
    put_text(frame, "SQUAD TO QUIT!", W / 2, y0 + 196, 108, fill=(255, 225, 70), opacity=op)

# ---------------------------------------------------------------- timeline
S2, S3, S4, S5, S6 = bt(6), bt(10), bt(20), bt(32), bt(37)    # 2.95 4.92 9.84 15.74 18.20
HIT1 = bt(2)             # 0.984 the No-Bot Brute slams down on the track: QUIT!
SMASH1 = bt(25)          # 12.30 Ratchet smashes TOO HARD!
SMASH2 = bt(27)          # 13.28 Gavel smashes GIVE UP!
POP = bt(29)             # 14.27 Baboom KA-BOOM: Brute and the QUIT button go flying

def scene1(t):
    """0-2.95 cold open: Baboom already sprinting past hurdles; the Brute slams down ahead holding the finish."""
    fr = stadium(scroll=900 * t)
    speed_lines(fr, 1450, 1820, t)
    # hurdles rushing past
    for k in range(3):
        x = 1250 + k * 520 - 700 * t
        if -200 < x < W + 200:
            hurdle(fr, x, s=0.8)
    # the Brute: falling in from the top, SLAM at HIT1
    bx = 830
    if t < HIT1:
        f = t / HIT1
        by = 700 + (GROUND - 700) * f * f
        d = ImageDraw.Draw(fr, "RGBA")
        sw = 120 + 240 * f
        d.ellipse([bx - sw, GROUND - 24, bx + sw, GROUND + 14], fill=(60, 20, 40, int(70 + 80 * f)))
        put(fr, S("run-brute-1", HBR), bx, by, angle=-8 * (1 - f))
    else:
        u = t - HIT1
        sq = 1 - 0.08 * math.exp(-u * 10) * math.cos(u * 30)
        im = S("base-brute-0", HBR)
        im2 = im.resize((im.width, max(1, int(im.height * sq))), Image.BICUBIC) if abs(sq - 1) > 0.005 else im
        put(fr, im2, bx, GROUND)
        if u < 0.45:
            k = ease_out(u / 0.45)
            d = ImageDraw.Draw(fr, "RGBA")
            for r0 in (0, 90):
                r = 80 + 560 * k + r0
                d.arc([bx - r, GROUND - r * 0.22, bx + r, GROUND + r * 0.22], 180, 360,
                      fill=(255, 240, 200, int(220 * (1 - k))), width=14)
        if u < 0.9:
            put_text(fr, "QUIT!", 820, 1000, 170, scale=pop(t, HIT1 + 0.02), fill=(255, 70, 80), stroke=(40, 10, 20))
    # Baboom sprinting (frame swap on every beat), skids to a stop after the slam
    k = int(t / (B / 2))
    if t < HIT1 + 0.1:
        put(fr, S("run-baboom-1" if k % 2 else "run-baboom-3", HB), 250 + 60 * t, GROUND - 14 * abs(math.sin(t * math.pi / (B / 2))))
    else:
        u = t - HIT1 - 0.1
        put(fr, S("base-baboom-0", HB), 310 - 30 * math.exp(-u * 6), GROUND)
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
    """2.95-4.92 Vylex on purple rays rolls out his giant glowing QUIT button."""
    fr = Image.new("RGBA", (W, H))
    vylex_rays(fr, t, (85, 30, 110), (120, 50, 150), cx=320, cy=1300)
    u = t - S2
    e = ease_out(u / 0.3)
    put(fr, S("scheme-vylex-1" if u < bt(2) else "taunt-vylex-2", HV), 300, GROUND + 90 * (1 - e))
    sc = 1.15 * (0.2 + 0.8 * ease_out((u - 0.15) / 0.35)) if u > 0.15 else 0
    if sc > 0.05:
        draw_button(fr, 790, GROUND - 20, s=sc, t=t)
    if t >= S2 + 0.1:
        put_text(fr, "JUST QUIT!", W / 2, 300, 124, scale=pop(t, S2 + 0.1), fill=(255, 225, 70))
        put_text(fr, "IT'S TOO HARD!", W / 2, 430, 100, scale=pop(t, S2 + 0.25), fill=(255, 255, 255))
    return fr

BTN3 = (880, GROUND - 10)
def scene3(t):
    """4.92-9.84 Ratchet, worn out at the climbing wall, creeps toward the QUIT button. Gavel leaps in: no way!"""
    fr = stadium()
    d = ImageDraw.Draw(fr)
    # orange climbing wall behind, with a TOO HARD! flag at the top
    d.rectangle([80, 900, 700, 1410], fill=(255, 140, 50))
    rr = random.Random(9)
    for _ in range(26):
        x, y = rr.uniform(110, 670), rr.uniform(930, 1390)
        d.ellipse([x - 16, y - 12, x + 16, y + 12], fill=[(60, 120, 230), (255, 230, 70), (40, 180, 120)][rr.randint(0, 2)])
    put_sign(fr, "TOO HARD!", (110, 50, 160), 390, 860 + 8 * math.sin(t * 4), scale=0.95)
    u = t - S3
    GAV_T = 7.55
    # Ratchet creeps toward the button while he talks
    rx = 260 + 170 * ease_in_out((u - 0.6) / 2.2)
    if t >= GAV_T + 0.35:
        rx = 430 - 40 * ease_out((t - GAV_T - 0.35) / 0.3)
    put(fr, S("base-ratchet-0", HR), rx, GROUND - 4 * abs(math.sin(t * 2.2)))
    draw_button(fr, BTN3[0], BTN3[1], s=0.72, t=t)
    # Gavel leaps in between Ratchet and the button
    if t >= GAV_T:
        g = (t - GAV_T) / 0.4
        if g < 1:
            x = 1150 - (1150 - 660) * ease_out(g)
            y = GROUND - 420 * math.sin(min(1, g) * math.pi)
            put(fr, flipS("run-gavel-1", HG), x, y)
        else:
            v = t - GAV_T - 0.4
            put(fr, flipS("atk-gavel-1" if 8.4 <= t < 9.2 else "base-gavel-0", HG), 660,
                GROUND - 10 * math.exp(-v * 6) * abs(math.cos(v * 14)))
            if v < 0.3:
                burst(fr, 660, GROUND - 10, 160 * ease_out(v / 0.1), rot=t, inner=(255, 220, 90), color=(255, 255, 255), n=12)
        if 8.4 <= t < 9.5:
            put_text(fr, "NOPE!", 700, 1050, 130, scale=pop(t, 8.4), fill=(255, 225, 70))
    return fr

SIGNS = [("TOO HARD!", (110, 50, 160), 250, 1020, SMASH1, 11), ("GIVE UP!", (150, 40, 120), 560, 940, SMASH2, 12)]

def scene4(t):
    """9.84-15.74 the Squad powers through: Ratchet smashes TOO HARD!, Gavel smashes GIVE UP!, Baboom KA-BOOMs
    the Brute and the QUIT button off the track."""
    fr = stadium(scroll=0)
    d = ImageDraw.Draw(fr)
    # finish-line tape on the right
    d.rectangle([1040, 1000, 1052, 1860], fill=(255, 255, 255))
    u = t - S4
    # Brute + QUIT button guard the finish
    if t < POP:
        put(fr, S("base-brute-0", 560), 950, GROUND - 6 * abs(math.sin(t * math.pi / B)))
        draw_button(fr, 720, GROUND - 10, s=0.45, t=t, glow=0.9, cracked=0.0)
    else:
        v = t - POP
        put(fr, S("hit-brute-1", 500), 950 + 900 * v, GROUND - 200 - 1400 * v + 900 * v * v, angle=-260 * v)
        if v < 0.25:
            draw_button(fr, 720 + 700 * v, GROUND - 10 - 1200 * v, s=0.45, t=t, glow=0, cracked=1.0)
    # obstacle signs float in on the beat, get smashed
    for i, (txt, col, x, y, ts, seed) in enumerate(SIGNS):
        tin = S4 + 0.3 + 0.5 * i
        if t < tin:
            continue
        if t < ts:
            put_sign(fr, txt, col, x, y + 14 * math.sin(t * 5 + i), scale=pop(t, tin), angle=5 * math.sin(t * 3 + i))
        else:
            k = (t - ts) / 0.5
            shards(fr, x, y, k, col=col, seed=seed)
            if t < ts + 0.3:
                burst(fr, x, y, 190 * ease_out((t - ts) / 0.1), rot=t * 3, inner=(255, 220, 80), color=(255, 255, 255))
                put_text(fr, "SMASH!", x, y - 10, 110, scale=ease_out((t - ts) / 0.1), fill=(255, 235, 90))
    # heroes
    e = ease_out(u / 0.35)
    def jump(ts):
        if ts - 0.35 <= t < ts + 0.25:
            g = (t - ts + 0.35) / 0.6
            return 240 * math.sin(min(1, max(0, g)) * math.pi)
        return 0
    rpose = "atk-ratchet-3" if SMASH1 - 0.35 <= t < SMASH1 + 0.35 else "atk-ratchet-0" if t < SMASH1 else "base-ratchet-0"
    put(fr, S(rpose, 376), -150 + 240 * e, GROUND - jump(SMASH1))
    gpose = "atk-gavel-1" if SMASH2 - 0.3 <= t < SMASH2 + 0.4 else "base-gavel-0"
    put(fr, S(gpose, 452), -250 + 570 * e + 0.5 * jump(SMASH2), GROUND - jump(SMASH2))
    # Baboom charges from behind on his call, winds up and punches at POP
    if t < POP - 0.45:
        put(fr, S("run-baboom-1" if t < S4 + 0.9 else "base-baboom-0", 424), -300 + 820 * ease_out((t - S4 - 0.2) / 0.7), GROUND)
    elif t < POP + 0.5:
        g = ease_out((t - POP + 0.45) / 0.45)
        put(fr, S("run-baboom-3" if t < POP else "atk-baboom-1", 424), 520 + 90 * g, GROUND)
    else:
        put(fr, S("dance-baboom-0", 424), 610, GROUND - 8 * abs(math.sin((t - POP) * math.pi / B)))
    if t >= POP:
        v = t - POP
        if v < 0.6:
            k = ease_out(v / 0.15)
            burst(fr, 920, 1500, 300 * k, rot=t * 2, n=18, inner=(120, 230, 60), color=(255, 250, 170))
            put_text(fr, "KA-BOOM!", 720, 1130, 140, scale=k, fill=(255, 230, 60))
        rr = random.Random(5)
        dd = ImageDraw.Draw(fr)
        for j in range(24):
            ang = rr.uniform(0, 2 * math.pi)
            sp = rr.uniform(500, 1200)
            px = 920 + math.cos(ang) * sp * v
            py = 1500 + math.sin(ang) * sp * v - 300 * v + 900 * v * v
            if -50 < px < W + 50 and -50 < py < H + 50:
                colr = [(255, 220, 60), (120, 230, 60), (90, 170, 255)][j % 3]
                dd.polygon(star_pts(px, py, 26, rot=v * 3 + j), fill=colr)
        # Vylex tantrum inset
        if v >= 0.2:
            f2 = ease_out((v - 0.2) / 0.2)
            cx, cy, r = 860, 1020, int(150 * f2)
            if r > 10:
                ins = Image.new("RGBA", (2 * r, 2 * r))
                vylex_rays(ins, t, (85, 30, 110), (120, 50, 150), cx=r, cy=r)
                vv = S("tantrum-vylex-3", min(2 * r, 700))
                put(ins, vv, r, 2 * r + int(0.22 * r))
                m = Image.new("L", (2 * r, 2 * r), 0)
                ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
                ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m)), "L"))
                ImageDraw.Draw(fr).ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(255, 255, 255))
                fr.alpha_composite(ins, (cx - r, cy - r))
                put_text(fr, "CURSES!", cx, cy + r + 50, 70, scale=pop(t, POP + 0.35), fill=(255, 120, 220))
    if S4 + 0.1 <= t < POP:
        put_text(fr, "DON'T QUIT!", W / 2, 300, 118, scale=pop(t, S4 + 0.1), fill=(255, 225, 70))
        put_text(fr, "POWER THROUGH!", W / 2, 425, 92, scale=pop(t, S4 + 0.25))
    return fr

def scene5(t):
    """15.74-18.20 the Squad crosses the finish and dances on the beat; lesson + Colossians 3:23."""
    fr = stadium()
    k = int((t - S5) / B)
    bounce = 14 * abs(math.sin((t - S5) * math.pi / B))
    d = ImageDraw.Draw(fr)
    rr = random.Random(7)
    for j in range(16):
        x = rr.uniform(60, W - 60)
        y = (rr.uniform(0, H) + 170 * (t - S5)) % 1500 + 150
        d.polygon(star_pts(x, y, rr.uniform(14, 24), rot=t + j), fill=[(255, 220, 60), (120, 230, 60), (255, 255, 255)][j % 3])
    put(fr, S("dance-ratchet-0" if k % 2 else "dance-ratchet-3", HR), 200, GROUND - bounce)
    put(fr, S("dance-gavel-0" if k % 2 else "dance-gavel-3", HG), 540, GROUND - bounce)
    put(fr, S("dance-baboom-3" if k % 2 else "dance-baboom-0", HB), 880, GROUND - bounce)
    put_text(fr, "DO YOUR BEST!", W / 2, 320, 118, scale=pop(t, S5 + 0.05), fill=(255, 225, 60))
    card = 16.35
    if t >= card:
        op = ease_out((t - card) / 0.3)
        d2 = ImageDraw.Draw(fr, "RGBA")
        d2.rounded_rectangle([60, 800, W - 60, 1160], radius=28, fill=(16, 26, 70, int(232 * op)))
        lines = ["\u201cWhatever you do,",
                 "work heartily, as for the",
                 "Lord and not for men\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 872 + i * 76, 66, opacity=op, sw=0, font=BG_FONT)
        put_text(fr, "COLOSSIANS 3:23 (ESV)", W / 2, 1110, 50, opacity=op, fill=(255, 205, 80), sw=0, font=BG_FONT)
    return fr

LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((860, int(LOGO_IM.height * 860 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")

def endcard(t):
    fr = Image.new("RGBA", (W, H))
    vylex_rays(fr, t, (40, 80, 200), (60, 110, 225), cx=540, cy=760)
    d = ImageDraw.Draw(fr)
    rr = random.Random(3)
    for j in range(16):
        x = rr.uniform(40, W - 40)
        y = (rr.uniform(0, H) + 120 * (t - S6)) % 1400 + 100
        d.polygon(star_pts(x, y, rr.uniform(12, 22), rot=t + j), fill=[(255, 220, 60), (120, 230, 60)][j % 2])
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
    put(fr, S("dance-ratchet-3" if k % 2 else "dance-ratchet-0", 330), 200, yb - bounce)
    put(fr, S("dance-gavel-3" if k % 2 else "dance-gavel-0", 390), 540, yb - bounce)
    put(fr, S("dance-baboom-0" if k % 2 else "dance-baboom-3", 360), 880, yb - bounce)
    return fr

SCENES = [(0.0, scene1), (S2, scene2), (S3, scene3), (S4, scene4), (S5, scene5), (S6, endcard)]
WIPE = 0.26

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
        # stopwatch wipe: the new scene sweeps in clockwise from 12 o'clock behind a white stopwatch hand
        prev = SCENES[i - 1][1](t0 - 0.001)
        p = ease_in_out((t - t0) / WIPE)
        ang = -90 + 360 * p
        cx, cy = W / 2, H / 2
        m = Image.new("L", (W, H), 0)
        R = 1400
        ImageDraw.Draw(m).pieslice([cx - R, cy - R, cx + R, cy + R], -90, ang, fill=255)
        out = prev.copy()
        out.paste(fr, (0, 0), m)
        dd = ImageDraw.Draw(out)
        a = math.radians(ang)
        dd.line([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a))], fill=(255, 255, 255), width=16)
        dd.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(255, 225, 60))
        fr = out
    captions(fr, t)
    return fr

FLASHES = [HIT1, SMASH1, SMASH2, POP]
SHAKES = [(HIT1, 26), (SMASH1, 12), (SMASH2, 12), (POP, 30)]

FRAME0 = None
def frame(i):
    t = i / FPS
    fr = raw(t).convert("RGB")
    z = 1.0
    if HIT1 + 0.04 <= t < S2:       # punch-in right after the slam (big change by 1.0 s)
        z = 1.0 + 0.08 * ease_out((t - HIT1 - 0.04) / 0.15)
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
