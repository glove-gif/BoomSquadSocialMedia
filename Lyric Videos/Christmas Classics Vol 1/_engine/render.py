#!/usr/bin/env python3
"""Boom Squad 'Christmas Classics, Vol. 1' full-length lyric video renderer (16:9, PIL + ffmpeg)."""
import json, math, os, random, subprocess, sys, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
BASE = os.path.dirname(os.path.abspath(__file__))
FONTS = "/tmp/claude-0/fonts/"
MUSIC = "/home/claude/repo/music/christmas-classics-vol-1/"
INTRO, OUTRO = 2.0, 5.0
INK = (22, 18, 58, 255)
GOLD = (255, 212, 40, 255)
WHITE = (255, 255, 255, 255)

SONGS = json.load(open(os.path.join(BASE, "plan.json")))

# ---------------- helpers ----------------
def ease_back(x):
    x = min(max(x, 0.0), 1.0); c1 = 1.7; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

@functools.lru_cache(None)
def font(name, size, wght=None):
    f = ImageFont.truetype(FONTS + name, size)
    if wght:
        f.set_variation_by_axes([wght])
    return f

@functools.lru_cache(4096)
def text_img(txt, size, fill, fname="LuckiestGuy.ttf", stroke=None, wght=None, shadow=True, ink=INK):
    f = font(fname, size, wght)
    sw = stroke if stroke is not None else max(4, size // 10)
    bb = f.getbbox(txt, stroke_width=sw)
    pad = sw + 12
    im = Image.new("RGBA", (bb[2] - bb[0] + pad * 2 + 8, bb[3] - bb[1] + pad * 2 + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ox, oy = pad - bb[0], pad - bb[1]
    if shadow:
        d.text((ox + size // 16, oy + size // 12), txt, font=f, fill=(5, 5, 30, 140), stroke_width=sw, stroke_fill=(5, 5, 30, 140))
    d.text((ox, oy), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=ink)
    return im

def paste_c(dst, im, cx, cy, alpha=1.0):
    if alpha <= 0.01: return
    if alpha < 0.999:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = int(round(cx - im.width / 2)), int(round(cy - im.height / 2))
    dst.alpha_composite(im, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))

def scaled(im, s):
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)

# ---------------- art: cover + sprites ----------------
@functools.lru_cache(None)
def cover(sz, radius=22, border=6):
    c = Image.open(os.path.join(BASE, "cover.png")).convert("RGB").resize((sz, sz), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (sz, sz), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sz - 1, sz - 1), radius, fill=255)
    c.putalpha(m)
    out = Image.new("RGBA", (sz + border * 2 + 30, sz + border * 2 + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((15, 21, 15 + sz + border * 2, 21 + sz + border * 2), radius + border, fill=(0, 0, 20, 150))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(out).rounded_rectangle((15, 15, 15 + sz + border * 2, 15 + sz + border * 2), radius + border, fill=(255, 255, 255, 255))
    out.alpha_composite(c, (15 + border, 15 + border))
    return out

SPRITES = {"scout": "dance-scout-bsb-0.png", "blastcaptain": "dance-blastcaptain-bsb-0.png", "gavel": "dance-gavel-bsb-1.png",
           "buster": "dance-buster-bsb-2.png", "ratchet": "dance-ratchet-bsb-3.png"}
# Heights by NOSE line (STYLE-NOTES Dec 17 2026): Blast Captain 1.3x the kids, Gavel a bit taller than the kids,
# Buster/Baboom 1.0, Scout shorter, Ratchet shortest. Values are bbox-height multipliers derived from measured nose lines.
HSCALE = {"blastcaptain": 1.0, "buster": 0.880, "gavel": 0.867, "scout": 0.773, "ratchet": 0.679}

@functools.lru_cache(None)
def sprite(name, h):
    # Rule 2 (Dec 20 2026): load only through sprite_layer (clean single outline, premultiplied resize,
    # no engine stroke or drop shadow). Transparent 24 px pad kept so layout offsets stay the same.
    import sys as _s; _s.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
    from sprite_layer import load_character
    hh = int(h * HSCALE[name])
    im = load_character(os.path.join(BASE, "spr", SPRITES[name]), height=hh)
    pad = 24
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    out.alpha_composite(im, (pad, pad))
    return out

# ---------------- Rule 3 (Aaron, Dec 21 2026): sprites move to the beat ----------------
# Cycle the 4 dance frames of the SAME character, swapping pose every 2 beats, with a small squash on
# every beat. Frame k height = calibrated height x (bbox_k / bbox_ref) so every pose keeps the same scale.
BEATS = []
def set_beats(key):
    global BEATS
    p = os.path.join(BASE, "beats", key + ".json")
    BEATS = json.load(open(p))["beats"] if os.path.exists(p) else []
    if len(BEATS) > 8:  # continue the grid past the song so end cards keep dancing
        d = (BEATS[-1] - BEATS[-9]) / 8
        BEATS = BEATS + [BEATS[-1] + d * (k + 1) for k in range(int(20 / d))]

@functools.lru_cache(None)
def _bbox_h(fname):
    im = Image.open(os.path.join(BASE, "spr", fname)); bb = im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
    return bb[3] - bb[1]

@functools.lru_cache(None)
def frame_sprite(name, h, k):
    fname = f"dance-{name}-bsb-{k}.png"
    if not os.path.exists(os.path.join(BASE, "spr", fname)): return sprite(name, h)
    import sys as _s; _s.path.insert(0, "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools")
    from sprite_layer import load_character
    hh = int(h * HSCALE[name] * _bbox_h(fname) / _bbox_h(SPRITES[name]))
    im = load_character(os.path.join(BASE, "spr", fname), height=hh)
    pad = 24
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    out.alpha_composite(im, (pad, pad))
    return out

SEQ = [0, 1, 2, 3]
def dance_sprite(name, h, st, seed=0):
    """Pose for song time st: swap every 2 beats, squash on each beat (feet stay planted when pasted by height)."""
    if not BEATS: return sprite(name, h)
    import bisect
    i = bisect.bisect_right(BEATS, st) - 1
    if i < 0: return frame_sprite(name, h, SEQ[seed % 4])
    k = SEQ[(i // 2 + seed) % 4]
    sp = frame_sprite(name, h, k)
    dt = st - BEATS[i]
    q = math.exp(-dt * 9.0) * 0.06
    if q < 0.004: return sp
    return sp.resize((int(sp.width * (1 + q * 0.6)), int(sp.height * (1 - q))), Image.BILINEAR)

# ---------------- backgrounds ----------------
def radial(c_center, c_edge, cy=0.45, k=1.15):
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.clip(1 - np.hypot((xx - W / 2) / W, (yy - H * cy) / H) * k, 0, 1)[..., None]
    a = np.array(c_edge, float) + (np.array(c_center, float) - np.array(c_edge, float)) * r
    return Image.fromarray(a.astype(np.uint8), "RGB").convert("RGBA")

def vgrad(c_top, c_bot):
    t = np.linspace(0, 1, H)[:, None, None]
    a = np.array(c_top, float) * (1 - t) + np.array(c_bot, float) * t
    a = np.repeat(a, W, axis=1)
    return Image.fromarray(a.astype(np.uint8), "RGB").convert("RGBA")

def hills(img, col, base_y, amp, seed, snowcap=True):
    rnd = random.Random(seed)
    ph = [rnd.random() * 6 for _ in range(3)]
    pts = [(x, base_y - amp * (0.5 * math.sin(x / 300 + ph[0]) + 0.3 * math.sin(x / 130 + ph[1]) + 0.2 * math.sin(x / 70 + ph[2]))) for x in range(0, W + 10, 10)]
    d = ImageDraw.Draw(img)
    d.polygon(pts + [(W, H), (0, H)], fill=col)

def tree_layer(x, base, h):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((x - h * 0.05, base - h * 0.1, x + h * 0.05, base), fill=(90, 50, 25, 255))
    tiers = 4
    for i in range(tiers):
        top = base - h * (0.1 + 0.9 * (i + 1) / tiers) - h * 0.05
        bot = base - h * 0.1 - h * 0.9 * i / tiers * 0.85
        half = h * 0.42 * (1 - i / (tiers + 0.6))
        d.polygon([(x, top), (x - half, bot), (x + half, bot)], fill=(20, 110 - i * 6, 55, 255), outline=(10, 60, 30, 255))
    # garland
    rnd = random.Random(int(x))
    for i in range(tiers):
        y = base - h * 0.1 - h * 0.9 * i / tiers * 0.85 - h * 0.08
        half = h * 0.36 * (1 - i / (tiers + 0.6))
        d.arc((x - half, y - h * 0.08, x + half, y + h * 0.06), 20, 160, fill=(250, 215, 80, 255), width=6)
    star_pts = []
    sy = base - h * 1.05
    for k in range(10):
        r = h * 0.075 if k % 2 == 0 else h * 0.032
        a = -math.pi / 2 + k * math.pi / 5
        star_pts.append((x + r * math.cos(a), sy + r * math.sin(a)))
    d.polygon(star_pts, fill=(255, 220, 60, 255), outline=(200, 140, 20, 255))
    return lay

def stable_layer():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    col = (12, 10, 34, 255)
    cx, base = W / 2, H - 20
    d.polygon([(cx - 330, base), (cx - 330, base - 190), (cx, base - 330), (cx + 330, base - 190), (cx + 330, base)], fill=col)
    d.rectangle((cx - 120, base - 150, cx + 120, base), fill=(60, 40, 20, 255))
    # warm glow in the doorway
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    g.ellipse((cx - 220, base - 240, cx + 220, base + 120), fill=(255, 190, 90, 120))
    lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
    d = ImageDraw.Draw(lay)
    d.rectangle((cx - 110, base - 140, cx + 110, base), fill=(255, 196, 110, 255))
    # manger
    d.polygon([(cx - 70, base - 60), (cx + 70, base - 60), (cx + 50, base - 20), (cx - 50, base - 20)], fill=(120, 72, 30, 255))
    d.line([(cx - 60, base - 20), (cx - 80, base)], fill=(120, 72, 30, 255), width=8)
    d.line([(cx + 60, base - 20), (cx + 80, base)], fill=(120, 72, 30, 255), width=8)
    d.ellipse((cx - 40, base - 82, cx + 40, base - 52), fill=(255, 245, 225, 255))
    return lay

def make_star():
    S = 900
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = S / 2
    for k in range(16):
        a = k * math.pi / 8; L = S * (0.48 if k % 2 == 0 else 0.3)
        w = 0.035
        d.polygon([(c, c), (c + L * math.cos(a - w), c + L * math.sin(a - w)), (c + L * math.cos(a + w), c + L * math.sin(a + w))], fill=(255, 240, 190, 70))
    lay = lay.filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(lay)
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((c - 120, c - 120, c + 120, c + 120), fill=(255, 235, 170, 150))
    lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    pts = []
    for k in range(8):
        r = 70 if k % 2 == 0 else 16
        a = -math.pi / 2 + k * math.pi / 4
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    ImageDraw.Draw(lay).polygon(pts, fill=(255, 252, 235, 255))
    return lay

STAR = None
_rs = random.Random(11)
STARS_BG = [(_rs.random() * W, _rs.random() * H * 0.7, _rs.uniform(1.2, 3.2), _rs.random() * 6.28) for i in range(140)]

@functools.lru_cache(None)
def scene_base(scene):
    if scene == "snow":
        im = vgrad((10, 18, 58), (40, 60, 120))
        d = ImageDraw.Draw(im)
        for x, y, r, p in STARS_BG[:90]: d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 160))
        d.ellipse((1500, 150, 1640, 290), fill=(250, 248, 225, 255))
        hills(im, (205, 220, 245, 255), 880, 70, 3)
        hills(im, (235, 243, 255, 255), 960, 50, 7)
        for tx, s in [(180, 230), (330, 170), (1750, 210), (1610, 150)]:
            im.alpha_composite(tree_layer(tx, 985, s))
        return im
    if scene == "lights":
        im = radial((170, 22, 34), (52, 4, 14), cy=0.5)
        bok = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(bok); rnd = random.Random(5)
        for _ in range(45):
            x, y, r = rnd.random() * W, rnd.random() * H, rnd.uniform(20, 70)
            c = rnd.choice([(255, 200, 80), (255, 120, 120), (120, 255, 160), (255, 255, 255)])
            d.ellipse((x - r, y - r, x + r, y + r), fill=c + (38,))
        im.alpha_composite(bok.filter(ImageFilter.GaussianBlur(6)))
        return im
    if scene == "tree":
        im = radial((18, 110, 60), (3, 32, 18), cy=0.5)
        # soft rolling snow drift instead of a flat white floor strip (Dec 23 2026)
        hills(im, (196, 214, 238, 255), H - 26, 22, 5)
        hills(im, (232, 240, 252, 255), H - 12, 14, 8)
        im.alpha_composite(tree_layer(250, 1040, 640))
        im.alpha_composite(tree_layer(1680, 1040, 560))
        return im
    if scene == "star":
        im = vgrad((6, 8, 34), (34, 28, 78))
        d = ImageDraw.Draw(im)
        for x, y, r, p in STARS_BG: d.ellipse((x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7), fill=(255, 255, 240, 150))
        hills(im, (16, 14, 44, 255), 1000, 40, 9)
        im.alpha_composite(stable_layer())
        return im
    raise ValueError(scene)

# ornaments on tree (twinkle) positions
def tree_twinkle(base, t):
    d = ImageDraw.Draw(base, "RGBA"); rnd = random.Random(3)
    for tx, ty, h in [(250, 1040, 640), (1680, 1040, 560)]:
        for i in range(16):
            fy = rnd.uniform(0.2, 0.9); y = ty - h * 0.1 - h * 0.85 * fy
            half = h * 0.4 * (1 - fy * 0.85) * 0.8
            x = tx + rnd.uniform(-half, half)
            c = BULBS[i % 5]; on = 0.5 + 0.5 * math.sin(t * 3.2 + i * 1.9)
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=tuple(int(v * (0.55 + 0.45 * on)) for v in c) + (255,), outline=(20, 20, 20, 255), width=2)

BULBS = [(230, 40, 50), (40, 200, 90), (255, 205, 50), (70, 150, 255), (255, 130, 40)]

@functools.lru_cache(None)
def bulb_glow(ci, lvl):
    c = BULBS[ci]; s = 90
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((15, 15, s - 15, s - 15), fill=c + (int(40 + 150 * lvl / 4),))
    return im.filter(ImageFilter.GaussianBlur(12))

def wire_y(x, y0, amp):
    return y0 + amp * math.sin(x / W * math.pi * 3.0)

@functools.lru_cache(None)
def wire_layer(y0, amp):
    lay = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line([(x, wire_y(x, 60, amp)) for x in range(-20, W + 30, 8)], fill=(18, 36, 18, 255), width=5)
    return lay, y0 - 60

def lights(base, t, y0=58, amp=26, speed=4.0):
    lay, oy = wire_layer(y0, amp)
    base.alpha_composite(lay, (0, oy))
    d = ImageDraw.Draw(base)
    for i, x in enumerate(range(30, W, 96)):
        y = wire_y(x, y0, amp) + 20
        ci = i % 5; on = 0.5 + 0.5 * math.sin(t * speed + i * 1.7)
        lvl = int(on * 4)
        g = bulb_glow(ci, lvl); base.alpha_composite(g, (int(x - 45), int(y - 40)))
        c = BULBS[ci]; k = 0.6 + 0.4 * on
        d.rounded_rectangle((x - 12, y - 14, x + 12, y + 22), 11, fill=tuple(int(v * k) for v in c) + (255,), outline=(20, 20, 20, 255), width=2)
        d.rectangle((x - 7, y - 23, x + 7, y - 12), fill=(196, 186, 140, 255))

rnd0 = random.Random(7)
SNOW = [(rnd0.random() * W, rnd0.random() * H, rnd0.uniform(2, 6.5), rnd0.uniform(30, 90), rnd0.random() * 6.28) for _ in range(150)]

def snow(base, t, n=150, speed=1.0):
    d = ImageDraw.Draw(base, "RGBA")
    for x0, y0, r, sp, ph in SNOW[:n]:
        y = (y0 + t * sp * speed * (r / 4)) % (H + 20) - 10
        x = (x0 + math.sin(t * 0.9 + ph) * 22) % W
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(110 + r * 20)))

def star_overlay(base, t):
    global STAR
    if STAR is None: STAR = make_star()
    s = 0.62 + 0.03 * math.sin(t * 1.6)
    st = scaled(STAR.rotate(t * 4 % 360, Image.BILINEAR), s)
    paste_c(base, st, W / 2, 175)

def scene_frame(scene, t, calm=False):
    im = scene_base(scene).copy()
    if scene == "star":
        star_overlay(im, t)
    if scene == "tree":
        tree_twinkle(im, t)
    if scene in ("lights", "tree", "snow"):
        lights(im, t, speed=2.0 if calm else 4.0)
    snow(im, t, n=90 if calm else (150 if scene != "star" else 70), speed=0.6 if calm else 1.0)
    return im

# ---------------- lyrics ----------------
def wrap_words(words, size, maxw):
    f = font("LuckiestGuy.ttf", size); sp = f.getlength(" ")
    lens = [f.getlength(w) for w in words]
    if sum(lens) + sp * (len(words) - 1) <= maxw: return [list(range(len(words)))]
    best = None
    for k in range(1, len(words)):
        a = sum(lens[:k]) + sp * (k - 1); b = sum(lens[k:]) + sp * (len(words) - k - 1)
        if a <= maxw and b <= maxw:
            m = max(a, b)
            if best is None or m < best[0]: best = (m, k)
    if best: return [list(range(best[1])), list(range(best[1], len(words)))]
    return None

class Lyrics:
    def __init__(self, lines, size=104, maxw=1120, cy=470):
        self.lines = lines; self.size = size; self.maxw = maxw; self.cy = cy
        for i, l in enumerate(lines):
            nxt = lines[i + 1]["start"] if i + 1 < len(lines) else 1e9
            l["show_from"] = l["start"] - 0.45
            if i > 0: l["show_from"] = max(l["show_from"], lines[i - 1]["start"] + 0.2)
            l["show_to"] = min(max(l["end"] + 1.2, l["start"] + 1.6), nxt - 0.45)
            if l["show_to"] < l["end"] + 0.1: l["show_to"] = min(l["end"] + 0.1, nxt - 0.05)
            l["disp"] = [w["w"].upper() for w in l["words"]]
            s = size
            while True:
                rows = wrap_words(l["disp"], s, maxw)
                if rows is not None: break
                s -= 6
            l["size"], l["rows"] = s, rows

    def active(self, t):
        for i, l in enumerate(self.lines):
            if l["show_from"] <= t < l["show_to"]: return i
        return None

    def draw(self, frame, t):
        i = self.active(t)
        if i is None: return
        l = self.lines[i]; size, rows = l["size"], l["rows"]
        f = font("LuckiestGuy.ttf", size); sp = f.getlength(" ") + size * 0.1
        lh = size * 1.18
        top = self.cy - lh * (len(rows) - 1) / 2
        appear = t - l["show_from"]
        fade = min(1.0, (l["show_to"] - t) / 0.2)
        for ri, row in enumerate(rows):
            widths = [f.getlength(l["disp"][k]) for k in row]
            total = sum(widths) + sp * (len(row) - 1)
            x = W / 2 - total / 2
            for j, k in enumerate(row):
                w = l["words"][k]; st, en = w["start"], w["end"]
                sung = t >= st - 0.03
                active = st - 0.03 <= t < max(en, st + 0.25)
                img = text_img(l["disp"][k], size, GOLD if sung else WHITE)
                pop = ease_back((appear - k * 0.012) / 0.26)
                sc = max(0.02, pop); dy = 0
                if active:
                    ph = min(1.0, (t - st + 0.03) / 0.24)
                    sc *= 1.0 + 0.12 * math.sin(math.pi * ph)
                    dy = -size * 0.10 * math.sin(math.pi * ph)
                if abs(sc - 1) > 0.004: img = scaled(img, sc)
                paste_c(frame, img, x + widths[j] / 2 + 4, top + ri * lh + dy, alpha=fade * min(1, max(0, pop * 1.5)))
                x += widths[j] + sp
        nxt = self.lines[i + 1] if i + 1 < len(self.lines) else None
        if nxt is not None and nxt["start"] - t < 5 and fade > 0.4:
            ns = int(size * 0.5)
            s = " ".join(nxt["disp"])
            img = text_img(s, ns, (230, 236, 255, 255), stroke=max(3, ns // 10))
            pm = getattr(self, "prev_max", 1060)
            if img.width > pm: img = scaled(img, pm / img.width)
            paste_c(frame, img, W / 2, top + lh * (len(rows) - 1) + size * 1.05, alpha=0.7 * fade)

# ---------------- characters ----------------
SLOTS = [(250, 1030), (1670, 1030)]
def characters(frame, t, events, h=400):
    for ev in events:
        t0, t1, names = ev
        if t < t0 - 0.1 or t > t1 + 0.6: continue
        for si, name in enumerate(names[:2]):
            pin = ease_back((t - t0 - si * 0.15) / 0.5)
            pout = ease(min(1, max(0, (t - t1) / 0.45)))
            if pin <= 0: continue
            sp = dance_sprite(name, h, t, si * 2 + len(name) % 3) if BEATS else sprite(name, h)
            bob = abs(math.sin((t - t0) * 2 * math.pi * 0.9 + si)) * 14 if not BEATS else 0
            cx, by = SLOTS[si]
            y_off = (1 - pin) * (sp.height + 60) + pout * (sp.height + 80)
            tilt = 3 * math.sin((t - t0) * 3.0 + si)
            img = sp.rotate(tilt, Image.BILINEAR, expand=False) if abs(tilt) > 0.3 else sp
            paste_c(frame, img, cx, by - sp.height / 2 + 24 - bob + y_off)

# ---------------- cards ----------------
def title_card(t, title, scene):
    im = scene_frame("lights", t + 100)
    p = t / 0.45
    c = cover(300); sc = ease_back(p)
    paste_c(im, scaled(c, max(0.02, sc)), W / 2, 330)
    lines = title.split("\n")
    y = 640 if len(lines) == 1 else 600
    for i, ln in enumerate(lines):
        img = text_img(ln.upper(), 118, WHITE)
        paste_c(im, scaled(img, max(0.02, ease_back((t - 0.15 - i * 0.1) / 0.45))), W / 2, y + i * 130)
    sub = text_img("THE BOOM SQUAD  |  LYRIC VIDEO", 52, GOLD)
    paste_c(im, sub, W / 2, y + len(lines) * 130 + 10, alpha=min(1, max(0, (t - 0.5) / 0.3)))
    if t > 1.7:
        im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * min(1, (t - 1.7) / 0.3) * 0.0))))
    return im

def end_card(t):
    im = scene_frame("lights", t + 300)
    c = cover(400); paste_c(im, scaled(c, max(0.02, ease_back(t / 0.5))), 560, 470)
    rows = [("CHRISTMAS CLASSICS,", 92, WHITE), ("VOL. 1", 92, WHITE), ("STREAM IT EVERYWHERE", 64, GOLD), ("JOIN THE SQUAD!", 64, WHITE)]
    ys = [330, 440, 580, 670]
    for i, (txt, s, col) in enumerate(rows):
        a = ease_back((t - 0.2 - i * 0.18) / 0.45)
        paste_c(im, scaled(text_img(txt, s, col), max(0.02, a)), 1260, ys[i])
    order = ["ratchet", "scout", "blastcaptain", "gavel", "buster"]
    xs = [620, 820, 1010, 1200, 1390]
    for k, (n, x) in enumerate(zip(order, xs)):
        p = ease_back((t - 0.6 - k * 0.12) / 0.45)
        if p <= 0: continue
        sp = sprite(n, 250)
        paste_c(im, sp, x, 1010 - sp.height / 2 + 24 - abs(math.sin(t * 4 + k)) * 8 + (1 - p) * 300)
    if t > OUTRO - 0.5:
        im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (t - (OUTRO - 0.5)) / 0.5))))
    return im

# ---------------- main frame ----------------
class Song:
    def __init__(self, key):
        self.p = SONGS[key]; self.key = key
        self.dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", MUSIC + self.p["file"]]).decode())
        L = json.load(open(os.path.join(BASE, "ly", key + ".json")))["lines"]
        self.ly = Lyrics(L)
        self.scenes = self.p["scenes"]; self.events = self.p["chars"]
        self.calm = self.p.get("calm", False)
        set_beats(key); globals()["SONG_DUR"] = self.dur
        self.total = INTRO + self.dur + OUTRO

    def scene_at(self, st):
        cur = self.scenes[0][1]; tprev = None
        for i, (ts, sc) in enumerate(self.scenes):
            if st >= ts: cur = sc; idx = i
        return idx

    def frame(self, t):
        if t < INTRO:
            im = title_card(t, self.p["title_card"], None)
            if t > INTRO - 0.35:  # dissolve into first scene
                nxt = self.song_frame(0.0)
                im = Image.blend(im, nxt, (t - (INTRO - 0.35)) / 0.35)
            return im
        st = t - INTRO
        if st > self.dur:
            e = st - self.dur
            im = end_card(e)
            if e < 0.4:
                im = Image.blend(self.song_frame(self.dur), im, e / 0.4)
            return im
        return self.song_frame(st)

    def song_frame(self, st):
        idx = self.scene_at(st)
        ts, sc = self.scenes[idx]
        im = scene_frame(sc, st, self.calm)
        if idx > 0 and st - ts < 0.7:
            prev = scene_frame(self.scenes[idx - 1][1], st, self.calm)
            im = Image.blend(prev, im, ease((st - ts) / 0.7))
        # cover top-right, below the lights
        paste_c(im, cover(150), W - 150, 240)
        characters(im, st, self.events)
        self.ly.draw(im, st)
        return im

def render(key, out, t0=None, t1=None, workers=int(os.environ.get("RW", "2"))):
    s = Song(key)
    n = int(round(s.total * FPS))
    a = 0 if t0 is None else int(t0 * FPS); b = n if t1 is None else int(t1 * FPS)
    tmp = out + ".video.mp4"
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    from multiprocessing import Pool
    with Pool(workers, initializer=_init, initargs=(key,)) as pool:
        for k, buf in enumerate(pool.imap(_frame_bytes, range(a, b), chunksize=8)):
            p.stdin.write(buf)
            if k % 300 == 0: print(key, k, b - a, flush=True)
    p.stdin.close(); p.wait()
    return s, tmp

_S = None
def _init(key):
    global _S; _S = Song(key)
def _frame_bytes(k):
    return _S.frame(k / FPS).convert("RGB").tobytes()

def mux(s, tmp, out):
    src = MUSIC + s.p["file"]
    # two-pass loudnorm to -14 LUFS, TP -1, audio delayed by INTRO, padded to video length
    pre = f"adelay={int(INTRO*1000)}|{int(INTRO*1000)},apad=whole_dur={s.total}"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", src, "-af", pre + ",loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-nostdin", "-y", "-i", tmp, "-i", src, "-filter_complex", f"[1:a]{pre},{ln},aresample=48000[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{s.total:.3f}", "-movflags", "+faststart", out], check=True)
    os.remove(tmp)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "snap":  # snap KEY t1,t2,... outdir
        s = Song(sys.argv[2]); od = sys.argv[4]; os.makedirs(od, exist_ok=True)
        for t in [float(x) for x in sys.argv[3].split(",")]:
            s.frame(t).convert("RGB").save(f"{od}/{sys.argv[2]}_{t:07.2f}.jpg", quality=88)
    elif cmd == "render":
        key, out = sys.argv[2], sys.argv[3]
        s, tmp = render(key, out)
        mux(s, tmp, out); print("done", out)
