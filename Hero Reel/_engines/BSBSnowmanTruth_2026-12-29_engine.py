#!/usr/bin/env python3
"""Boom Squad BSB hero reel 2026-12-29: "Who Smashed the Snowman?" (post Sun 2027-01-10).
Ratchet, chasing one of Vylex's Flying No-Bots, crashes right through the Squad's snowman. Vylex whispers
"Blame the No-Bot!" Gavel arrives: "Who smashed our snowman?!" Ratchet chooses the truth: "It was me. I'm sorry!"
Scout: "Thanks for telling the truth!" Vylex throws a tantrum, and the three heroes rebuild the snowman on the beat.
Lesson: tell the truth, even when it is hard (Ephesians 4:25).
Song: Squad Groove (Power Power Up album, lyrics OK) from 37.57 s (chorus "Squad groove, squad groove,
everybody move ... better together, that's the groove"). In-session PIL engine. Art = Drive "BSB Sprites"
numbered frames, loaded ONLY through sprite_layer; bubbles through speech_bubble."""
import math, sys, random, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place
from speech_bubble import Bubble, draw_bubble, grade

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
S0 = 37.57
ART = "/tmp/r/art/"
LG = "/tmp/r/fonts/luckiest.ttf"
BGF = "/tmp/r/fonts/bangers.ttf"
LOGO = "/home/claude/boomsquadsocialmedia/bsb-comic-assets/BSB00-v2/bsbv1-logo-tbs-buddies.png"
_beats = json.load(open("/home/claude/boomsquadsocialmedia/Lyric Videos/_engine/ppu/beats/03.json"))["beats"]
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
def text_img(s, size, fill=(255, 255, 255), stroke=(20, 24, 60), sw=None, font=LG):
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


def burst(frame, cx, cy, r, color=(255, 255, 255), inner=(170, 225, 255), n=14, rot=0.0):
    """complete star burst drawn on a full-frame layer (never cropped to a box)."""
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


# ---------------------------------------------------------------- snowy park, cotton-candy morning
GROUND = 1600
OY = -200  # background lift


def park():
    a = np.zeros((H, W, 4), np.uint8)
    yy = np.linspace(0, 1, H)[:, None]
    top, low = np.array([255, 170, 205]), np.array([170, 240, 222])
    g = np.clip(yy / 0.66, 0, 1)[..., None] ** 1.1
    a[..., :3] = np.clip(top + (low - top) * g, 0, 255).astype(np.uint8)
    a[..., 3] = 255
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    d.ellipse([110, 250, 300, 440], fill=(255, 246, 200))
    for cx, cy, s in ((700, 300, 1.0), (300, 620, 0.7), (930, 700, 0.8)):
        for dx, dy, r in ((0, 0, 70), (70, -25, 60), (140, 0, 65), (60, 25, 60)):
            d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s], fill=(255, 250, 252))
    # far snowy hills
    d.ellipse([-400, 980, 700, 1600], fill=(226, 236, 255))
    d.ellipse([400, 920, 1500, 1560], fill=(236, 242, 255))
    # pine trees (mint-teal) with snow caps
    r = random.Random(29)
    for x, base, s in ((70, 1230, 1.0), (210, 1190, 0.8), (880, 1200, 0.9), (1010, 1240, 1.1), (560, 1150, 0.6)):
        for k in range(3):
            w = (150 - k * 38) * s
            y0 = base - 120 * s - k * 95 * s
            d.polygon([(x - w, y0 + 120 * s), (x, y0 - 40 * s), (x + w, y0 + 120 * s)], fill=(40, 150, 140))
            d.polygon([(x - w * 0.42, y0 + 10 * s), (x, y0 - 40 * s), (x + w * 0.42, y0 + 10 * s)], fill=(250, 252, 255))
        d.rectangle([x - 14 * s, base, x + 14 * s, base + 40 * s], fill=(120, 80, 60))
    # wooden fence
    d.rectangle([0, 1300, W, 1322], fill=(200, 140, 100))
    d.rectangle([0, 1360, W, 1380], fill=(200, 140, 100))
    for fx in range(20, W, 78):
        d.polygon([(fx, 1420), (fx, 1270), (fx + 20, 1250), (fx + 40, 1270), (fx + 40, 1420)], fill=(222, 165, 120))
        d.ellipse([fx - 4, 1242, fx + 44, 1268], fill=(252, 253, 255))
    # snow ground
    for i in range(H - 1400):
        f = i / (H - 1400)
        d.line([(0, 1400 + i), (W, 1400 + i)], fill=(int(250 - 30 * f), int(252 - 24 * f), 255))
    d.ellipse([-200, 1360, 600, 1480], fill=(252, 253, 255))
    d.ellipse([500, 1370, 1300, 1490], fill=(250, 252, 255))
    for sx, sy, sw in ((60, 1700, 260), (620, 1800, 300), (860, 1650, 180), (300, 1560, 200)):
        d.ellipse([sx, sy, sx + sw, sy + 34], fill=(214, 226, 248))
    return im


BG = park()
FLAKES = [(random.Random(i).uniform(0, W), random.Random(i + 99).uniform(0, H), random.Random(i + 7).uniform(4, 10)) for i in range(70)]


def snow(fr, t):
    d = ImageDraw.Draw(fr)
    for x, y, r in FLAKES:
        yy = (y + t * 90 * (r / 6)) % H
        xx = x + 20 * math.sin(t * 1.3 + y)
        d.ellipse([xx - r / 2, yy - r / 2, xx + r / 2, yy + r / 2], fill=(255, 255, 255))


def bgframe(t):
    fr = BG.copy()
    snow(fr, t)
    return fr


# ---------------------------------------------------------------- the snowman (prop, drawn with fills only)
SNOW = (250, 252, 255)
SHADE = (205, 220, 245)


def ball(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SHADE)
    d.ellipse([cx - r * 0.96, cy - r, cx + r * 0.9, cy + r * 0.88], fill=SNOW)


def hat(d, cx, top_y, s=1.0, ang=0.0):
    pts_brim = [(-95, 0), (95, 0), (95, 22), (-95, 22)]
    pts_top = [(-62, -120), (62, -120), (62, 0), (-62, 0)]
    band = [(-62, -34), (62, -34), (62, -6), (-62, -6)]
    ca, sa = math.cos(ang), math.sin(ang)

    def tr(p):
        x, y = p[0] * s, p[1] * s
        return (cx + x * ca - y * sa, top_y + x * sa + y * ca)
    d.polygon([tr(p) for p in pts_top], fill=(30, 32, 52))
    d.polygon([tr(p) for p in band], fill=(255, 90, 150))
    d.polygon([tr(p) for p in pts_brim], fill=(30, 32, 52))


def carrot(d, x, y, s=1.0, ang=0.0, left=False):
    L = 70 * s * (-1 if left else 1)
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(0, -12 * s), (L, 0), (0, 12 * s)]
    d.polygon([(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts], fill=(255, 140, 30))


def snowman(fr, cx, ground, stage=4.0, s=1.0, wobble=0.0):
    """stage 1 = base, 2 = +middle, 3 = +head, 4 = face, hat, scarf, arms. fractional = growing in."""
    d = ImageDraw.Draw(fr)
    r1, r2, r3 = 150 * s, 110 * s, 82 * s
    y1 = ground - r1 * 0.92
    y2 = y1 - r1 * 0.8 - r2 * 0.75
    y3 = y2 - r2 * 0.78 - r3 * 0.8
    if stage >= 4:
        # stick arms (behind the middle ball)
        d.line([(cx - r2 * 0.8, y2), (cx - r2 * 1.9, y2 - r2 * 0.7)], fill=(110, 70, 45), width=int(12 * s))
        d.line([(cx - r2 * 1.6, y2 - r2 * 0.58), (cx - r2 * 1.75, y2 - r2 * 0.98)], fill=(110, 70, 45), width=int(9 * s))
        d.line([(cx + r2 * 0.8, y2), (cx + r2 * 1.9, y2 - r2 * 0.8 + wobble)], fill=(110, 70, 45), width=int(12 * s))
    if stage > 0:
        k = min(1.0, stage)
        ball(d, cx, y1 + (1 - k) * 40, r1 * (0.6 + 0.4 * ease_out(k)))
    if stage > 1:
        k = min(1.0, stage - 1)
        ball(d, cx, y2 - (1 - ease_out(k)) * 200, r2)
    if stage > 2:
        k = min(1.0, stage - 2)
        ball(d, cx, y3 - (1 - ease_out(k)) * 220, r3)
    if stage >= 3.5:
        # face: coal eyes, smile, carrot
        for ex in (-28, 28):
            d.ellipse([cx + ex * s - 10 * s, y3 - 22 * s, cx + ex * s + 10 * s, y3 - 2 * s], fill=(30, 32, 52))
        for i in range(5):
            a = math.pi * (0.2 + 0.15 * i)
            px, py = cx + 42 * s * math.cos(a), y3 + 6 * s + 30 * s * math.sin(a)
            d.ellipse([px - 6 * s, py - 6 * s, px + 6 * s, py + 6 * s], fill=(30, 32, 52))
        carrot(d, cx + 4 * s, y3 + 6 * s, s)
        for by in (y2 - 30 * s, y2 + 20 * s, y1 - 40 * s):
            d.ellipse([cx - 11 * s, by - 11 * s, cx + 11 * s, by + 11 * s], fill=(30, 32, 52))
    if stage >= 4:
        hat(d, cx, y3 - r3 * 0.72, s * 0.9)
        # scarf (teal with pink stripes)
        d.rounded_rectangle([cx - r3 * 1.05, y3 + r3 * 0.62, cx + r3 * 1.05, y3 + r3 * 0.98], radius=int(14 * s), fill=(30, 190, 170))
        d.polygon([(cx + r3 * 0.35, y3 + r3 * 0.8), (cx + r3 * 0.85, y3 + r3 * 0.8), (cx + r3 * 1.05, y3 + r3 * 2.0),
                   (cx + r3 * 0.6, y3 + r3 * 2.05)], fill=(30, 190, 170))
        for k in range(2):
            yy = y3 + r3 * (1.35 + 0.35 * k)
            d.line([(cx + r3 * 0.48 + 0.15 * r3 * k, yy), (cx + r3 * 0.98 + 0.05 * r3 * k, yy)], fill=(255, 90, 150), width=int(10 * s))
    return (y1, y2, y3)


def pile(fr, cx, ground, s=1.0):
    d = ImageDraw.Draw(fr)
    for dx, dy, r in ((-150, 0, 80), (120, 6, 70), (-30, -30, 110), (60, -10, 90), (-90, -10, 70)):
        d.ellipse([cx + dx * s - r * s, ground - 2 * r * s + dy * s + 30, cx + dx * s + r * s, ground + dy * s + 30], fill=SHADE)
        d.ellipse([cx + dx * s - r * 0.95 * s, ground - 2 * r * s + dy * s + 30, cx + dx * s + r * 0.88 * s, ground + dy * s + 14], fill=SNOW)


# ---------------------------------------------------------------- timing (beat grid)
SMASH = bt(1)          # 0.63 Ratchet crashes through the snowman
V0 = bt(4)             # 2.48 Vylex: "Blame the No-Bot!"
SC3 = bt(8)            # 4.99 Gavel + Scout arrive
GAVEL_VO = SC3 + 0.15  # "Who smashed our snowman?!" (2.1 s)
RATCHET_VO = 7.35      # "It was me. I'm sorry!" (2.5 s)
SC4 = bt(16)           # 9.99
SCOUT_VO = SC4 + 0.38  # "Thanks for telling the truth!" (1.96 s), after Scout lands
SC5 = bt(20)           # 12.49 rebuild on the beat
BUILD = [bt(20), bt(21), bt(22), bt(23)]
SC6 = 14.6
END0 = 18.0
VO = [("gavel", GAVEL_VO), ("ratchet", RATCHET_VO), ("scout", SCOUT_VO)]

HK = 640
HS = {"gavel": 1.06, "scout": 0.94, "ratchet": 0.88}
FRAMEIDX = {"run-ratchet": 1, "react-ratchet": 1, "base-ratchet": 0, "sp-ratchet": 1, "atk-ratchet": 2, "air-ratchet": 1,
            "base-gavel": 0, "atk-gavel": 1, "run-gavel": 1, "react-gavel": 1,
            "base-scout": 0, "block-scout": 1, "run-scout": 1, "react-scout": 1}


def hero(name, kind, scale=1.0, flip=False, idx=None):
    i = FRAMEIDX.get(f"{kind}-{name}", 0) if idx is None else idx
    return S(f"{kind}-{name}-bsb-{i}", HK * HS[name] * scale, flip)


def mouth_of(im, cx, bottom, fx=0.5, fy=0.40):
    return (cx - im.width / 2 + fx * im.width, bottom - im.height + fy * im.height)


def bubble(fr, t, t0, dur, text, mouth, prefer, avoid=None):
    if not (t0 <= t < t0 + dur):
        return
    geo = draw_bubble(fr, Bubble(text=text, mouth=mouth, prefer=prefer, font=BGF, font_size=76,
                                 avoid=avoid or []), t - t0)
    g = grade(geo)
    if g is not True and g != "PASS" and not (isinstance(g, tuple) and g[0]):
        BAD_GEO.append((round(t, 2), text, g))


def hook_banner(fr, t):
    if t > 2.35:
        return
    op = 1.0 if t < 2.1 else max(0, 1 - (t - 2.1) / 0.25)
    y0, y1 = 300, 590
    overlay(fr, [60, y0, W - 60, y1], (30, 34, 90, int(238 * op)), 36)
    put_text(fr, "WHO SMASHED", W / 2, y0 + 82, 112, opacity=op)
    put_text(fr, "THE SNOWMAN?!", W / 2, y0 + 205, 112, fill=(255, 150, 200), opacity=op)


def splat_iris(fr, t, t0, cx=540, cy=1100, dur=0.3, out=True):
    """snowball-splat transition: a white blob that covers then uncovers (no outline)."""
    u = (t - t0) / dur
    if not (-1 <= u < 1):
        return fr
    k = 1 - abs(u)
    r = 1500 * ease_out(k)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255))
    for i in range(10):
        a = i * 0.63
        rr = r * 0.18
        px, py = cx + r * 0.98 * math.cos(a), cy + r * 0.98 * math.sin(a)
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(255, 255, 255, 255))
    fr.alpha_composite(lay)
    return fr


def speed_lines(fr, x, y, h, t):
    """white motion streaks trailing a runner (effect: soft, no outline)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r = random.Random(int(t * 30))
    for i in range(6):
        yy = y + h * (0.1 + 0.15 * i) + r.uniform(-10, 10)
        L = r.uniform(140, 280)
        d.rounded_rectangle([x - L, yy - 6, x, yy + 6], radius=6, fill=(255, 255, 255, 200))
    fr.alpha_composite(lay)


# ---------------------------------------------------------------- scenes
SM_X = 600
SMS = 1.3
PIECES = None


def pieces_init():
    r = random.Random(7)
    out = []
    y1, y2, y3 = GROUND - 138 * SMS, GROUND - 340 * SMS, GROUND - 494 * SMS
    for (y, rad, vx, vy, spin) in ((y1, 150, 260, -500, 0), (y2, 110, 620, -1100, 0), (y3, 82, 900, -1500, 0)):
        out.append(("ball", SM_X, y, rad * SMS, vx, vy))
    for i in range(16):
        out.append(("chunk", SM_X + r.uniform(-80, 80), GROUND - r.uniform(150, 650), r.uniform(22, 50),
                    r.uniform(-500, 1100), r.uniform(-1500, -500)))
    return out


def draw_smash(fr, u):
    """u = seconds since the smash."""
    global PIECES
    if PIECES is None:
        PIECES = pieces_init()
    d = ImageDraw.Draw(fr)
    for kind, x, y, rad, vx, vy in PIECES:
        px = x + vx * u
        py = y + vy * u + 1600 * u * u
        if py - rad > GROUND + 60 or px - rad > W:
            continue
        if kind == "ball":
            ball(d, px, py, rad * (1 - 0.25 * min(u, 1)))
        else:
            d.ellipse([px - rad, py - rad, px + rad, py + rad], fill=SNOW)
    # hat and carrot spin away
    hx, hy = SM_X + 700 * u, GROUND - 720 - 1300 * u + 1600 * u * u
    if hy < GROUND + 100:
        hat(d, hx, hy, 1.1, u * 9)
    cx_, cy_ = SM_X - 500 * u, GROUND - 620 - 1200 * u + 1600 * u * u
    if cy_ < GROUND + 100:
        carrot(d, cx_, cy_, 1.3, -u * 12)


def scene1(t):
    """0-2.48 cold open: Ratchet dashes after a Flying No-Bot and smashes straight through the snowman."""
    fr = bgframe(t)
    # Flying No-Bot escaping up and away
    nx, ny = 760 + 560 * t, 860 - 300 * t + 40 * math.sin(t * 9)
    if nx < W + 250:
        speed_lines(fr, nx - 200, ny - 200, 240, t)
        put(fr, S("air-nobots-bsb-1", 380), nx, ny)
    if t < SMASH:
        snowman(fr, SM_X, GROUND, 4, SMS)
        f = t / SMASH
        rx = 170 + 330 * f
        speed_lines(fr, rx - 380, GROUND - 520, 330, t)
        put(fr, hero("ratchet", "run"), rx, GROUND + 30)
    else:
        u = t - SMASH
        pile(fr, SM_X, GROUND, SMS * min(1.0, 0.4 + u * 1.6))
        draw_smash(fr, u)
        if u < 0.45:
            put(fr, hero("ratchet", "run"), 520 + 330 * ease_out(u / 0.45), GROUND + 30, angle=-8 * u)
        else:
            im = put(fr, hero("ratchet", "react", flip=True), 850, GROUND + 30)
            if u < 1.75:
                put_text(fr, "OOPS!", 800, GROUND - im.height - 70, 96, scale=pop(t, SMASH + 0.5) or 0, fill=(255, 215, 60))
    if SMASH <= t < SMASH + 0.4:
        k = ease_out((t - SMASH) / 0.14)
        burst(fr, SM_X, GROUND - 420, 380 * k, rot=t * 3)
        put_text(fr, "KA-POOF!", SM_X, GROUND - 420, 130, scale=k, fill=(120, 200, 255))
    hook_banner(fr, t)
    return fr


def scene2(t):
    """2.48-4.99 Vylex: "Psst... blame the No-Bot!"; the No-Bot covers its face."""
    fr = Image.new("RGBA", (W, H))
    rays(fr, t, (70, 10, 70), (130, 25, 120), cy=1200)
    u = t - V0
    name = "taunt-vylex-bsb-1" if t >= bt(6) else "scheme-vylex-bsb-1"
    put(fr, S(name, 960), 360, 1880 + 60 * (1 - ease_out(u / 0.3)))
    shiver = 6 * math.sin(t * 40)
    put(fr, S("block-nobots-bsb-3", 460), 850 + shiver, 1860)
    if t >= bt(6):
        put_text(fr, "?!", 900, 1330, 110, scale=pop(t, bt(6) + 0.1) or 0, fill=(255, 255, 255))
    put_text(fr, "PSST... RATCHET!", W / 2, 400, 96, scale=pop(t, V0 + 0.05) or 0, fill=(255, 150, 220))
    put_text(fr, "BLAME THE NO-BOT!", W / 2, 530, 104, scale=pop(t, bt(5)) or 0)
    return fr


def scene3(t):
    """4.99-9.99 Gavel: "Who smashed our snowman?!"; Ratchet chooses the truth: "It was me. I'm sorry!" """
    fr = bgframe(t)
    pile(fr, 590, GROUND, SMS)
    # the cowering No-Bot beside the pile
    put(fr, S("block-nobots-bsb-3", 400), 600 + 4 * math.sin(t * 40), GROUND + 10)
    # Gavel runs in from the right and points at the No-Bot
    if t < SC3 + 0.55:
        f = ease_out((t - SC3) / 0.55)
        gx = 1300 - 390 * f
        gim = hero("gavel", "run", flip=True)
    else:
        gim = hero("gavel", "react")
        gx = 900
    put(fr, gim, gx, GROUND + 40)
    # Ratchet, then steps forward
    step = ease_out((t - RATCHET_VO) / 0.4) if t >= RATCHET_VO else 0
    rim = hero("ratchet", "base")
    rx = 210 + 40 * step
    put(fr, rim, rx, GROUND + 30)
    if t >= SC3 + 0.55:
        bubble(fr, t, GAVEL_VO, RATCHET_VO - 0.15 - GAVEL_VO, "Who smashed our snowman?!",
               mouth_of(gim, gx, GROUND + 40, 0.42, 0.37), (640, 640))
    if RATCHET_VO - 0.75 <= t < RATCHET_VO:
        put_text(fr, "TRUTH TIME...", W / 2, 470, 108, scale=pop(t, RATCHET_VO - 0.75) or 0, fill=(255, 215, 60))
    bubble(fr, t, RATCHET_VO, SC4 - RATCHET_VO, "It was me. I'm sorry!",
           mouth_of(rim, rx, GROUND + 30, 0.55, 0.43), (420, 640))
    return fr


def tantrum_inset(fr, t, t0, t1, cx=830, cy=560):
    if not (t0 <= t < t1):
        return
    f = ease_out((t - t0) / 0.2) * (1 - ease_out((t - (t1 - 0.3)) / 0.3))
    r = int(165 * f)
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
    put_text(fr, "CURSES!", cx, cy + r + 50, 72, scale=pop(t, t0 + 0.1) or 0, fill=(255, 150, 220))


def scene4(t):
    """9.99-12.49 Scout runs in: "Thanks for telling the truth!"; Vylex's plan fails; the No-Bot zooms off."""
    fr = bgframe(t)
    pile(fr, 590, GROUND, SMS)
    if t < 11.0:
        put(fr, S("block-nobots-bsb-3", 400), 600 + 4 * math.sin(t * 40), GROUND + 10)
    else:
        u = t - 11.0
        put(fr, S("air-nobots-bsb-1", 380), 600 + 900 * u, GROUND - 10 - 1100 * u)
        if u < 0.9:
            put_text(fr, "ZOOM!", 760, 1000, 84, scale=pop(t, 11.0) or 0, fill=(200, 160, 255))
    gim = hero("gavel", "dance", idx=0) if t >= 11.9 else hero("gavel", "base")
    put(fr, gim, 920, GROUND + 40)
    rim = hero("ratchet", "base")
    put(fr, rim, 180, GROUND + 30)
    # Scout runs in between Ratchet and the pile, turns to Ratchet
    if t < SC4 + 0.35:
        f = ease_out((t - SC4) / 0.35)
        sx = -150 + 670 * f
        sim = hero("scout", "run", flip=True)
        put(fr, sim, sx, GROUND + 40)
    else:
        sx = 520
        sim = hero("scout", "react")
        put(fr, sim, sx, GROUND + 40)
        bubble(fr, t, SCOUT_VO, 2.1, "Thanks for telling the truth!",
               mouth_of(sim, sx, GROUND + 40, 0.40, 0.40), (420, 620))
    tantrum_inset(fr, t, 11.0, SC5 + 0.05, cx=830, cy=500)
    return fr


def scene5(t):
    """12.49-14.6 rebuild on the beat: base, middle, head, then hat + carrot + scarf: TA-DA!"""
    fr = bgframe(t)
    stage = 0.0
    for i, b in enumerate(BUILD):
        if t >= b:
            stage = i + min(1.0, (t - b) / 0.22) if i < 3 else 4.0
    stage = max(stage, 0.01)
    put_text(fr, "LET'S FIX IT", W / 2, 360, 100, scale=pop(t, SC5) or 0, fill=(255, 255, 255))
    put_text(fr, "TOGETHER!", W / 2, 480, 112, scale=pop(t, SC5 + 0.1) or 0, fill=(255, 150, 200))
    if t >= BUILD[3] and t < BUILD[3] + 0.4:
        burst(fr, 540, GROUND - 640, 260 * ease_out((t - BUILD[3]) / 0.15), color=(255, 240, 160), inner=(255, 160, 210), rot=t * 3)
    snowman(fr, 540, GROUND, stage if stage < 4 else 4, SMS, wobble=20 * math.sin(t * 10) if stage >= 4 else 0)
    k = int((t - SC5) / 0.62)
    put(fr, hero("ratchet", "sp" if k % 2 == 0 else "atk"), 205 + 20 * math.sin(t * 8), GROUND + 20 - (30 if k % 2 == 0 else 0))
    put(fr, hero("gavel", "atk", flip=True) if k % 2 else hero("gavel", "base"), 920, GROUND + 40)
    words = ["PAT!", "PACK!", "PLOP!", "TA-DA!"]
    for i, b in enumerate(BUILD):
        if b <= t < b + 0.5:
            put_text(fr, words[i], 540 + (150 if i % 2 else -150), 650 - 20 * i, 100 if i < 3 else 124,
                     scale=pop(t, b, 0.12) or 0, fill=(255, 215, 60) if i == 3 else (120, 200, 255))
    return fr


DANCE = {"ratchet": [0, 2], "gavel": [0, 2], "scout": [0, 2]}


def scene6(t):
    """14.6-18.0 dance on the beat beside the new snowman; TELL THE TRUTH! + Ephesians 4:25 card."""
    fr = bgframe(t)
    snowman(fr, 615, GROUND, 4, 1.15, wobble=20 * math.sin(t * 10))
    k = 0
    for i, b in enumerate(BEATS):
        if b <= t:
            k = i
    bounce = 14 * abs(math.sin(math.pi * (t - BEATS[k]) / max(0.3, BEATS[k + 1] - BEATS[k])))
    for name, x in (("scout", 135), ("ratchet", 365), ("gavel", 920)):
        fl = DANCE[name]
        put(fr, S(f"dance-{name}-bsb-{fl[(k // 2) % len(fl)]}", HK * HS[name] * 0.86), x, GROUND + 40 - bounce)
    put_text(fr, "TELL THE TRUTH!", W / 2, 330, 116, scale=pop(t, SC6) or 0, fill=(255, 215, 60))
    if t >= 15.9:
        op = ease_out((t - 15.9) / 0.3)
        overlay(fr, [70, 420, W - 70, 800], (30, 34, 90, int(235 * op)), 30)
        lines = ["\u201c...let each one of you",
                 "speak the truth",
                 "with his neighbor\u201d"]
        for i, s in enumerate(lines):
            put_text(fr, s, W / 2, 490 + i * 88, 76, opacity=op, sw=0, font=BGF)
        put_text(fr, "EPHESIANS 4:25 (ESV)", W / 2, 760, 54, opacity=op, fill=(255, 215, 60), sw=0, font=BGF)
    return fr


LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((820, int(LOGO_IM.height * 820 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")


def endcard(t):
    fr = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(fr)
    for i in range(H):
        f = i / H
        d.line([(0, i), (W, i)], fill=(int(255 - 80 * f), int(150 + 60 * f), int(200 + 20 * f)))
    snow(fr, t)
    s = ease_out((t - END0) / 0.22)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(700 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1180, 104, scale=pop(t, END0 + 0.08) or 0, fill=(255, 215, 60))
    put_text(fr, "www.theboomsquad.com", W / 2, 1315, 66, scale=pop(t, END0 + 0.16) or 0)
    return fr


FLASHES = [SMASH, BUILD[3]]
SHAKES = [(SMASH, 26), (BUILD[0], 8), (BUILD[1], 8), (BUILD[2], 8), (BUILD[3], 14)]
ZOOM_AT = SMASH


def raw(t):
    if t < V0:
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
    # snow-splat transitions at scene cuts
    for tc, cx, cy in ((V0, 540, 1200), (SC3, 540, 1100), (SC5, 540, 1300), (END0, 540, 900)):
        if tc - 0.15 <= t < tc + 0.15:
            fr = splat_iris(fr, t, tc, cx, cy, dur=0.15)
    return fr


FRAME0 = None
def frame(i):
    t = i / FPS
    fr = raw(t)
    z = 1.0
    if ZOOM_AT <= t < V0:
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
    print("bubble problems:", BAD_GEO[:10], len(BAD_GEO))
