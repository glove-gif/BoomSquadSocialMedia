#!/usr/bin/env python3
"""Boom Squad BSB hero reel 2027-01-02: "The Show-Off Spotlight" (post Thu 2027-01-14).
Vylex's Flying No-Bot shines a magenta STAR SPOTLIGHT on Baboom in the middle of the Squad's concert,
and the spotlight turns him into a show-off: a screaming solo that drowns out Buster's drums (SKREEE!).
Baboom: "Everybody look at ME!"  Buster: "Hey! We're a BAND, Baboom!"  Gavel: "Baboom! A band plays TOGETHER!"
Baboom steps out of the beam: "Oops... I was hogging the spotlight."  Gavel SMASHes the lamp.
Buster: "All together now!"  The band jams together under warm gold lights, the harmony blasts the No-Bots off
the stage, Vylex tantrum. Baboom: "Everybody plays their part!"  Dance + 1 Peter 4:10 card.
Gavel: "God gave each of us a gift to share!"  Baboom (end card): "Join the Squad!"
Lesson: use your gift to serve others, not to show off (1 Peter 4:10).
Music: music/instrumentals/aaron-boss-fight.mp3 (instrumental) from 15.023 s, ~129 BPM beat grid (librosa).
In-session PIL engine. Art = Drive "BSB Sprites" numbered frames, loaded ONLY through sprite_layer;
bubbles through speech_bubble. Props/effects drawn with fills only (no outlines), effects on padded canvases."""
import math, sys, random, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
from sprite_layer import load_character, place
from speech_bubble import Bubble, draw_bubble, grade

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(DUR * FPS)
S0 = 15.023
ART = "/tmp/r/art/"
LG = "/tmp/r/fonts/luckiest.ttf"
BGF = "/tmp/r/fonts/bangers.ttf"
LOGO = "/home/claude/boomsquadsocialmedia/bsb-comic-assets/BSB00-v2/bsbv1-logo-tbs-buddies.png"
_beats = json.load(open("/tmp/r/beats_boss.json"))["beats"]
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


def text_img(s, size, fill=(255, 255, 255), stroke=(25, 20, 70), sw=None, font=LG):
    k = (s, size, fill, stroke, sw, font)
    if k not in _txt:
        f = F(size, font)
        sw_ = sw if sw is not None else max(4, size // 9)
        l, t, r, b = f.getbbox(s, stroke_width=sw_)
        im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4 - l, 4 - t), s, font=f, fill=fill, stroke_width=sw_, stroke_fill=stroke)
        _txt[k] = im
    return _txt[k]


def put_text(frame, s, cx, cy, size, scale=1.0, opacity=1.0, angle=0.0, **kw):
    if scale <= 0.01 or opacity <= 0:
        return
    im = text_img(s, size, **kw)
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if im.width > W - 110:
        r = (W - 110) / im.width
        im = im.resize((int(im.width * r), int(im.height * r)), Image.BICUBIC)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    place(frame, im, (cx - im.width / 2, cy - im.height / 2), opacity)


def burst(frame, cx, cy, r, color=(255, 255, 255), inner=(255, 220, 90), n=14, rot=0.0):
    """complete star burst drawn on the full frame (never cropped to a box)."""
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


def rays(fr, t, c1, c2, cx=540, cy=900):
    d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, fr.width, fr.height], fill=c1)
    n = 18
    for i in range(n):
        a0 = t * 0.6 + i * 2 * math.pi / n
        a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0)),
                   (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=c2)


# ---------------------------------------------------------------- indigo concert stage
GROUND = 1660
IND, MAG, GOLD = (40, 30, 110), (235, 50, 170), (255, 200, 60)


def stage():
    im = Image.new("RGBA", (W, H), (30, 22, 80, 255))
    d = ImageDraw.Draw(im)
    for i in range(1420):
        f = i / 1420
        d.line([(0, i), (W, i)], fill=(int(28 + 30 * f), int(20 + 14 * f), int(78 + 50 * f)))
    # velvet backdrop folds
    for x in range(-40, W + 80, 110):
        d.rectangle([x, 150, x + 52, 1420], fill=(70, 30, 120))
        d.rectangle([x + 52, 150, x + 70, 1420], fill=(58, 24, 104))
    # marquee sign "SQUAD JAM" with bulbs
    d.rounded_rectangle([190, 640, 890, 860], radius=40, fill=(25, 18, 60))
    d.rounded_rectangle([210, 660, 870, 840], radius=30, fill=(60, 35, 150))
    f = F(120)
    s = "SQUAD JAM"
    l, t_, r, b = f.getbbox(s)
    d.text((540 - (r + l) / 2, 750 - (b + t_) / 2), s, font=f, fill=(255, 215, 80))
    for i in range(14):
        x = 215 + i * 50
        d.ellipse([x - 9, 648 - 9, x + 9, 648 + 9], fill=(255, 240, 170))
        d.ellipse([x - 9, 852 - 9, x + 9, 852 + 9], fill=(255, 240, 170))
    # string lights across the top
    for i in range(16):
        x = 20 + i * 70
        y = 190 + 30 * math.sin(i * 0.9)
        col = [(255, 90, 170), (255, 210, 70), (90, 200, 255)][i % 3]
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=col)
    # amps on the sides
    for ax in (30, 860):
        d.rounded_rectangle([ax, 1120, ax + 190, 1440], radius=18, fill=(30, 30, 40))
        d.rounded_rectangle([ax + 12, 1132, ax + 178, 1168], radius=8, fill=(200, 170, 90))
        for cy in (1250, 1370):
            d.ellipse([ax + 35, cy - 60, ax + 155, cy + 60], fill=(55, 55, 70))
            d.ellipse([ax + 70, cy - 25, ax + 120, cy + 25], fill=(90, 90, 110))
    # wooden stage floor
    for i in range(H - 1420):
        f = i / (H - 1420)
        d.line([(0, 1420 + i), (W, 1420 + i)], fill=(int(176 - 60 * f), int(112 - 40 * f), int(70 - 24 * f)))
    for y in range(1460, H, 80):
        d.rectangle([0, y, W, y + 5], fill=(130, 80, 48))
    d.rectangle([0, 1840, W, H], fill=(30, 22, 60))
    for i in range(9):
        x = 60 + i * 120
        d.ellipse([x - 16, 1820, x + 16, 1852], fill=(255, 220, 120))
    return im


BG = stage()


def bgframe(t):
    return BG.copy()


# ---------------------------------------------------------------- lights (effects: soft, no outline)
def cone_mask(src, x0, x1, yb, blur=28):
    """soft-edged cone from a lamp lens down to the floor span x0..x1 (padded full frame)."""
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    sx, sy = src
    d.polygon([(sx - 30, sy), (sx + 30, sy), (x1, yb), (x0, yb)], fill=255)
    d.ellipse([x0, yb - 60, x1, yb + 60], fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur))


_cones = {}


def cone(src, x0, x1, yb, blur=28):
    k = (int(src[0] / 4), int(src[1] / 4), int(x0 / 4), int(x1 / 4), yb, blur)
    if k not in _cones:
        _cones[k] = cone_mask(src, x0, x1, yb, blur)
    return _cones[k]


def dim_with_beam(fr, mask, dark=150, tint=MAG, tint_a=70):
    """darken everything outside the beam; tint inside the beam."""
    ma = np.array(mask, np.float32) / 255.0
    dk = Image.new("RGBA", (W, H), (8, 4, 30, 0))
    a = (dark * (1 - ma)).astype(np.uint8)
    dk.putalpha(Image.fromarray(a, "L"))
    fr.alpha_composite(dk)
    tl = Image.new("RGBA", (W, H), tint + (0,))
    tl.putalpha(Image.fromarray((tint_a * ma).astype(np.uint8), "L"))
    fr.alpha_composite(tl)


def gold_lights(fr, t, xs, a=60):
    lay = Image.new("RGBA", (W, H), GOLD + (0,))
    acc = np.zeros((H, W), np.float32)
    for i, x in enumerate(xs):
        m = cone((x + 40 * math.sin(t * 2 + i), 120), x - 230, x + 230, GROUND + 20, 40)
        acc = np.maximum(acc, np.array(m, np.float32))
    lay.putalpha(Image.fromarray((acc / 255.0 * a).astype(np.uint8), "L"))
    fr.alpha_composite(lay)


# ---------------------------------------------------------------- the STAR SPOTLIGHT lamp (prop, fills only)
def lamp(fr, cx, cy, s=1.0, ang=-28, glow=1.0):
    P = int(420 * s)
    lay = Image.new("RGBA", (P, P), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = P / 2
    d.rounded_rectangle([c - 70 * s, c - 95 * s, c + 70 * s, c + 60 * s], radius=int(22 * s), fill=(40, 36, 60))
    d.rectangle([c - 70 * s, c - 40 * s, c + 70 * s, c - 26 * s], fill=(90, 80, 120))
    d.polygon([(c - 70 * s, c + 40 * s), (c + 70 * s, c + 40 * s), (c + 105 * s, c + 110 * s), (c - 105 * s, c + 110 * s)],
              fill=(55, 50, 80))
    lens = (255, 120, 210) if glow > 0.05 else (120, 90, 120)
    d.ellipse([c - 100 * s, c + 88 * s, c + 100 * s, c + 136 * s], fill=lens)
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rad = 40 * s if i % 2 == 0 else 17 * s
        pts.append((c + rad * math.cos(a), c - 25 * s + rad * math.sin(a)))
    d.polygon(pts, fill=(255, 215, 70))
    lay = lay.rotate(ang, resample=Image.BICUBIC)
    fr.alpha_composite(lay, (int(cx - P / 2), int(cy - P / 2)))


LAMP = (800, 700)
LENS = (745, 810)


LAMP_L = (280, 700)
LENS_L = (335, 810)


def lamp_crew(fr, t, glow=1.0, side="R", dy=0):
    bob = 14 * math.sin(t * 5) + dy
    if side == "R":
        put(fr, S("air-nobots-bsb-1", 300), LAMP[0] + 170, LAMP[1] + 120 + bob)
        lamp(fr, LAMP[0], LAMP[1] + bob, 1.0, -28, glow)
    else:
        put(fr, S("air-nobots-bsb-1", 300, flip=True), LAMP_L[0] - 170, LAMP_L[1] + 120 + bob)
        lamp(fr, LAMP_L[0], LAMP_L[1] + bob, 1.0, 28, glow)
    return bob


# ---------------------------------------------------------------- music notes (props)
def note(fr, x, y, s=1.0, col=MAG, ang=0.0, double=False, op=1.0):
    P = int(200 * s)
    lay = Image.new("RGBA", (P, P), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = P / 2
    if double:
        d.ellipse([c - 70 * s, c + 20 * s, c - 20 * s, c + 60 * s], fill=col)
        d.ellipse([c + 20 * s, c + 5 * s, c + 70 * s, c + 45 * s], fill=col)
        d.rectangle([c - 28 * s, c - 60 * s, c - 18 * s, c + 40 * s], fill=col)
        d.rectangle([c + 62 * s, c - 75 * s, c + 72 * s, c + 25 * s], fill=col)
        d.polygon([(c - 28 * s, c - 60 * s), (c + 72 * s, c - 75 * s), (c + 72 * s, c - 50 * s), (c - 28 * s, c - 35 * s)], fill=col)
    else:
        d.ellipse([c - 45 * s, c + 15 * s, c + 10 * s, c + 60 * s], fill=col)
        d.rectangle([c + 2 * s, c - 70 * s, c + 12 * s, c + 40 * s], fill=col)
        d.polygon([(c + 12 * s, c - 70 * s), (c + 55 * s, c - 35 * s), (c + 50 * s, c - 20 * s), (c + 12 * s, c - 45 * s)], fill=col)
    if ang:
        lay = lay.rotate(ang, resample=Image.BICUBIC)
    place(fr, lay, (x - P / 2, y - P / 2), op)


def note_stream(fr, t, x, y, col, spread=1.0, n=6, seed=1, up=520, sour=False):
    r = random.Random(seed)
    for i in range(n):
        ph = (t * 0.9 + i / n + r.random() * 0.2) % 1.0
        nx = x + (r.uniform(-260, 260) * spread) * ph + 30 * math.sin(t * 4 + i)
        ny = y - up * ph
        ang = (25 * math.sin(t * 9 + i)) if not sour else (60 * math.sin(t * 17 + i))
        note(fr, nx, ny, 0.6 + 0.5 * r.random(), col, ang, double=(i % 2 == 0), op=math.sin(ph * math.pi))


def sound_rings(fr, x, y, t, t0, col=(255, 120, 210), dur=0.5, maxr=700):
    """expanding soft sound-wave rings (effect, translucent, no outline)."""
    u = (t - t0) / dur
    if not (0 <= u < 1):
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for k in range(3):
        rr = maxr * ease_out(u) - k * 90
        if rr < 20:
            continue
        a = int(170 * (1 - u))
        d.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], outline=col + (a,), width=22)
    fr.alpha_composite(lay)


# ---------------------------------------------------------------- timing
SKREE = bt(2)           # 0.906 solo blast
SC2 = bt(9)             # 4.157 Vylex
SC3 = bt(13)            # 5.991 chaos + Gavel
SC4 = bt(20)            # 9.219 Baboom steps out
SMASH = bt(25)          # 11.517 Gavel smashes the lamp
SC6 = bt(27)            # 12.446 jam together
BLASTS = [bt(29), bt(31)]
SC7 = bt(34)            # 15.651 dance + verse
END0 = 18.0
VO = [("baboom1", 0.10), ("buster1", 1.76), ("gavel1", 6.55), ("baboom2", 9.35), ("buster2", 11.95),
      ("baboom3", 13.35), ("gavel2", 15.85), ("baboom4", 18.15)]
VOLEN = {"baboom1": 1.42, "buster1": 2.42, "gavel1": 2.46, "baboom2": 2.55, "buster2": 1.10,
         "baboom3": 1.46, "gavel2": 2.14, "baboom4": 1.05}

HK = 650
HS = {"buster": 1.0, "baboom": 1.0, "gavel": 1.07}


def hero(name, kind, idx, scale=1.0, flip=False):
    return S(f"{kind}-{name}-bsb-{idx}", HK * HS[name] * scale, flip)


def mouth_of(im, cx, bottom, fx=0.5, fy=0.40):
    return (cx - im.width / 2 + fx * im.width, bottom - im.height + fy * im.height)


def headbox(im, cx, bottom, fy=0.46):
    """face box (goggles, eyes, mouth) used to keep bubbles off faces."""
    top = bottom - im.height
    return (cx - im.width * 0.30, top + im.height * 0.14, cx + im.width * 0.30, top + im.height * fy)


def bubble(fr, t, key, text, mouth, prefer, avoid=None, pad=0.2, head=None):
    t0 = dict(VO)[key]
    dur = max(VOLEN[key] + pad, 1.6)
    if not (t0 <= t < t0 + dur):
        return
    geo = draw_bubble(fr, Bubble(text=text, mouth=mouth, prefer=prefer, font=BGF, font_size=72,
                                 avoid=avoid or [], head=head), t - t0)
    g = grade(geo)
    if g is not True and g != "PASS" and not (isinstance(g, tuple) and g[0]):
        BAD_GEO.append((round(t, 2), text, g))


BANNER = (60, 240, W - 60, 530)


def hook_banner(fr, t):
    if t > 2.35:
        return
    op = 1.0 if t < 2.1 else max(0, 1 - (t - 2.1) / 0.25)
    x0, y0, x1, y1 = BANNER
    overlay(fr, [x0, y0, x1, y1], (200, 30, 140, int(240 * op)), 36)
    put_text(fr, "THE SPOTLIGHT MADE", W / 2, y0 + 82, 100, opacity=op)
    put_text(fr, "BABOOM A SHOW-OFF!", W / 2, y0 + 205, 100, fill=(255, 225, 80), opacity=op)


def ring_wipe(fr, t, tc, dur=0.2):
    """speaker-cone transition: concentric rings pulse out from the centre to cover, then shrink away."""
    u = (t - tc) / dur
    if not (-1 <= u < 1):
        return fr
    cover = ease_out(u + 1) if u < 0 else ease_out(1 - u)
    maxr = 1150 * cover
    if maxr < 5:
        return fr
    d = ImageDraw.Draw(fr)
    cols = [MAG, IND, GOLD, (90, 200, 255)]
    k = 0
    r = maxr
    while r > 0:
        d.ellipse([540 - r, 960 - r, 540 + r, 960 + r], fill=cols[k % 4])
        r -= 150
        k += 1
    return fr


def beat_index(t):
    k = 0
    for i, b in enumerate(BEATS):
        if b <= t:
            k = i
    return k


def bounce(t, amp=14):
    k = beat_index(t)
    return amp * abs(math.sin(math.pi * (t - BEATS[k]) / max(0.3, BEATS[k + 1] - BEATS[k])))


# ---------------------------------------------------------------- scene 1: cold open (show-off solo)
BAB1, BUS1 = 600, 235


def scene1(t):
    fr = bgframe(t)
    k = beat_index(t)
    bob = 14 * math.sin(t * 5)
    # Buster: drumming in the dark, knocked up by the blast -> standing, pointing
    if t < SKREE:
        bim = hero("buster", "drums", [0, 2][k % 2], 0.95)
        put(fr, bim, BUS1, GROUND + 10 - bounce(t, 8))
    else:
        bim = hero("buster", "react", 1)
        put(fr, bim, BUS1 - 10, GROUND)
    # SKREEE: the solo blasts the stage (burst + rings BEHIND Baboom, never over his face)
    sound_rings(fr, BAB1, GROUND - 300, t, SKREE, dur=0.55, maxr=900)
    if SKREE <= t < SKREE + 0.45:
        kx = ease_out((t - SKREE) / 0.14)
        burst(fr, BAB1 + 40, GROUND - 330, 420 * kx, color=(255, 255, 255), inner=(255, 110, 200), rot=t * 3)
    # Baboom shredding in the beam
    gim = hero("baboom", "guitar", [1, 2, 3, 2][k % 4], 1.04)
    lean = 6 * math.sin(t * 7)
    gi = put(fr, gim, BAB1, GROUND - bounce(t, 18), angle=lean)
    mask = cone((LENS[0], LENS[1] + bob), BAB1 - 250, BAB1 + 250, GROUND + 10)
    dim_with_beam(fr, mask, dark=155 if t < SKREE + 0.2 else 165)
    lamp_crew(fr, t)
    note_stream(fr, t, BAB1, GROUND - 650, (255, 110, 200), 1.2, 7, 3, 520, sour=True)
    if t < SKREE:
        put_text(fr, "ME! ME! ME!", 900, 1330, 66, scale=pop(t, 0.05) or 0, fill=(255, 150, 220), angle=6)
    if SKREE <= t < SKREE + 0.45:
        kx = ease_out((t - SKREE) / 0.14)
        put_text(fr, "SKREEEE!", 800, 1400, 110, scale=kx, fill=(255, 225, 80), angle=-5)
    if t >= SKREE + 0.45 and t < SC2:
        put_text(fr, "SKREEEE!", 860 + 12 * math.sin(t * 30), 1400, 84, fill=(255, 150, 220), angle=-5,
                 opacity=0.9)
    g0 = hero("baboom", "guitar", 1, 1.04)
    bubble(fr, t, "baboom1", "Everybody look at ME!", mouth_of(g0, BAB1, GROUND, 0.58, 0.38), (420, 860),
           avoid=[BANNER, headbox(g0, BAB1, GROUND), headbox(bim, BUS1, GROUND), (620, 540, 1040, 880)])
    bubble(fr, t, "buster1", "Hey! We're a BAND, Baboom!", mouth_of(bim, BUS1 - 10, GROUND, 0.52, 0.42), (330, 880),
           avoid=([BANNER] if t < 2.35 else []) + [headbox(bim, BUS1 - 10, GROUND), headbox(hero("baboom", "guitar", 1, 1.04), BAB1, GROUND),
                                                   (620, 540, 1040, 880)])
    hook_banner(fr, t)
    return fr


# ---------------------------------------------------------------- scene 2: Vylex
def scene2(t):
    fr = Image.new("RGBA", (W, H))
    rays(fr, t, (90, 20, 110), (150, 40, 170), cy=1200)
    u = t - SC2
    name = "taunt-vylex-bsb-1" if t >= SC2 + 0.9 else "scheme-vylex-bsb-1"
    put(fr, S(name, 960), 360, 1880 + 60 * (1 - ease_out(u / 0.3)))
    lamp(fr, 820, 1050, 0.9, -20)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m = cone((780, 1150), 620, 1060, 1900, 30)
    tl = Image.new("RGBA", (W, H), (255, 110, 210, 0))
    tl.putalpha(Image.fromarray((np.array(m, np.float32) / 255 * 90).astype(np.uint8), "L"))
    fr.alpha_composite(tl)
    put_text(fr, "STEAL THE SHOW!", W / 2, 380, 104, scale=pop(t, SC2 + 0.05) or 0, fill=(255, 150, 230))
    put_text(fr, "NO MORE TEAMWORK!", W / 2, 510, 84, scale=pop(t, SC2 + 0.75) or 0)
    return fr


# ---------------------------------------------------------------- scene 3: chaos, Gavel steps in
BAB3, BUS3, GAV3 = 520, 170, 880


def scene3(t):
    fr = bgframe(t)
    u = t - SC3
    k = beat_index(t)
    bob = 14 * math.sin(t * 5)
    # Buster covering his ears-style reaction (react frame) at the left, drums drowned out
    bim = hero("buster", "react", 1)
    put(fr, bim, BUS3, GROUND)
    gim = hero("baboom", "guitar", [1, 2, 3, 2][k % 4], 1.04)
    gi = put(fr, gim, BAB3, GROUND - bounce(t, 18), angle=6 * math.sin(t * 7))
    # No-Bots cheering the show-off at the back right
    for i, (x, fl) in enumerate(((1000, True), (760, False))):
        if u > 0.2 + 0.2 * i:
            put(fr, S("base-nobots-bsb-0", 300, flip=fl), x, 1440 + 10 * math.sin(t * 9 + i))
    mask = cone((LENS_L[0], LENS_L[1] + bob), BAB3 - 250, BAB3 + 250, GROUND + 10)
    dim_with_beam(fr, mask, dark=140)
    lamp_crew(fr, t, side="L")
    note_stream(fr, t, BAB3, GROUND - 650, (255, 110, 200), 1.2, 7, 5, 520, sour=True)
    for i, (b, word, x) in enumerate(((bt(14), "SKREE!", 470), (bt(16), "CLANG!", 250), (bt(18), "SKREE!", 560))):
        if b <= t < b + 0.5:
            put_text(fr, word, x, 1060, 96, scale=pop(t, b, 0.12) or 0, fill=(255, 150, 220), angle=-6 + 4 * i)
    if u > 0.3:
        put_text(fr, "HA! HA!", 900, 1180, 70, fill=(140, 240, 255), opacity=min(1, (u - 0.3) / 0.2))
    # Gavel flies in from the right, then points
    gv = None
    if u < 0.5:
        f = ease_out(u / 0.5)
        put(fr, hero("gavel", "air", 1, flip=True), 1250 - 370 * f, GROUND - 260 * (1 - f))
    else:
        gv = hero("gavel", "react", 1)
        put(fr, gv, GAV3, GROUND)
        if u < 0.7:
            burst(fr, GAV3, GROUND - 20, 140 * ease_out((u - 0.5) / 0.15), color=(255, 255, 255), inner=GOLD, n=10)
    if gv is not None:
        bubble(fr, t, "gavel1", "Baboom! A band plays TOGETHER!", mouth_of(gv, GAV3, GROUND, 0.42, 0.34), (700, 860),
               avoid=[headbox(gv, GAV3, GROUND, 0.42), headbox(gi, BAB3, GROUND), headbox(bim, BUS3, GROUND),
                      (40, 560, 430, 870)], head=headbox(gv, GAV3, GROUND, 0.42))
    return fr


# ---------------------------------------------------------------- scene 4: Baboom steps out of the beam
BAB4, BUS4, GAV4 = 330, 130, 880


def scene4(t):
    fr = bgframe(t)
    u = t - SC4
    bob = 14 * math.sin(t * 5) - 120
    # Baboom walks out of the beam (slide) and thinks
    bx = 520 - 190 * ease_in_out(u / 0.45)
    bab = hero("baboom", "react", 2)
    put(fr, bab, bx, GROUND)
    # Gavel winds up with the hammer
    gv = hero("gavel", "sp", 3) if t < SMASH - 0.55 else hero("gavel", "sp", 1)
    gx = GAV4
    gb = GROUND
    if t >= SMASH - 0.55:
        f = ease_in_out((t - (SMASH - 0.55)) / 0.55)
        gx = GAV4 - 110 * f
        gb = GROUND - 520 * math.sin(f * math.pi / 2)
    gi = put(fr, gv, gx, gb)
    mask = cone((LENS[0], LENS[1] + bob), 520 - 250, 520 + 250, GROUND + 10)
    dim_with_beam(fr, mask, dark=95, tint_a=55)
    lamp_crew(fr, t, dy=-120)
    if u < 0.5:
        put_text(fr, "...", 520, 1250, 110, opacity=1 - u / 0.5)
    bubble(fr, t, "baboom2", "Oops... I was hogging the spotlight.", mouth_of(bab, bx, GROUND, 0.56, 0.36), (400, 900),
           avoid=[headbox(bab, bx, GROUND), headbox(hero("gavel", "sp", 3), GAV4, GROUND), (650, 440, 1060, 760)],
           head=headbox(bab, bx, GROUND))
    return fr


# ---------------------------------------------------------------- scene 5: SMASH
def shards(fr, t, t0, x, y):
    u = t - t0
    if not (0 <= u < 1.1):
        return
    d = ImageDraw.Draw(fr)
    r = random.Random(9)
    for i in range(16):
        a = r.uniform(0, 2 * math.pi)
        v = r.uniform(300, 800)
        px = x + v * u * math.cos(a)
        py = y + v * u * math.sin(a) + 900 * u * u
        s = r.uniform(12, 30)
        col = [(255, 120, 210), (255, 215, 70), (210, 200, 240)][i % 3]
        d.polygon([(px, py - s), (px + s * 0.7, py), (px, py + s * 0.6), (px - s * 0.6, py)], fill=col)


def scene5(t):
    fr = bgframe(t)
    u = t - SMASH
    gold_lights(fr, t, [130, 400, 880], a=int(70 * ease_out(u / 0.4)))
    bim = hero("buster", "react", 1)
    put(fr, bim, 160, GROUND)
    bab = hero("baboom", "dance", 0)
    put(fr, bab, 450, GROUND)
    # No-Bot tumbles away with the broken lamp stub
    put(fr, S("air-nobots-bsb-1", 300), LAMP[0] + 170 + 900 * u, LAMP[1] + 120 - 700 * u, angle=-220 * u)
    shards(fr, t, SMASH, LENS[0], LENS[1] - 60)
    # Gavel lands
    f = ease_out(u / 0.35)
    gb = GROUND - 520 * (1 - f)
    gv = hero("gavel", "sp", 1) if u < 0.2 else hero("gavel", "sp", 3, flip=True)
    gi = put(fr, gv, GAV4 - 110 + 110 * f, gb)
    if u < 0.45:
        kx = ease_out(u / 0.12)
        burst(fr, LENS[0], LENS[1] - 60, 330 * kx, color=(255, 255, 255), inner=GOLD, rot=t * 2)
        put_text(fr, "SMASH!", 540, 560, 150, scale=kx, fill=(255, 225, 80), angle=-4)
    bubble(fr, t, "buster2", "All together now!", mouth_of(bim, 160, GROUND, 0.52, 0.42), (330, 800),
           avoid=[headbox(bim, 160, GROUND), headbox(bab, 450, GROUND), headbox(gi, GAV4, GROUND), (200, 440, 880, 680)],
           head=headbox(bim, 160, GROUND))
    return fr


# ---------------------------------------------------------------- scene 6: the band plays together
BUS6, BAB6, GAV6 = 215, 540, 835


def tantrum_inset(fr, t, t0, t1, cx=830, cy=560):
    if not (t0 <= t < t1):
        return
    f = ease_out((t - t0) / 0.2) * (1 - ease_out((t - (t1 - 0.3)) / 0.3))
    r = int(160 * f)
    if r <= 10:
        return
    ins = Image.new("RGBA", (2 * r, 2 * r))
    rays(ins, t, (90, 20, 110), (150, 40, 170), cx=r, cy=r)
    put(ins, S("tantrum-vylex-bsb-1", min(int(2.3 * r), 960)), r, int(2.3 * r))
    m = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m)), "L"))
    ImageDraw.Draw(fr).ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(255, 255, 255))
    fr.alpha_composite(ins, (cx - r, cy - r))
    put_text(fr, "CURSES!", cx, cy + r + 50, 72, scale=pop(t, t0 + 0.1) or 0, fill=(255, 150, 230))


def scene6(t):
    fr = bgframe(t)
    k = beat_index(t)
    gold_lights(fr, t, [BUS6, BAB6, GAV6], a=70)
    # No-Bots try to sneak back on stage, the harmony blasts them off
    for i, b in enumerate(BLASTS):
        x0 = 1150 - 60 * i
        if t < b:
            f = ease_out((t - SC6) / 0.6)
            put(fr, S("run-nobots-bsb-1", 280, flip=True), x0 - 170 * f, 1460 + 40 * i)
        elif t < b + 0.8:
            v = t - b
            put(fr, S("run-nobots-bsb-1", 280, flip=True), x0 - 170 + 900 * v, 1460 + 40 * i - 900 * v + 600 * v * v,
                angle=-300 * v)
    bi = hero("buster", "drums", [0, 1, 2, 3][k % 4], 0.86)
    put(fr, bi, BUS6, GROUND + 10 - bounce(t, 8))
    gi = hero("baboom", "guitar", [0, 1, 2, 3][k % 4], 0.92)
    put(fr, gi, BAB6, GROUND - bounce(t, 16))
    gv = hero("gavel", "sp", 3, 0.88, flip=True) if k % 2 == 0 else hero("gavel", "sp", 0, 0.88)
    put(fr, gv, GAV6, GROUND - bounce(t, 10))
    note_stream(fr, t, BAB6, GROUND - 650, GOLD, 1.5, 9, 11, 620)
    for i, b in enumerate(BLASTS):
        sound_rings(fr, BAB6, GROUND - 380, t, b, col=(255, 220, 110), dur=0.55, maxr=800)
        if b <= t < b + 0.55:
            put_text(fr, "BOOM!", 880, 880 - 60 * i, 110, scale=pop(t, b, 0.12) or 0, fill=(255, 225, 80), angle=8)
    if SC6 <= t < SC6 + 0.7:
        put_text(fr, "TOGETHER!", W / 2, 420, 120, scale=pop(t, SC6 + 0.05) or 0, fill=(255, 225, 80))
    tantrum_inset(fr, t, 14.45, SC7 + 0.15, cx=830, cy=520)
    g0 = hero("baboom", "guitar", 1, 0.92)
    heads = [headbox(bi, BUS6, GROUND, 0.42), headbox(g0, BAB6, GROUND), headbox(gv, GAV6, GROUND, 0.5)]
    bubble(fr, t, "baboom3", "Everybody plays their part!", mouth_of(g0, BAB6, GROUND, 0.58, 0.38), (430, 900),
           avoid=heads + [(640, 330, 1020, 760)], head=headbox(g0, BAB6, GROUND))
    return fr


# ---------------------------------------------------------------- scene 7: dance + verse
CARD = (70, 250, W - 70, 730)


def scene7(t):
    fr = bgframe(t)
    k = beat_index(t)
    gold_lights(fr, t, [BUS6, BAB6, GAV6], a=70)
    b = bounce(t, 16)
    bus = hero("buster", "groove", [0, 2][(k // 2) % 2], 0.88)
    put(fr, bus, BUS6, GROUND - b)
    bab = hero("baboom", "dance", [0, 2][(k // 2) % 2], 0.88)
    put(fr, bab, BAB6, GROUND - b)
    gv = hero("gavel", "sp", 3, 0.88, flip=True) if (k // 2) % 2 == 0 else hero("gavel", "sp", 0, 0.88)
    put(fr, gv, GAV6, GROUND - b)
    note_stream(fr, t, 540, 1150, GOLD, 2.0, 6, 21, 300)
    op = ease_out((t - SC7) / 0.3)
    overlay(fr, list(CARD), (35, 28, 110, int(240 * op)), 30)
    put_text(fr, "USE YOUR GIFT TO HELP!", W / 2, 330, 74, opacity=op, fill=(255, 225, 80))
    lines = ["\u201cAs each has received a gift,", "use it to serve", "one another\u201d"]
    for i, s in enumerate(lines):
        put_text(fr, s, W / 2, 440 + i * 80, 72, opacity=op, sw=0, font=BGF)
    put_text(fr, "1 PETER 4:10 (ESV)", W / 2, 685, 54, opacity=op, fill=(255, 215, 50), sw=0, font=BGF)
    g0 = hero("gavel", "sp", 3, 0.88, flip=True)
    heads = [headbox(bus, BUS6, GROUND - 16), headbox(bab, BAB6, GROUND - 16), headbox(g0, GAV6, GROUND - 16, 0.5)]
    bubble(fr, t, "gavel2", "God gave each of us a gift to share!", mouth_of(g0, GAV6, GROUND - 8, 0.48, 0.36), (640, 880),
           avoid=[CARD] + heads, head=headbox(g0, GAV6, GROUND - 8, 0.5))
    return fr


# ---------------------------------------------------------------- end card
LOGO_IM = Image.open(LOGO).convert("RGBA")
LOGO_IM = LOGO_IM.crop(LOGO_IM.getbbox())
LOGO_IM = LOGO_IM.convert("RGBa").resize((820, int(LOGO_IM.height * 820 / LOGO_IM.width)), Image.LANCZOS).convert("RGBA")
ENDBG = Image.new("RGBA", (W, H))
_d = ImageDraw.Draw(ENDBG)
for _i in range(H):
    _f = _i / H
    if _f < 0.6:
        g = _f / 0.6
        c = (int(40 + 150 * g), int(30 + 10 * g), int(110 + 30 * g))
    else:
        g = (_f - 0.6) / 0.4
        c = (int(190 + 60 * g), int(40 + 150 * g), int(140 - 80 * g))
    _d.line([(0, _i), (W, _i)], fill=c)


def endcard(t):
    fr = ENDBG.copy()
    s = ease_out((t - END0) / 0.22)
    if s > 0:
        lg = LOGO_IM.resize((max(1, int(LOGO_IM.width * s)), max(1, int(LOGO_IM.height * s))), Image.LANCZOS)
        fr.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(600 - lg.height / 2)))
    put_text(fr, "JOIN THE SQUAD!", W / 2, 1060, 104, scale=pop(t, END0 + 0.08) or 0, fill=(255, 225, 80))
    put_text(fr, "www.theboomsquad.com", W / 2, 1190, 66, scale=pop(t, END0 + 0.16) or 0)
    if t >= END0 + 0.2:
        f = ease_out((t - END0 - 0.2) / 0.3)
        k = beat_index(t)
        put(fr, hero("baboom", "guitar", [1, 2][k % 2], 0.82), 540, 1900 + 300 * (1 - f))
    return fr


FLASHES = [SKREE, SMASH]
SHAKES = [(SKREE, 28), (bt(14), 8), (bt(16), 8), (bt(18), 8), (SMASH, 26), (BLASTS[0], 12), (BLASTS[1], 12)]
ZOOM_AT = SKREE


def raw(t):
    if t < SC2:
        fr = scene1(t)
    elif t < SC3:
        fr = scene2(t)
    elif t < SC4:
        fr = scene3(t)
    elif t < SMASH:
        fr = scene4(t)
    elif t < SC6:
        fr = scene5(t)
    elif t < SC7:
        fr = scene6(t)
    elif t < END0:
        fr = scene7(t)
    else:
        fr = endcard(t)
    for tc in (SC2, SC3, SC6, SC7, END0):
        if tc - 0.2 <= t < tc + 0.2:
            fr = ring_wipe(fr, t, tc)
    return fr


FRAME0 = None


def frame(i):
    t = i / FPS
    fr = raw(t)
    z = 1.0
    if ZOOM_AT <= t < SC2:
        z = 1.0 + 0.07 * ease_out((t - ZOOM_AT) / 0.2)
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
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                              "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(N):
            p.stdin.write(frame(i).tobytes())
            if i % 60 == 0:
                print("frame", i, flush=True)
        p.stdin.close(); p.wait()
    print("bubble problems:", BAD_GEO[:10], len(BAD_GEO))
