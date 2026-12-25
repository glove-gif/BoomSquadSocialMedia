#!/usr/bin/env python3
"""Boom Squad hero reel 2026-12-25: "Signpost Scramble" (post Wed 2027-01-06, Epiphany, last day of the Christmas season).
In-session PIL engine. Art loaded ONLY through sprite_layer (no engine strokes, no glow on sprites).
Song: Hark! The Herald Angels Sing (Christmas Classics Vol. 1) from 44.506 s, ~99.4 BPM, beat 0.6037 s
(window "Hail the heaven-born Prince of Peace ... Light and life to all He brings ... Joyful, all ye nations, rise").
Lesson: when the way is confusing, follow Jesus, the Light of the World (John 8:12)."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
B = 0.6037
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
    d = ImageDraw.Draw(frame)
    for col, rr in ((inner, r), (color, r * 0.78)):
        pts = []
        for i in range(n * 2):
            a = rot + i * math.pi / n
            rad = rr if i % 2 == 0 else rr * 0.55
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        d.polygon(pts, fill=col)

# ---------------------------------------------------------------- snowy crossroads at dusk
rng = random.Random(106)
STARS = [(rng.randint(0, W), rng.randint(0, 900), rng.random()) for _ in range(120)]
SNOW = [(rng.random() * W, rng.random() * H, 2 + rng.random() * 4, 30 + rng.random() * 60) for _ in range(110)]
HOR = 1080   # horizon line

def town_bg(glow=0.0):
    a = np.zeros((H, W, 4), np.uint8)
    yy = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([18, 16, 70]), np.array([150, 70, 120])
    gtop, gbot = np.array([40, 50, 130]), np.array([255, 190, 110])
    tc = top + (gtop - top) * glow
    bc = bot + (gbot - bot) * glow
    a[..., :3] = np.clip(tc + (bc - tc) * np.clip(yy[..., None] / 0.6, 0, 1) ** 1.2, 0, 255).astype(np.uint8)
    a[..., 3] = 255
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    for sx, sy, s in STARS:
        r = 1.2 + s * 2.0
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 235))
    # far village rooftops with warm windows
    xs = 0
    rr = random.Random(7)
    while xs < W:
        w = rr.randint(70, 130); h = rr.randint(70, 150)
        d.rectangle([xs, HOR - h, xs + w, HOR + 4], fill=(40, 30, 80))
        d.polygon([(xs - 8, HOR - h), (xs + w / 2, HOR - h - 50), (xs + w + 8, HOR - h)], fill=(232, 236, 250))
        for wy in range(HOR - h + 22, HOR - 10, 44):
            d.rectangle([xs + w * 0.35, wy, xs + w * 0.35 + 18, wy + 18], fill=(255, 205, 110))
        xs += w + rr.randint(10, 40)
    # snowy ground
    d.rectangle([0, HOR, W, H], fill=(214, 224, 246))
    # three roads from the bottom to the horizon (left, middle, right)
    for (x0, x1) in ((-500, 380), (330, 750), (700, 1580)):
        pass
    d.polygon([(250, H), (830, H), (600, HOR), (480, HOR)], fill=(150, 160, 196))
    d.polygon([(0, 1500), (0, 1700), (470, HOR + 10), (440, HOR)], fill=(170, 178, 210))
    d.polygon([(W, 1500), (W, 1700), (610, HOR + 10), (640, HOR)], fill=(170, 178, 210))
    # snow drifts
    d.ellipse([-160, 1650, 420, 2050], fill=(236, 242, 255))
    d.ellipse([700, 1680, 1300, 2080], fill=(236, 242, 255))
    return im

BG = town_bg(0.0)
BG_GLOW = town_bg(1.0)

def snowfall(frame, t, op=1.0):
    d = ImageDraw.Draw(frame, "RGBA")
    for (x, y, r, sp) in SNOW:
        yy = (y + sp * t * 3) % H
        xx = (x + 30 * math.sin(t * 1.3 + y)) % W
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, int(200 * op)))

def big_star(frame, t, cx=540, cy=330, s=1.0, rays=0.0, beam=0.0, beam_to=(540, 1900)):
    d = ImageDraw.Draw(frame, "RGBA")
    if beam > 0:
        bx, by = beam_to
        d.polygon([(cx - 30, cy), (cx + 30, cy), (bx + 300, by), (bx - 300, by)], fill=(255, 232, 140, int(80 * beam)))
        d.polygon([(cx - 12, cy), (cx + 12, cy), (bx + 150, by), (bx - 150, by)], fill=(255, 245, 190, int(90 * beam)))
    if rays > 0:
        for i in range(16):
            a0 = t * 0.25 + i * math.pi / 8
            a1 = a0 + math.pi / 18
            d.polygon([(cx, cy), (cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0)),
                       (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=(255, 236, 160, int(55 * rays)))
    tw = 1 + 0.06 * math.sin(t * 7)
    for rr, col in ((90, (255, 240, 170, 40)), (58, (255, 245, 200, 70))):
        r = rr * s * tw
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    pts = []
    for i in range(16):
        a = -math.pi / 2 + i * math.pi / 8
        rr = (110 if i % 4 == 0 else (60 if i % 2 == 0 else 22)) * s * tw
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=(255, 250, 220))

# ---------------------------------------------------------------- signpost prop (drawn here, not a sprite)
_sign = {}
def sign_board(label, w=330, h=104, point=1, color=(196, 120, 56), tcol=(255, 255, 255)):
    k = (label, w, h, point, color, tcol)
    if k not in _sign:
        im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        o = 10
        tip = 46
        if point > 0:
            pts = [(o, o), (o + w - tip, o), (o + w, o + h / 2), (o + w - tip, o + h), (o, o + h)]
        else:
            pts = [(o + tip, o), (o + w, o), (o + w, o + h), (o + tip, o + h), (o, o + h / 2)]
        d.polygon(pts, fill=(20, 14, 10))
        inner = [(x + (6 if x < o + w / 2 else -6), y + (6 if y < o + h / 2 else (-6 if y > o + h / 2 else 0))) for x, y in pts]
        d.polygon(inner, fill=color)
        d.line([(o + 20, o + 30), (o + w - 70, o + 30)], fill=tuple(min(255, c + 30) for c in color), width=4)
        ti = text_img(label, 54, fill=tcol, sw=5)
        cx = o + w / 2 + (-16 if point > 0 else 16)
        im.alpha_composite(ti, (int(cx - ti.width / 2), int(o + h / 2 - ti.height / 2)))
        _sign[k] = im
    return _sign[k]

def signpost(frame, x, bottom, boards, post_h=520):
    """boards = [(label, point, angle, color), ...] from the top."""
    d = ImageDraw.Draw(frame)
    d.rectangle([x - 20, bottom - post_h, x + 20, bottom], fill=(20, 14, 10))
    d.rectangle([x - 13, bottom - post_h + 6, x + 13, bottom - 4], fill=(122, 78, 40))
    d.ellipse([x - 80, bottom - 30, x + 80, bottom + 26], fill=(236, 242, 255))
    for i, (label, point, ang, col) in enumerate(boards):
        im = sign_board(label, point=point, color=col)
        if ang:
            im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
        cy = bottom - post_h + 70 + i * 135
        cx = x + (130 if point > 0 else -130)
        frame.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

WOOD = (196, 120, 56)
RED = (200, 50, 60)
GOLD = (236, 170, 30)

# ---------------------------------------------------------------- hook banner
def hook_banner(frame, t):
    if t > 2.5:
        return
    op = 1.0 if t < 2.25 else max(0, 1 - (t - 2.25) / 0.25)
    d = ImageDraw.Draw(frame, "RGBA")
    y0, y1 = 226, 520
    d.rounded_rectangle([60, y0, W - 60, y1], radius=36, fill=(120, 20, 40, int(235 * op)))
    d.rounded_rectangle([60, y0, W - 60, y1], radius=36, outline=(255, 214, 60, int(255 * op)), width=8)
    put_text(frame, "VYLEX FLIPPED", W / 2, y0 + 86, 96, opacity=op)
    put_text(frame, "ALL THE SIGNS!", W / 2, y0 + 210, 112, fill=(255, 220, 60), opacity=op)

# ---------------------------------------------------------------- scenes
HIT1 = bt(1.5)      # 0.906 Buster's flying kick
def scene1(t):
    """0-2.1 cold open: a No-Bot Brute is spinning the town signpost; Buster's flying kick WHAM at 0.91 s."""
    fr = BG.copy()
    big_star(fr, t, cx=880, cy=640, s=0.7)
    spin = t * 900 if t < HIT1 else 900 * HIT1 + 260 * (t - HIT1)
    signpost(fr, 640, 1500, [("TOWN", 1, spin % 360, WOOD), ("PARTY", -1, (-spin * 1.3) % 360, WOOD), ("THIS WAY", 1, (spin * 0.7 + 40) % 360, RED)], post_h=560)
    if t < HIT1:
        put(fr, flipS("run-brute-1", 560), 800 - 60 * t, 1720 - 14 * abs(math.sin(t * 14)))
    else:
        u = t - HIT1
        bx, by = 760 + 1100 * u, 1720 - 1500 * u + 1300 * u * u
        if bx < W + 400:
            put(fr, flipS("hit-brute-2", 430), bx, by, angle=-u * 520)
    if t < HIT1 - 0.08:
        f = ease_out(t / (HIT1 - 0.08))
        put(fr, S("run-buster-1", 520), 190 + 250 * f, 1760 - 220 * math.sin(f * math.pi))
    elif t < HIT1 + bt(2):
        put(fr, S("atk-buster-3", 540), 470, 1760)
    else:
        put(fr, S("base-buster-0", 500), 470 - 30 * (t - HIT1 - bt(2)), 1760)
    if HIT1 <= t < HIT1 + 0.6:
        k = ease_out((t - HIT1) / 0.18)
        burst(fr, 700, 1380, 220 * k, rot=t * 3)
        put_text(fr, "WHAM!", 700, 1380, 124, scale=k)
    snowfall(fr, t)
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

S2, S3, S4, S5, S6, S7 = 2.1, 4.23, 7.25, 10.26, 12.68, 18.0
def scene2(t):
    """2.1-4.23 Vylex schemes; Flying No-Bots carry off the real signs."""
    fr = Image.new("RGBA", (W, H))
    rays(fr, t, (70, 10, 90), (120, 30, 140), cy=1150)
    u = t - S2
    swap = bt(5)  # 3.02
    vy = 1800 + 50 * (1 - ease_out(u / 0.3))
    name = "scheme-vylex-1" if t < swap else "taunt-vylex-2"
    put(fr, S(name, 760), 540, vy)
    for j, (y0, d0, lab) in enumerate(((900, 0.0, "TOWN"), (1120, 0.3, "PARTY"))):
        if t > 2.3 + d0:
            v = t - 2.3 - d0
            x = -260 + 900 * v
            y = y0 - 120 * v
            im = sign_board(lab, point=1).rotate(-12 + 10 * math.sin(t * 6), resample=Image.BICUBIC, expand=True)
            fr.alpha_composite(im, (int(x - im.width / 2), int(y + 40)))
            put(fr, S("base-drone-0", 250), x, y + 60, angle=-10)
    if t >= 2.2:
        put_text(fr, "SCRAMBLE THE SIGNS!", W / 2, 330, 96, scale=pop(t, 2.2))
    if t >= swap + 0.1:
        put_text(fr, "NOBODY WILL FIND THE WAY!", W / 2, 470, 72, scale=pop(t, swap + 0.1), fill=(255, 140, 230))
    return fr

def scene3(t):
    """4.23-7.25 the crossroads: every sign points a different way; Scout and BeBot arrive; the star lights the true road."""
    lit = ease_out((t - bt(9.5)) / 0.6)  # 5.73 the beam lands ("Light and life to all He brings")
    fr = Image.blend(BG, BG_GLOW, 0.35 * lit) if lit > 0 else BG.copy()
    big_star(fr, t, cx=540, cy=360, s=0.8 + 0.3 * lit, beam=lit, beam_to=(540, 1950))
    wob = 6 * math.sin(t * 9)
    signpost(fr, 540, 1420, [("THIS WAY?", -1, 18 + wob, RED), ("THAT WAY?", 1, -22 - wob, RED), ("NO WAY!", -1, 8 + wob, RED)], post_h=560)
    a = S3 + 0.1
    f = ease_out((t - a) / 0.5)
    k = int((t - S3) / B)
    sc = "run-scout-1" if f < 1 else ("base-scout-0" if t < bt(9.5) else "atk-scout-2")
    put(fr, S(sc, 460), -200 + 420 * f, 1860)
    g = ease_out((t - a - 0.25) / 0.5)
    bb = "run-bebot-1" if g < 1 else ("base-bebot-0" if k % 2 else "dance-bebot-1")
    put(fr, flipS(bb, 470), 1280 - 420 * g, 1860 - (10 * abs(math.sin((t - S3) * math.pi / B)) if g >= 1 else 0))
    if bt(7.3) <= t < bt(9.5):
        put_text(fr, "WHICH WAY?!", W / 2, 640, 110, scale=pop(t, bt(7.3)), fill=(255, 255, 255))
    if t >= bt(9.5) + 0.1:
        put_text(fr, "FOLLOW THE LIGHT!", W / 2, 640, 104, scale=pop(t, bt(9.5) + 0.1), fill=(255, 220, 60))
    snowfall(fr, t, 0.7)
    return fr

def scene4(t):
    """7.25-10.26 Flying No-Bots dive at the lit road; BeBot's punch BONK; Buster's kick knocks the fake sign down CRACK."""
    fr = Image.blend(BG, BG_GLOW, 0.35)
    big_star(fr, t, cx=540, cy=360, s=1.1, beam=1.0, beam_to=(540, 1950))
    hit1 = bt(14)    # 8.45
    hit2 = bt(16)    # 9.66
    # fake sign on the left falls on hit2
    ang = 0 if t < hit2 else min(80, (t - hit2) * 400)
    signpost_x = 230
    if t < hit2 + 0.25:
        tmp = Image.new("RGBA", (W, H))
        signpost(tmp, signpost_x, 1560, [("TRAP", 1, -10, RED), ("WAY", -1, 14, RED)], post_h=480)
        if ang:
            tmp = tmp.rotate(ang, center=(signpost_x, 1560), resample=Image.BICUBIC)
        fr.alpha_composite(tmp)
    # drones
    if t < hit1:
        f = (t - S4) / (hit1 - S4)
        dx, dy = 1150 - 380 * f, 600 + 420 * f
        put(fr, flipS("base-drone-0", 270), dx, dy, angle=12)
        put(fr, flipS("base-drone-0", 210), dx + 230, dy - 220, angle=12)
    else:
        v = t - hit1
        put(fr, flipS("hit-drone-1", 270), 790 + 900 * v, 1020 - 900 * v, angle=v * 600)
        put(fr, flipS("hit-drone-1", 210), 1010 + 1000 * v, 800 - 700 * v, angle=-v * 500)
    # BeBot
    if t < hit1 - 0.12:
        put(fr, flipS("base-bebot-0", 470), 880, 1860)
    elif t < hit1 + 0.6:
        put(fr, flipS("atk-bebot-2", 480), 850, 1840 - 140 * math.sin(min(1, (t - hit1 + 0.12) / 0.6) * math.pi))
    else:
        k = int((t - hit1) / B)
        put(fr, flipS("dance-bebot-1" if k % 2 else "dance-bebot-3", 480), 880, 1860 - 10 * abs(math.sin(t * math.pi / B)))
    if hit1 <= t < hit1 + 0.5:
        k = ease_out((t - hit1) / 0.15)
        burst(fr, 790, 1000, 190 * k, rot=t * 2)
        put_text(fr, "BONK!", 790, 1000, 110, scale=k)
    # Buster
    if t < hit2 - 0.3:
        f = ease_out((t - S4 - 0.2) / 0.6)
        put(fr, S("run-buster-1" if f < 1 else "base-buster-0", 500), -220 + 560 * f, 1880)
    elif t < hit2 + bt(1.5):
        put(fr, S("atk-buster-3", 520), 380, 1880)
    else:
        put(fr, S("base-buster-0", 500), 400, 1880)
    if hit2 <= t < hit2 + 0.5:
        k = ease_out((t - hit2) / 0.15)
        burst(fr, 270, 1180, 180 * k, rot=t * 2, color=(255, 240, 120))
        put_text(fr, "CRACK!", 270, 1180, 104, scale=k)
    # Scout in the middle of the lit road
    put(fr, S("base-scout-0", 450), 610, 1740)
    if t >= hit2 + 0.2:
        put_text(fr, "NO MORE TRICKS!", W / 2, 640, 100, scale=pop(t, hit2 + 0.2), fill=(255, 230, 90))
    snowfall(fr, t, 0.7)
    return fr

def scene5(t):
    """10.26-12.68 the Brute stomps back onto the lit road; all three charge: KA-BOOM; Vylex tantrum."""
    fr = Image.blend(BG, BG_GLOW, 0.35)
    big_star(fr, t, cx=540, cy=360, s=1.1, beam=1.0, beam_to=(540, 1950))
    smash = bt(19)  # 11.47
    if t < smash:
        f = (t - S5) / (smash - S5)
        bx = 1260 - 380 * ease_in_out(f)
        put(fr, flipS("run-brute-1", 600), bx, 1800 - 16 * abs(math.sin(t * 10)))
        if t >= S5 + 0.1:
            put_text(fr, "UH-OH! A BRUTE!", W / 2, 420, 100, scale=pop(t, S5 + 0.1), fill=(255, 140, 230))
    else:
        v = t - smash
        bx, by = 900 + 1000 * v, 1800 - 1600 * v + 1200 * v * v
        if bx < W + 400:
            put(fr, flipS("hit-brute-2", 450), bx, by, angle=-v * 500)
    f = ease_out((t - S5 - 0.2) / 0.9)
    off = 0 if t < smash else 40 * min(1, (t - smash) * 4)
    put(fr, S("run-bebot-1" if t < smash else "atk-bebot-2", 440), -420 + 600 * f + off, 1680)
    put(fr, S("run-scout-1" if t < smash else "atk-scout-2", 440), -300 + 690 * f + off, 1790)
    put(fr, S("run-buster-1" if t < smash else "atk-buster-1", 510), -180 + 800 * f + off, 1900)
    if smash <= t < smash + 0.5:
        k = ease_out((t - smash) / 0.15)
        burst(fr, 760, 1360, 270 * k, rot=t * 2)
        put_text(fr, "KA-BOOM!", 760, 1360, 110, scale=k)
    if t >= 11.75:
        f2 = ease_out((t - 11.75) / 0.2)
        cx, cy, r = 790, 640, int(210 * f2)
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
            put_text(fr, "CURSES!", cx, cy + r + 62, 82, scale=pop(t, 11.85), fill=(255, 120, 220))
    snowfall(fr, t, 0.6)
    return fr

def scene6(t):
    """12.68-18.0 signs fixed and pointing one way, golden sky, heroes dance on the beat; lesson + John 8:12."""
    g = ease_in_out((t - S6) / 1.0)
    fr = Image.blend(BG, BG_GLOW, 0.35 + 0.45 * g)
    big_star(fr, t, cx=540, cy=330, s=1.1 + 0.4 * g, rays=g, beam=1.0, beam_to=(540, 1950))
    signpost(fr, 830, 1330, [("TOWN", 1, 0, GOLD), ("PARTY", 1, 0, GOLD)], post_h=400)
    k = int((t - S6) / B)
    bounce = 14 * abs(math.sin((t - S6) * math.pi / B))
    put(fr, S("dance-buster-1" if k % 2 else "base-buster-0", 500), 210, 1890 - bounce)
    put(fr, S("base-scout-0" if k % 2 else "atk-scout-2", 450), 540, 1890 - bounce)
    put(fr, flipS("dance-bebot-3" if k % 2 else "dance-bebot-1", 480), 880, 1890 - bounce)
    l1, l2, l3, card = S6 + 0.2, S6 + 1.55, S6 + 2.9, S6 + 3.6
    if l1 <= t < l2:
        put_text(fr, "THE WAY IS CLEAR!", W / 2, 650, 100, scale=pop(t, l1), fill=(255, 230, 90))
    if t >= l2:
        put_text(fr, "LOST? FOLLOW JESUS!", W / 2, 620, 100, scale=pop(t, l2), fill=(255, 255, 255))
    if t >= l3:
        put_text(fr, "HE IS THE LIGHT!", W / 2, 750, 92, scale=pop(t, l3), fill=(255, 220, 60))
    if t >= card:
        op = ease_out((t - card) / 0.3)
        d = ImageDraw.Draw(fr, "RGBA")
        d.rounded_rectangle([60, 840, W - 60, 1180], radius=28, fill=(30, 20, 80, int(225 * op)))
        lines = ["\u201cI am the light of the world.",
                 "Whoever follows me will not walk",
                 "in darkness.\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 902 + i * 72, 58, opacity=op, sw=0, font=BG_FONT)
        put_text(fr, "JOHN 8:12 (ESV)", W / 2, 1132, 50, opacity=op, fill=(255, 220, 60), sw=0, font=BG_FONT)
    snowfall(fr, t, 0.5)
    return fr

LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((860, int(LOGO_IM.height * 860 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")

def endcard(t):
    fr = BG_GLOW.copy()
    d = ImageDraw.Draw(fr, "RGBA")
    d.rectangle([0, 0, W, H], fill=(40, 16, 70, 170))
    big_star(fr, t, cx=540, cy=300, s=0.8)
    s = ease_out((t - S7) / 0.25)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(760 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1110, 100, scale=pop(t, S7 + 0.15), fill=(255, 220, 60))
    put_text(fr, "www.theboomsquad.com", W / 2, 1245, 64, scale=pop(t, S7 + 0.3), fill=(255, 255, 255))
    snowfall(fr, t, 0.6)
    return fr

FLASHES = [HIT1, bt(14), bt(16), bt(19)]
SHAKES = [(HIT1, 24), (bt(14), 12), (bt(16), 14), (bt(19), 26)]

def raw(t):
    if t < S2:
        return scene1(t)
    if t < S3:
        return scene2(t)
    if t < S4:
        return scene3(t)
    if t < S5:
        return scene4(t)
    if t < S6:
        return scene5(t)
    if t < S7:
        return scene6(t)
    return endcard(t)

FRAME0 = None
def frame(i):
    t = i / FPS
    fr = raw(t).convert("RGB")
    z = 1.0
    if HIT1 + 0.05 <= t < S2:  # punch-in right after the kick (big change by 1.0 s)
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
        out = sys.argv[2]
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
