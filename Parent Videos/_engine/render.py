import math, os, sys, subprocess, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
B = "/home/claude/bsb"
FT = B + "/fonts/LuckiestGuy-Regular.ttf"
FB = B + "/fonts/Baloo2[wght].ttf"
SP = B + "/sprites"

NAVY = (14, 22, 58); BLUE = (30, 136, 229); YEL = (255, 212, 0); WHITE = (255, 255, 255); GREEN = (60, 200, 90)

_font_cache = {}
def font(path, size, wght=None):
    k = (path, size, wght)
    if k not in _font_cache:
        f = ImageFont.truetype(path, size)
        if wght:
            try: f.set_variation_by_axes([wght])
            except Exception: pass
        _font_cache[k] = f
    return _font_cache[k]

def ease(t):  # easeOutCubic
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def ease_io(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

# ---------- sprites ----------
HEIGHT_FACTOR = {"blastcaptain": 1.30, "baboom": 1.0, "buster": 1.0, "scout": 0.98, "gavel": 1.0, "bebot": 0.90, "ratchet": 0.84}
POSE = {h: "dance-%s-bsb-0" % h for h in HEIGHT_FACTOR}
POSE["bebot"] = "base-bebot-bsb-0"
NAMES = {"blastcaptain": "BLAST CAPTAIN", "baboom": "BABOOM", "buster": "BUSTER", "bebot": "BEBOT", "scout": "SCOUT", "gavel": "GAVEL", "ratchet": "RATCHET"}
_spr = {}
def sprite(hero, kid_h):
    k = (hero, kid_h)
    if k not in _spr:
        im = Image.open(f"{SP}/{POSE[hero]}.png").convert("RGBA")
        im = im.crop(im.getbbox())
        th = int(kid_h * HEIGHT_FACTOR[hero])
        _spr[k] = im.convert("RGBa").resize((int(im.width * th / im.height), th), Image.LANCZOS).convert("RGBA")  # premultiplied: no dark fringe
    return _spr[k]

def paste_sprite(img, hero, kid_h, cx, bottom, alpha=1.0):
    s = sprite(hero, kid_h)
    if alpha < 1:
        s = s.copy(); a = s.split()[3].point(lambda v: int(v * alpha)); s.putalpha(a)
    img.alpha_composite(s, (int(cx - s.width / 2), int(bottom - s.height)))

# ---------- background ----------
_bg = {}
def background(theme):
    if theme in _bg: return _bg[theme]
    top, bot = {"blue": ((10, 18, 52), (24, 92, 190)), "night": ((8, 10, 34), (40, 30, 90)), "warm": ((26, 20, 60), (200, 110, 40))}[theme]
    g = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / (H - 1); g.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    g = g.resize((W, H)).convert("RGBA")
    _bg[theme] = g
    return g

def rays(img, t, color=(255, 255, 255), strength=22, cx=540, cy=760):
    # slow, smooth rotating light rays (no pulsing)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ang0 = t * 6.0
    R = 2200
    for i in range(12):
        a = math.radians(ang0 + i * 30); b = a + math.radians(11)
        d.polygon([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a)), (cx + R * math.cos(b), cy + R * math.sin(b))], fill=color + (strength,))
    img.alpha_composite(lay)

def sparkles(img, t, seed=3, n=26):
    d = ImageDraw.Draw(img)
    import random
    rnd = random.Random(seed)
    for i in range(n):
        x0 = rnd.uniform(0, W); y0 = rnd.uniform(0, H); sp = rnd.uniform(20, 60); r = rnd.uniform(2, 5)
        y = (y0 - t * sp) % H
        a = int(90 + 60 * rnd.random())
        d.ellipse([x0 - r, y - r, x0 + r, y + r], fill=(255, 255, 255, a))

# ---------- text ----------
def wrap(text, f, maxw, d):
    words = text.split(); lines = []; cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) <= maxw or not cur: cur = test
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def balanced(text, f, maxw, d):
    # balance row widths (Aaron's rule)
    lines = wrap(text, f, maxw, d)
    if len(lines) < 2: return lines
    words = text.split(); n = len(lines)
    best = lines; bestscore = 1e9
    lo, hi = 200, maxw
    for mw in range(int(maxw * 0.5), int(maxw) + 1, 10):
        ls = wrap(text, f, mw, d)
        if len(ls) != n: continue
        ws = [d.textlength(l, font=f) for l in ls]
        sc = max(ws) - min(ws)
        if sc < bestscore: bestscore = sc; best = ls
    return best

def text_block(img, text, y, size, fpath=FT, color=WHITE, stroke=8, stroke_color=NAVY, maxw=920, alpha=1.0, dy=0, wght=None, line_gap=1.08, shadow=True):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = font(fpath, size, wght)
    if fpath == FT: text = text.upper()
    lines = balanced(text, f, maxw, d)
    lh = int(size * line_gap)
    yy = y + dy
    for ln in lines:
        tw = d.textlength(ln, font=f); x = (W - tw) / 2
        if shadow:
            d.text((x + 5, yy + 7), ln, font=f, fill=(0, 0, 0, 110), stroke_width=stroke, stroke_fill=(0, 0, 0, 110))
        d.text((x, yy), ln, font=f, fill=color, stroke_width=stroke, stroke_fill=stroke_color)
        yy += lh
    if alpha < 1:
        a = lay.split()[3].point(lambda v: int(v * alpha)); lay.putalpha(a)
    img.alpha_composite(lay)
    return yy

def card(img, box, fill=(255, 255, 255, 235), radius=40, alpha=1.0, outline=YEL, ow=8):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0 + 8, y0 + 12, x1 + 8, y1 + 12), radius, fill=(0, 0, 0, 90))
    d.rounded_rectangle(box, radius, fill=fill, outline=outline, width=ow)
    if alpha < 1:
        a = lay.split()[3].point(lambda v: int(v * alpha)); lay.putalpha(a)
    img.alpha_composite(lay)

def wordmark(img, y, alpha=1.0, size=110):
    text_block(img, "THE BOOM SQUAD", y, size, color=YEL, stroke=10, stroke_color=NAVY, alpha=alpha)

def fade_in(t, t0, dur=0.45): return ease((t - t0) / dur)
def vis(t, t0, t1, fin=0.45, fout=0.35):
    if t < t0 or t > t1: return 0.0
    a = ease((t - t0) / fin) if fin > 0 else 1
    b = ease((t1 - t) / fout) if fout > 0 else 1
    return min(a, b)

# ---------- shared end card ----------
LINEUP = ["ratchet", "scout", "baboom", "blastcaptain", "buster", "gavel", "bebot"]
def lineup(img, t, t0, kid_h=430, base_y=1880, spread=150):
    n = len(LINEUP)
    order = sorted(range(n), key=lambda i: abs(i - 3))
    for rank, i in enumerate(sorted(range(n), key=lambda i: -abs(i - 3))):
        pass
    for i, h in enumerate(LINEUP):
        delay = 0.07 * abs(i - 3)
        p = ease((t - t0 - delay) / 0.6)
        if p <= 0: continue
        cx = 540 + (i - 3) * spread
        by = base_y + (1 - p) * 700
        paste_sprite(img, h, kid_h, cx, by)

def end_card(img, t, t0):
    a = vis(t, t0, 999)
    lineup(img, t, t0 + 0.1)
    text_block(img, "Watch the full episodes with your kids", 300, 92, alpha=a, dy=(1 - a) * 40)
    p = fade_in(t, t0 + 0.6)
    card(img, (130, 620, 950, 800), fill=(255, 212, 0, 255), outline=WHITE, alpha=p)
    text_block(img, "BOOM SQUAD FULL EPISODES", 650, 56, color=NAVY, stroke=0, alpha=p, maxw=760, shadow=False)
    text_block(img, "Playlist linked below", 728, 46, fpath=FB, wght=700, color=NAVY, stroke=0, alpha=p, shadow=False)
    q = fade_in(t, t0 + 1.0)
    text_block(img, "youtube.com/@BoomSquadBuddies", 850, 50, fpath=FB, wght=800, color=WHITE, stroke=5, alpha=q)
    wordmark(img, 150, alpha=fade_in(t, t0 + 0.2), size=86)

def render(name, duration, scene_fn, audio, theme="blue", audio_start=0.0):
    out_dir = f"{B}/out/{name}"; os.makedirs(out_dir + "/frames", exist_ok=True)
    nfr = int(duration * FPS)
    for fi in range(nfr):
        t = fi / FPS
        img = background(theme).copy()
        scene_fn(img, t)
        img.convert("RGB").save(f"{out_dir}/frames/{fi:05d}.png", compress_level=1)
    mp4 = f"{B}/out/{name}.mp4"
    fade_out = duration - 1.5
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{out_dir}/frames/%05d.png",
           "-ss", str(audio_start), "-i", audio, "-t", str(duration),
           "-filter_complex", f"[1:a]afade=t=in:st=0:d=0.3,afade=t=out:st={fade_out}:d=1.5,loudnorm=I=-16:TP=-1.5:LRA=11[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", mp4]
    subprocess.run(cmd, check=True)
    return mp4
