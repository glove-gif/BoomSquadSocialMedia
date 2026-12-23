#!/usr/bin/env python3
"""Boom Squad hero reel 2026-12-23: "Night Watch on the Hill" (post Mon 2026-12-28, Christmas season).
In-session PIL engine. Art loaded ONLY through sprite_layer (no engine strokes, no glow on sprites).
Song: Angels We Have Heard on High (Christmas Classics Vol. 1) from 84.57 s, beat 0.4091 s."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
B = 0.4091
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

def burst(frame, cx, cy, r, color=(255, 214, 40), inner=(255, 120, 20), n=14, rot=0.0):
    d = ImageDraw.Draw(frame)
    for col, rr in ((inner, r), (color, r * 0.78)):
        pts = []
        for i in range(n * 2):
            a = rot + i * math.pi / n
            rad = rr if i % 2 == 0 else rr * 0.55
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        d.polygon(pts, fill=col)

# ---------------------------------------------------------------- the hillside
rng = random.Random(28)
STARS = [(rng.randint(0, W), rng.randint(0, 1150), rng.random()) for _ in range(170)]
GROUND = 1560

def hill_bg(glow=0.0):
    a = np.zeros((H, W, 4), np.uint8)
    yy = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([8, 12, 44]), np.array([40, 52, 120])
    gtop, gbot = np.array([40, 46, 120]), np.array([230, 180, 110])
    tc = top + (gtop - top) * glow
    bc = bot + (gbot - bot) * glow
    a[..., :3] = (tc + (bc - tc) * yy[..., None] ** 1.1).astype(np.uint8)
    a[..., 3] = 255
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    for sx, sy, s in STARS:
        r = 1.4 + s * 2.2
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 235))
    # far hills + little town of Bethlehem silhouette
    d.polygon([(0, 1180), (180, 1120), (420, 1160), (640, 1100), (880, 1150), (1080, 1110), (1080, 1400), (0, 1400)], fill=(24, 30, 70))
    for (x, w, h) in ((610, 60, 50), (668, 44, 70), (716, 70, 44), (790, 40, 60), (836, 56, 38)):
        d.rectangle([x, 1110 - h, x + w, 1112], fill=(18, 22, 54))
        d.rectangle([x + w * 0.4, 1110 - h + 14, x + w * 0.4 + 10, 1110 - h + 26], fill=(255, 210, 120))
    # near hill (grass)
    d.ellipse([-500, 1280, 1700, 2600], fill=(24, 78, 52))
    d.ellipse([-300, 1330, 1500, 2700], fill=(34, 98, 62))
    for i in range(60):
        gx = rng.randint(0, W); gy = rng.randint(1400, H)
        d.line([(gx, gy), (gx + 6, gy - 22)], fill=(52, 128, 76), width=4)
    return im

BG = hill_bg(0.0)
BG_GLOW = hill_bg(1.0)

def big_star(frame, t, cx=860, cy=300, s=1.0, rays=0.0):
    d = ImageDraw.Draw(frame, "RGBA")
    if rays > 0:
        for i in range(16):
            a0 = t * 0.25 + i * math.pi / 8
            a1 = a0 + math.pi / 18
            d.polygon([(cx, cy), (cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0)),
                       (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=(255, 236, 160, int(60 * rays)))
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

# ---------------------------------------------------------------- sheep prop (drawn here, not a sprite)
def sheep_img(size, blink=False, flip=False, scared=False):
    s = size
    im = Image.new("RGBA", (int(s * 1.6), int(s * 1.25)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = (15, 15, 15)
    ox, oy = s * 0.2, s * 0.12
    # legs
    for lx in (0.25, 0.42, 0.78, 0.95):
        d.rounded_rectangle([ox + s * lx - s * 0.05, oy + s * 0.62, ox + s * lx + s * 0.05, oy + s * 1.02], radius=int(s * 0.04), fill=(40, 40, 46), outline=k, width=max(2, int(s * 0.025)))
    # wool body puffs
    puffs = [(0.2, 0.45, 0.22), (0.45, 0.3, 0.25), (0.75, 0.32, 0.24), (1.0, 0.45, 0.22), (0.4, 0.62, 0.22), (0.78, 0.62, 0.22), (0.6, 0.48, 0.3)]
    lw = max(3, int(s * 0.03))
    for (px, py, pr) in puffs:
        d.ellipse([ox + s * (px - pr), oy + s * (py - pr), ox + s * (px + pr), oy + s * (py + pr)], fill=k)
    for (px, py, pr) in puffs:
        r = pr * s - lw
        d.ellipse([ox + s * px - r, oy + s * py - r, ox + s * px + r, oy + s * py + r], fill=(248, 248, 252))
    # head
    hx, hy = ox + s * 1.12, oy + s * 0.3
    d.ellipse([hx - s * 0.2, hy - s * 0.17, hx + s * 0.2, hy + s * 0.2], fill=(52, 52, 60), outline=k, width=lw)
    d.ellipse([hx - s * 0.3, hy - s * 0.1, hx - s * 0.12, hy + s * 0.0], fill=(52, 52, 60), outline=k, width=lw)  # ear
    d.ellipse([hx - s * 0.12, hy - s * 0.27, hx + s * 0.1, hy - s * 0.1], fill=(248, 248, 252), outline=k, width=lw)  # tuft
    er = s * (0.07 if scared else 0.045)
    for ex in (-0.02, 0.1):
        if blink:
            d.line([(hx + s * ex - er, hy), (hx + s * ex + er, hy)], fill=(255, 255, 255), width=3)
        else:
            d.ellipse([hx + s * ex - er, hy - er, hx + s * ex + er, hy + er], fill=(255, 255, 255))
            d.ellipse([hx + s * ex - er * 0.5, hy - er * 0.5, hx + s * ex + er * 0.5, hy + er * 0.5], fill=(15, 15, 15))
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im

_sheep = {}
def put_sheep(frame, cx, bottom, size, flip=False, scared=False, blink=False, angle=0.0):
    key = (int(size), flip, scared, blink)
    if key not in _sheep:
        _sheep[key] = sheep_img(size, blink=blink, flip=flip, scared=scared)
    im = _sheep[key]
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    frame.alpha_composite(im, (int(cx - im.width / 2), int(bottom - im.height)))

FLOCK = [(150, 1560, 150), (330, 1640, 170), (560, 1600, 160), (780, 1660, 180), (960, 1590, 150), (450, 1760, 190), (840, 1800, 190)]

# ---------------------------------------------------------------- hook banner
def hook_banner(frame, t):
    if t > 2.5:
        return
    op = 1.0 if t < 2.25 else max(0, 1 - (t - 2.25) / 0.25)
    d = ImageDraw.Draw(frame, "RGBA")
    y0, y1 = 226, 520
    d.rounded_rectangle([60, y0, W - 60, y1], radius=36, fill=(16, 40, 120, int(235 * op)))
    d.rounded_rectangle([60, y0, W - 60, y1], radius=36, outline=(255, 214, 60, int(255 * op)), width=8)
    put_text(frame, "NO-BOTS ARE STAMPEDING", W / 2, y0 + 86, 80, opacity=op)
    put_text(frame, "THE SHEEP!", W / 2, y0 + 208, 112, fill=(255, 220, 60), opacity=op)

# ---------------------------------------------------------------- scenes
def scene1(t):
    """0-2.05 cold open: a No-Bot Brute charges through the flock; Scout's flying punch WHAM on beat 2."""
    fr = BG.copy()
    big_star(fr, t)
    hit = bt(2)  # 0.818
    # sheep scatter away from the brute (already running at frame 0)
    for i, (sx, sy, ss) in enumerate(FLOCK):
        run = 1 if sx > 540 else -1
        hop = abs(math.sin(t * 9 + i)) * 40
        x = sx + run * 220 * t
        put_sheep(fr, x, sy - hop, ss, flip=(run < 0), scared=True)
    if t < hit:
        bx = 820 - 280 * (t / hit)
        put(fr, flipS("run-brute-1", 560), bx, 1700 - 20 * abs(math.sin(t * 12)))
    else:
        u = t - hit
        bx, by = 560 + 1100 * u, 1700 - 1500 * u + 1300 * u * u
        if bx < W + 400:
            put(fr, flipS("hit-brute-2", 430), bx, by, angle=-u * 520)
    if t < hit - 0.1:
        f = ease_out(t / (hit - 0.1))
        put(fr, S("run-scout-1", 500), 40 + 300 * f, 1650 - 120 * math.sin(f * math.pi))
    elif t < hit + bt(3):
        put(fr, S("atk-scout-2", 520), 400, 1660)
    else:
        u = t - hit - bt(3)
        put(fr, S("base-scout-0", 480), 400 + 40 * u, 1660)
    if hit <= t < hit + 0.55:
        k = ease_out((t - hit) / 0.18)
        burst(fr, 610, 1260, 210 * k, rot=t * 3)
        put_text(fr, "WHAM!", 610, 1260, 120, scale=k)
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

def scene2(t):
    """2.05-4.10 Vylex schemes; Flying No-Bots swoop out."""
    fr = Image.new("RGBA", (W, H))
    rays(fr, t, (70, 10, 90), (120, 30, 140), cy=1150)
    u = t - 2.05
    swap = bt(7)  # 2.86
    vy = 1780 + 50 * (1 - ease_out(u / 0.3))
    name = "scheme-vylex-1" if t < swap else "taunt-vylex-2"
    put(fr, S(name, 740), 540 if t < swap else 520, vy)
    for j, (y0, d0) in enumerate(((760, 0.0), (980, 0.25))):
        if t > 2.3 + d0:
            v = t - 2.3 - d0
            put(fr, S("base-drone-0", 250), -200 + 900 * v, y0 - 120 * v, angle=-10)
    if t >= 2.15:
        put_text(fr, "SCARE THE FLOCK!", W / 2, 330, 100, scale=pop(t, 2.15), fill=(255, 255, 255))
    if t >= bt(8):
        put_text(fr, "NO GOOD NEWS TONIGHT!", W / 2, 470, 78, scale=pop(t, bt(8)), fill=(255, 140, 230))
    return fr

ROLL = [("base-scout-0", "atk-scout-2", "SCOUT", 470),
        ("dance-baboom-1", "dance-baboom-3", "BABOOM", 500),
        ("dance-captain-0", "dance-captain-2", "BLAST CAPTAIN", 640)]

def scene3(t):
    """4.10-6.55 constellation roll call: stars connect into a ring and each hero lands in it."""
    fr = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(fr, "RGBA")
    for i in range(H):
        f = i / H
        d.line([(0, i), (W, i)], fill=(int(10 + 14 * f), int(14 + 20 * f), int(50 + 50 * f)))
    for sx, sy, s in STARS:
        r = 1.2 + s * 2
        d.ellipse([sx - r, sy * 1.6 - r, sx + r, sy * 1.6 + r], fill=(255, 255, 235))
    if t >= 4.15:
        put_text(fr, "NIGHT WATCH SQUAD!", W / 2, 230, 92, scale=pop(t, 4.15), fill=(255, 220, 60))
    starts = [bt(11), bt(13), bt(15)]  # 4.50, 5.32, 6.14
    spots = [(300, 860), (780, 1300), (320, 1830)]
    labels = [(["SCOUT"], 780, 640), (["BABOOM"], 300, 1050), (["BLAST", "CAPTAIN"], 790, 1480)]
    for i, (a, b, name, hh) in enumerate(ROLL):
        t0 = starts[i]
        if t < t0 - 0.25:
            continue
        cx, bot = spots[i]
        ccy = bot - hh * 0.5
        R = hh * 0.6
        prog = ease_out((t - (t0 - 0.25)) / 0.25)
        pts = [(cx + R * math.cos(-math.pi / 2 + j * 2 * math.pi / 8), ccy + R * math.sin(-math.pi / 2 + j * 2 * math.pi / 8)) for j in range(9)]
        nseg = int(prog * 8)
        for j in range(nseg):
            d.line([pts[j], pts[j + 1]], fill=(170, 210, 255, 200), width=5)
        for j in range(nseg + 1):
            px, py = pts[j]
            d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=(255, 250, 210))
        if t >= t0:
            s = ease_out((t - t0) / 0.2)
            fname = a if int((t - t0) / (2 * B)) % 2 == 0 else b
            bounce = 12 * abs(math.sin((t - t0) * math.pi / (2 * B)))
            put(fr, S(fname, hh), cx, bot - bounce - 160 * (1 - s), opacity=min(1, s * 1.5))
            words, lx, ly = labels[i]
            for k, wd in enumerate(words):
                put_text(fr, wd, lx, ly + k * 100, 88, scale=pop(t, t0 + 0.05 + 0.08 * k), fill=(255, 255, 255))
    return fr

def scene4(t):
    """6.55-9.40 two Flying No-Bots dive at a little lamb; Baboom's boomerang BONK; Scout guards the lamb."""
    fr = BG.copy()
    big_star(fr, t)
    put_sheep(fr, 820, 1630, 150, flip=True, scared=t < bt(20))
    throw = bt(18)  # 7.36
    hit = bt(20)    # 8.18
    lamb_x = 640
    put_sheep(fr, lamb_x, 1700, 110, flip=True, scared=t < hit)
    if t < hit:
        f = (t - 6.55) / (hit - 6.55)
        dx, dy = 1150 - 420 * f, 520 + 420 * f
        put(fr, flipS("base-drone-0", 280), dx, dy, angle=12)
        put(fr, flipS("base-drone-0", 220), dx + 250, dy - 220, angle=12)
    else:
        v = t - hit
        put(fr, flipS("hit-drone-1", 280), 730 + 900 * v, 940 - 900 * v, angle=v * 600)
        put(fr, flipS("hit-drone-1", 220), 980 + 1000 * v, 720 - 700 * v, angle=-v * 500)
    if t < throw:
        put(fr, S("atk-baboom-2", 500), 230, 1780)
    elif t < throw + 0.25:
        put(fr, S("sp-baboom-2", 520), 360, 1780)  # the boomerang in this frame is part of the art
    else:
        put(fr, S("dance-baboom-1" if t < hit + 0.4 else "dance-baboom-3", 500), 220, 1780)
    if throw + 0.25 <= t < hit:
        f = (t - throw - 0.25) / (hit - throw - 0.25)
        bx = 560 + (730 - 560) * f
        by = 1300 + (900 - 1300) * f - 140 * math.sin(f * math.pi)
        dd = ImageDraw.Draw(fr)
        a = t * 30
        L = 62
        p = [(bx + L * math.cos(a), by + L * math.sin(a)), (bx, by), (bx + L * math.cos(a + 1.9), by + L * math.sin(a + 1.9))]
        dd.line(p, fill=(150, 240, 80), width=20, joint="curve")
    if hit <= t < hit + 0.5:
        k = ease_out((t - hit) / 0.15)
        burst(fr, 760, 860, 180 * k, rot=t * 2)
        put_text(fr, "BONK!", 760, 860, 108, scale=k)
    if t >= hit + 0.1:
        f = ease_out((t - hit - 0.1) / 0.45)
        put(fr, flipS("run-scout-1" if f < 1 else "base-scout-0", 480), 1200 - 320 * f, 1780)
    if t >= hit + 0.45:
        put_text(fr, "LAMB IS SAFE!", W / 2, 420, 96, scale=pop(t, hit + 0.45), fill=(255, 230, 90))
    return fr

def scene5(t):
    """9.40-12.0 the Brute comes back; Blast Captain charges KA-BOOM; Vylex tantrum."""
    fr = BG.copy()
    big_star(fr, t)
    smash = bt(27)  # 11.05
    for (sx, sy, ss) in FLOCK[:3]:
        put_sheep(fr, sx - 40, sy, ss * 0.9, flip=True, scared=True)
    put(fr, S("base-scout-0", 470), 150, 1800)
    if t < smash:
        f = (t - 9.4) / (smash - 9.4)
        bx = 1260 - 360 * ease_in_out(f)
        put(fr, flipS("run-brute-1", 580), bx, 1790 - 16 * abs(math.sin(t * 10)))
        if t >= 9.5:
            put_text(fr, "HE'S BACK!", W / 2, 420, 100, scale=pop(t, 9.5), fill=(255, 140, 230))
    else:
        v = t - smash
        bx, by = 900 + 1000 * v, 1790 - 1600 * v + 1200 * v * v
        if bx < W + 400:
            put(fr, flipS("hit-brute-2", 440), bx, by, angle=-v * 500)
    if t < smash - 0.05:
        f = ease_out((t - 9.6) / 1.2)
        put(fr, S("run-captain-1", 640), -260 + 820 * f, 1800)
    else:
        put(fr, S("run-captain-1", 640), 600 + 60 * min(1, (t - smash) * 4), 1800, angle=-4)
    if smash <= t < smash + 0.5:
        k = ease_out((t - smash) / 0.15)
        burst(fr, 870, 1350, 270 * k, rot=t * 2)
        put_text(fr, "KA-BOOM!", 870, 1350, 108, scale=k)
    if t >= 11.35:
        f = ease_out((t - 11.35) / 0.2)
        cx, cy, r = 800, 560, int(220 * f)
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
            put_text(fr, "CURSES!", cx, cy + r + 66, 84, scale=pop(t, 11.45), fill=(255, 120, 220))
    return fr

def scene6(t):
    """12.0-18.0 the sky fills with golden light, the flock gathers, heroes dance; lesson + Luke 2:10."""
    g = ease_in_out((t - 12.0) / 1.0)
    fr = Image.blend(BG, BG_GLOW, g * 0.55) if g > 0 else BG.copy()
    big_star(fr, t, cx=540, cy=330, s=1.0 + 0.5 * g, rays=g)
    for i, (sx, sy, ss) in enumerate(FLOCK[:5]):
        hop = 10 * abs(math.sin(t * math.pi / B + i))
        put_sheep(fr, sx, 1600 - hop, ss * 0.9, flip=(i % 2 == 0), blink=(int(t * 2 + i) % 7 == 0))
    k = int(t / (2 * B))
    bounce = 14 * abs(math.sin(t * math.pi / B))
    put(fr, S("dance-baboom-1" if k % 2 else "dance-baboom-3", 470), 180, 1880 - bounce)
    put(fr, S("dance-captain-2" if k % 2 else "dance-captain-0", 610), 540, 1880 - bounce)
    put(fr, flipS("base-scout-0" if k % 2 else "atk-scout-2", 440), 900, 1880 - bounce)
    if 12.25 <= t < 13.7:
        put_text(fr, "THE FLOCK IS SAFE!", W / 2, 640, 88, scale=pop(t, 12.25), fill=(255, 230, 90))
    if t >= 13.75:
        put_text(fr, "DON'T BE AFRAID!", W / 2, 620, 104, scale=pop(t, 13.75), fill=(255, 255, 255))
    if t >= 15.0:
        put_text(fr, "GOOD NEWS FOR EVERYONE!", W / 2, 745, 78, scale=pop(t, 15.0), fill=(255, 220, 60))
    if t >= 15.9:
        op = ease_out((t - 15.9) / 0.3)
        d = ImageDraw.Draw(fr, "RGBA")
        d.rounded_rectangle([60, 830, W - 60, 1150], radius=28, fill=(14, 24, 70, int(220 * op)))
        lines = ["\u201cFear not, for behold, I bring you",
                 "good news of great joy that",
                 "will be for all the people.\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 892 + i * 70, 58, opacity=op, sw=0, font=BG_FONT)
        put_text(fr, "LUKE 2:10 (ESV)", W / 2, 1102, 50, opacity=op, fill=(255, 220, 60), sw=0, font=BG_FONT)
    return fr

LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((860, int(LOGO_IM.height * 860 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")

def endcard(t):
    fr = BG.copy()
    d = ImageDraw.Draw(fr, "RGBA")
    d.rectangle([0, 0, W, H], fill=(8, 12, 44, 150))
    big_star(fr, t, cx=540, cy=300, s=0.8)
    s = ease_out((t - 18.0) / 0.25)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(760 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1110, 100, scale=pop(t, 18.15), fill=(255, 220, 60))
    put_text(fr, "www.theboomsquad.com", W / 2, 1245, 64, scale=pop(t, 18.3), fill=(255, 255, 255))
    return fr

FLASHES = [bt(2), bt(20), bt(27)]
SHAKES = [(bt(2), 24), (bt(20), 14), (bt(27), 26)]

def raw(t):
    if t < 2.05:
        return scene1(t)
    if t < 4.10:
        return scene2(t)
    if t < 6.55:
        return scene3(t)
    if t < 9.40:
        return scene4(t)
    if t < 12.0:
        return scene5(t)
    if t < 18.0:
        return scene6(t)
    return endcard(t)

FRAME0 = None
def frame(i):
    t = i / FPS
    fr = raw(t)
    z = 1.0
    if bt(2) + 0.05 <= t < 2.05:  # punch-in right after the hit (big change by 1.0 s)
        z = 1.0 + 0.12 * ease_out((t - bt(2) - 0.05) / 0.15)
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
