#!/usr/bin/env python3
"""Boom Squad 'Power Power Up' lyric video theme on top of the Christmas Classics engine (render.py).
Swaps the Christmas scenes for bright Boom Squad scenes (rays, sky, city, halftone), drifting confetti,
a Power Power Up album card, logo, and end card. Usage:
  python3 prender.py render 02 out.mp4      python3 prender.py snap 02 10,20 qa/"""
import math, os, random, sys, functools, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R

BASE = os.path.dirname(os.path.abspath(__file__))
R.MUSIC = "/home/claude/boomsquadsocialmedia/music/album-power-power-up/"
R.SONGS = json.load(open(os.path.join(BASE, "pplan.json")))
ALBUM = "POWER POWER UP!"

def WH(): return R.W, R.H

# ---------- album card (original design from Boom Squad assets) ----------
@functools.lru_cache(None)
def album_art():
    S = 1000
    im = rays_static(S, S, (255, 170, 40), (235, 80, 20))
    lg = Image.open(os.path.join(BASE, "logo.png")).convert("RGBA")
    lg = lg.resize((560, int(lg.height * 560 / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, ((S - lg.width) // 2, 40))
    for i, (txt, col) in enumerate([("POWER", R.WHITE), ("POWER UP!", R.GOLD)]):
        t = R.text_img(txt, 132, col, stroke=14)
        if t.width > 900: t = R.scaled(t, 900 / t.width)
        R.paste_c(im, t, S / 2, 350 + i * 132)
    for name, x in [("scout", 220), ("blastcaptain", 500), ("gavel", 785)]:
        sp = R.sprite(name, 410)
        R.paste_c(im, sp, x, S - 14 - sp.height / 2 + 24)
    return im.convert("RGB")

@functools.lru_cache(None)
def cover(sz, radius=22, border=6):
    c = album_art().resize((sz, sz), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (sz, sz), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sz - 1, sz - 1), radius, fill=255)
    c.putalpha(m)
    out = Image.new("RGBA", (sz + border * 2 + 30, sz + border * 2 + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((15, 21, 15 + sz + border * 2, 21 + sz + border * 2), radius + border, fill=(0, 0, 20, 150))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(out).rounded_rectangle((15, 15, 15 + sz + border * 2, 15 + sz + border * 2), radius + border, fill=(255, 255, 255, 255))
    out.alpha_composite(c, (15 + border, 15 + border))
    return out

@functools.lru_cache(None)
def logo(w):
    lg = Image.open(os.path.join(BASE, "logo.png")).convert("RGBA")
    return lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)

# ---------- backgrounds ----------
def radial_wh(w, h, c_center, c_edge, cy=0.45, k=1.15):
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.clip(1 - np.hypot((xx - w / 2) / max(w, h), (yy - h * cy) / max(w, h)) * k * 1.4, 0, 1)[..., None]
    a = np.array(c_edge, float) + (np.array(c_center, float) - np.array(c_edge, float)) * r
    return Image.fromarray(a.astype(np.uint8), "RGB").convert("RGBA")

def rays_static(w, h, cc, ce, n=18, ang=0.0, cy=0.45):
    im = radial_wh(w, h, cc, ce, cy=cy)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cyy = w / 2, h * cy; L = math.hypot(w, h)
    for k in range(n):
        a0 = ang + k * 2 * math.pi / n; a1 = a0 + math.pi / n
        d.polygon([(cx, cyy), (cx + L * math.cos(a0), cyy + L * math.sin(a0)), (cx + L * math.cos(a1), cyy + L * math.sin(a1))], fill=(255, 255, 255, 34))
    im.alpha_composite(lay)
    return im

def vgrad_wh(w, h, c_top, c_bot):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(c_top, float) * (1 - t) + np.array(c_bot, float) * t
    return Image.fromarray(np.repeat(a, w, axis=1).astype(np.uint8), "RGB").convert("RGBA")

def cloud(w):
    h = int(w * 0.45); lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for (x, y, r) in [(0.25, 0.62, 0.22), (0.45, 0.45, 0.28), (0.68, 0.55, 0.24), (0.82, 0.7, 0.16), (0.5, 0.75, 0.25)]:
        d.ellipse((w * (x - r), h * (y - r * 2.1), w * (x + r), h * (y + r * 2.1)), fill=(255, 255, 255, 235))
    return lay

@functools.lru_cache(None)
def scene_base(scene, w, h):
    if scene == "sky":
        im = vgrad_wh(w, h, (40, 150, 255), (150, 225, 255))
        d = ImageDraw.Draw(im)
        sx, sy = w * 0.86, h * 0.16
        g = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((sx - 160, sy - 160, sx + 160, sy + 160), fill=(255, 240, 150, 110))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
        d.ellipse((sx - 85, sy - 85, sx + 85, sy + 85), fill=(255, 225, 70, 255))
        # green hills
        for base, amp, col, seed in [(h * 0.86, 50, (80, 200, 90, 255), 3), (h * 0.93, 35, (50, 170, 70, 255), 8)]:
            rnd = random.Random(seed); ph = [rnd.random() * 6 for _ in range(3)]
            pts = [(x, base - amp * (0.5 * math.sin(x / 300 + ph[0]) + 0.3 * math.sin(x / 130 + ph[1]) + 0.2 * math.sin(x / 70 + ph[2]))) for x in range(0, w + 10, 10)]
            d.polygon(pts + [(w, h), (0, h)], fill=col)
        return im
    if scene == "city":
        im = vgrad_wh(w, h, (60, 30, 140), (255, 120, 90))
        d = ImageDraw.Draw(im); rnd = random.Random(4)
        for _ in range(70):
            x, y, r = rnd.random() * w, rnd.random() * h * 0.45, rnd.uniform(1.2, 3)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 240, 170))
        for layer, (col, hmin, hmax, wincol) in enumerate([((70, 40, 120, 255), 0.25, 0.45, (255, 220, 120, 150)), ((35, 20, 75, 255), 0.15, 0.32, (255, 230, 120, 230))]):
            x = -20
            while x < w:
                bw = rnd.uniform(90, 190); bh = h * rnd.uniform(hmin, hmax); top = h - bh
                d.rectangle((x, top, x + bw, h), fill=col)
                if layer == 1:
                    for wy in range(int(top + 25), h - 20, 46):
                        for wx in range(int(x + 16), int(x + bw - 22), 36):
                            if rnd.random() < 0.55: d.rectangle((wx, wy, wx + 16, wy + 22), fill=wincol)
                x += bw + rnd.uniform(4, 20)
        return im
    if scene == "halftone":
        yy, xx = np.mgrid[0:h, 0:w]
        t = np.clip((xx / w + yy / h) / 2, 0, 1)[..., None]
        a = np.array((0, 200, 210), float) * (1 - t) + np.array((255, 70, 170), float) * t
        im = Image.fromarray(a.astype(np.uint8), "RGB").convert("RGBA")
        lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        step = 44
        for j, y in enumerate(range(0, h + step, step)):
            for x in range((j % 2) * step // 2, w + step, step):
                r = 4 + 10 * (x / w)
                d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 46))
        im.alpha_composite(lay)
        return im
    if scene == "camp":  # Campfire Heroes (Dec 21 2026): starry night, moon, hills, campfire
        im = vgrad_wh(w, h, (18, 22, 70), (70, 40, 120))
        d = ImageDraw.Draw(im); rnd = random.Random(9)
        for _ in range(int(w * h / 9000)):
            x, y, r = rnd.random() * w, rnd.random() * h * 0.62, rnd.uniform(1.0, 2.8)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 220, rnd.randint(150, 255)))
        mx, my, mr = w * 0.70, h * 0.15, min(w, h) * 0.07
        g = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((mx - mr * 2.2, my - mr * 2.2, mx + mr * 2.2, my + mr * 2.2), fill=(255, 245, 190, 70))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
        d = ImageDraw.Draw(im)
        d.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(255, 240, 170, 255))
        d.ellipse((mx - mr * 0.55, my - mr * 1.1, mx + mr * 1.45, my + mr * 0.9), fill=(26, 28, 78, 255))
        for base, amp, col, seed in [(h * 0.80, 45, (30, 70, 70, 255), 5), (h * 0.88, 30, (20, 50, 55, 255), 12)]:
            rnd2 = random.Random(seed); ph = [rnd2.random() * 6 for _ in range(3)]
            pts = [(x, base - amp * (0.5 * math.sin(x / 300 + ph[0]) + 0.3 * math.sin(x / 130 + ph[1]) + 0.2 * math.sin(x / 70 + ph[2]))) for x in range(0, w + 10, 10)]
            d.polygon(pts + [(w, h), (0, h)], fill=col)
        return im
    raise ValueError(scene)

def campfire(im, t, w, h):
    """Small animated campfire, bottom centre. Plain shapes, no outline or halo ring (Rule 2)."""
    cx, by = w / 2, h - min(w, h) * 0.06
    s = min(w, h) / 1080
    g = Image.new("RGBA", (w, h), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    fl = 1 + 0.08 * math.sin(t * 11) + 0.05 * math.sin(t * 17 + 1)
    R0 = 230 * s * fl
    gd.ellipse((cx - R0, by - R0 * 0.9, cx + R0, by + R0 * 0.5), fill=(255, 150, 40, 70))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40 * s)))
    d = ImageDraw.Draw(im, "RGBA")
    for ang in (-0.32, 0.32):
        L, T = 150 * s, 22 * s
        dx, dy = math.cos(ang) * L / 2, math.sin(ang) * L / 2
        nx, ny = -math.sin(ang) * T / 2, math.cos(ang) * T / 2
        d.polygon([(cx - dx - nx, by - dy - ny), (cx + dx - nx, by + dy - ny), (cx + dx + nx, by + dy + ny), (cx - dx + nx, by - dy + ny)], fill=(110, 60, 30, 255))
    for k, (col, hh, ww) in enumerate([((255, 90, 30, 235), 120, 62), ((255, 170, 40, 240), 88, 44), ((255, 235, 120, 245), 52, 24)]):
        H_ = hh * s * (1 + 0.12 * math.sin(t * 9 + k)); Wd = ww * s
        sway = math.sin(t * 6 + k * 1.7) * 8 * s
        pts = []
        for j in range(21):
            u = j / 20; a = math.pi * u
            r = Wd * math.sin(a) ** 0.8
            pts.append((cx - r, by - 6 * s - H_ * (1 - math.cos(a)) / 2 + sway * u))
        pts += [(cx + sway, by - 6 * s - H_)]
        for j in range(20, -1, -1):
            u = j / 20; a = math.pi * u
            r = Wd * math.sin(a) ** 0.8
            pts.append((cx + r, by - 6 * s - H_ * (1 - math.cos(a)) / 2 + sway * u))
        d.polygon(pts, fill=col)
    rnd = random.Random(int(t * 3))
    for i in range(6):
        ph = (t * 0.7 + i / 6) % 1
        x = cx + math.sin(i * 2.3 + t * 2) * 50 * s; y = by - 120 * s - ph * 260 * s
        r = 4 * s * (1 - ph)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 200, 80, int(230 * (1 - ph))))

@functools.lru_cache(None)
def ray_layer(w, h, cy):
    S = int(math.hypot(w, h)) + 40
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); n = 18; c = S / 2
    for k in range(n):
        a0 = k * 2 * math.pi / n; a1 = a0 + math.pi / n
        d.polygon([(c, c), (c + S * math.cos(a0), c + S * math.sin(a0)), (c + S * math.cos(a1), c + S * math.sin(a1))], fill=(255, 255, 255, 38))
    return lay

@functools.lru_cache(None)
def rays_bg(w, h):
    return radial_wh(w, h, (255, 185, 50), (240, 85, 20), cy=0.45)

CONF_COL = [(255, 215, 40), (60, 220, 120), (60, 170, 255), (255, 90, 160), (255, 255, 255)]

@functools.lru_cache(None)
def conf_pts(w, h):
    r = random.Random(21)
    return [(r.random() * w, r.random() * h, r.uniform(5, 11), r.uniform(25, 60), r.random() * 6.28, i % 5) for i in range(55)]

def confetti(im, t, w, h):
    d = ImageDraw.Draw(im, "RGBA")
    for x0, y0, s, sp, ph, ci in conf_pts(w, h):
        y = (y0 - t * sp) % (h + 40) - 20
        x = x0 + math.sin(t * 0.7 + ph) * 18
        a = t * 1.2 + ph
        pts = [(x + s * math.cos(a + k * math.pi / 2), y + s * 0.6 * math.sin(a + k * math.pi / 2)) for k in range(4)]
        d.polygon(pts, fill=CONF_COL[ci] + (200,))

def scene_frame(scene, t, calm=False):
    w, h = WH()
    if scene == "rays":
        im = rays_bg(w, h).copy()
        lay = ray_layer(w, h, 0.45).rotate(t * 4 % 360, Image.BILINEAR)
        im.alpha_composite(lay, (int(w / 2 - lay.width / 2), int(h * 0.45 - lay.height / 2)) if False else (0, 0), (int(lay.width / 2 - w / 2), int(lay.height / 2 - h * 0.45)))
    else:
        im = scene_base(scene, w, h).copy()
        if scene == "sky":
            for i, (y, cw, sp) in enumerate([(0.12, 420, 22), (0.30, 300, 14), (0.20, 360, 18)]):
                c = cloud(cw); x = ((i * 0.37 * (w + cw) + t * sp) % (w + cw)) - cw
                im.alpha_composite(c, (int(x), int(h * y)))
    if scene == "camp":
        campfire(im, t, w, h)
    else:
        confetti(im, t, w, h)
    return im

# ---------- cards ----------
def title_card(t, title, scene):
    W, H = WH()
    im = scene_frame("rays", t + 100)
    R.paste_c(im, R.scaled(logo(520), max(0.02, R.ease_back(t / 0.45))), W / 2, 230)
    lines = title.split("\n"); y = 560 if len(lines) == 1 else 520
    for i, ln in enumerate(lines):
        img = R.text_img(ln.upper(), 140, R.WHITE if i == 0 else R.GOLD)
        R.paste_c(im, R.scaled(img, max(0.02, R.ease_back((t - 0.15 - i * 0.1) / 0.45))), W / 2, y + i * 150)
    sub = R.text_img("THE BOOM SQUAD  |  LYRIC VIDEO", 52, R.WHITE)
    R.paste_c(im, sub, W / 2, y + len(lines) * 150 + 20, alpha=min(1, max(0, (t - 0.5) / 0.3)))
    return im

def end_card(t):
    W, H = WH()
    im = scene_frame("rays", t + 300)
    R.paste_c(im, R.scaled(cover(400), max(0.02, R.ease_back(t / 0.5))), 560, 470)
    rows = [(ALBUM, 96, R.WHITE), ("STREAM IT EVERYWHERE", 66, R.GOLD), ("JOIN THE SQUAD!", 66, R.WHITE), ("theboomsquad.com/start", 46, R.WHITE)]
    ys = [340, 470, 565, 650]
    for i, (txt, s, col) in enumerate(rows):
        img = R.text_img(txt, s, col, fname="Fredoka-Bold.ttf" if "." in txt else "LuckiestGuy.ttf", stroke=6 if "." in txt else None)
        R.paste_c(im, R.scaled(img, max(0.02, R.ease_back((t - 0.2 - i * 0.18) / 0.45))), 1260, ys[i])
    order = ["ratchet", "scout", "blastcaptain", "gavel", "buster"]
    for k, (n, x) in enumerate(zip(order, [620, 820, 1010, 1200, 1390])):
        p = R.ease_back((t - 0.6 - k * 0.12) / 0.45)
        if p <= 0: continue
        if R.BEATS and getattr(R, "SONG_DUR", None):
            sp = R.dance_sprite(n, 250, R.SONG_DUR + t, k); bob = 0
        else:
            sp = R.sprite(n, 250); bob = abs(math.sin(t * 4 + k)) * 8
        R.paste_c(im, sp, x, 1010 - sp.height / 2 + 24 - bob + (1 - p) * 300)
    if t > R.OUTRO - 0.5:
        im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (t - (R.OUTRO - 0.5)) / 0.5))))
    return im

# small logo top-left during the song, cover top-right
_orig_song_frame = R.Song.song_frame
def song_frame(self, st):
    im = _orig_song_frame(self, st)
    R.paste_c(im, logo(230), 170, 100)
    return im

R.scene_frame = scene_frame; R.cover = cover; R.title_card = title_card; R.end_card = end_card
R.Song.song_frame = song_frame
R.BASE = BASE

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "snap":
        s = R.Song(sys.argv[2]); od = sys.argv[4]; os.makedirs(od, exist_ok=True)
        for t in [float(x) for x in sys.argv[3].split(",")]:
            s.frame(t).convert("RGB").save(f"{od}/{sys.argv[2]}_{t:07.2f}.jpg", quality=88)
    elif cmd == "render":
        s, tmp = R.render(sys.argv[2], sys.argv[3]); R.mux(s, tmp, sys.argv[3]); print("done", sys.argv[3])
    elif cmd == "cover":
        album_art().save(sys.argv[2], quality=92)
