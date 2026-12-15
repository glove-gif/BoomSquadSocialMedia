import math, random, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SP = "/home/claude/boomsquadsocialmedia/bsb-sprite-refs/clean/"
D = "/mnt/user-data/uploads/Downloads/Christmas Classics Vol 1 - Masters (WAV)/"
OUT = "/tmp/claude-0/cc/out"
FT = "/tmp/claude-0/cc/LuckiestGuy.ttf"
FB = "/tmp/claude-0/cc/Baloo2.ttf"

def font(p, s, wght=None):
    f = ImageFont.truetype(p, s)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

HOOK = 2.6; SEG = 4.2; END = 3.8
TOTAL = HOOK + 8 * SEG + END
songs = [
    ("Joy to the World", "scout", (150, 16, 26), (40, 4, 10)),
    ("Go Tell It on the Mountain", "gavel", (12, 92, 48), (2, 30, 16)),
    ("Deck the Halls", "buster", (150, 16, 26), (40, 4, 10)),
    ("Hark! The Herald Angels Sing", "baboom", (12, 92, 48), (2, 30, 16)),
    ("Jingle Bells", "ratchet", (150, 16, 26), (40, 4, 10)),
    ("Angels We Have Heard on High", "bebot", (12, 92, 48), (2, 30, 16)),
    ("O Come, All Ye Faithful", "blastcaptain", (150, 16, 26), (40, 4, 10)),
    ("Silent Night", "scout", (18, 30, 80), (4, 6, 24)),
]
# hero heights relative to kid = 1.0 (Ratchet shortest, Blast Captain tallest)
HSCALE = {"scout": 1.0, "gavel": 1.0, "buster": 1.0, "baboom": 1.0, "ratchet": 0.87, "bebot": 0.95, "blastcaptain": 1.3}

def frames_for(h):
    if h == "bebot":
        names = ["dance-bebot-bsb-0", "dance-bebot-bsb-1_FIXED-2026-11-22", "dance-bebot-bsb-2", "dance-bebot-bsb-3"]
    else:
        names = [f"dance-{h}-bsb-{i}" for i in range(4)]
    out = []
    for n in names:
        im = Image.open(SP + n + ".png").convert("RGBA")
        im = im.crop(im.getbbox())
        out.append(im)
    return out

SPR = {h: frames_for(h) for h in HSCALE}
def sprite(h, height, t):
    fr = SPR[h][int(t * 6) % len(SPR[h])]
    hh = int(height * HSCALE[h])
    return fr.resize((int(fr.width * hh / fr.height), hh), Image.LANCZOS)

cover = Image.open(D + "ccv1_chatgpt_final.png").convert("RGB")
def cov(sz):
    c = cover.resize((sz, sz), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (sz, sz), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sz - 1, sz - 1), 28, fill=255)
    c.putalpha(m); return c

def shadow(img, r=18, off=(0, 14), a=150):
    s = Image.new("RGBA", (img.width + r * 4, img.height + r * 4), (0, 0, 0, 0))
    al = img.split()[3].point(lambda v: v * a // 255)
    s.paste(Image.new("RGBA", img.size, (0, 0, 0, 255)), (r * 2, r * 2), al)
    return s.filter(ImageFilter.GaussianBlur(r)), (-r * 2 + off[0], -r * 2 + off[1])

def paste(base, img, x, y, shad=True):
    if shad:
        s, (dx, dy) = shadow(img)
        base.alpha_composite(s, (int(x + dx), int(y + dy)))
    base.alpha_composite(img, (int(x), int(y)))

def bg(c1, c2):
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
    r = np.sqrt(x ** 2 + ((y - 0.38) * 1.6) ** 2)
    k = np.clip(1 - r, 0, 1)[..., None]
    a = np.array(c2)[None, None] * (1 - k) + np.array(c1)[None, None] * k
    return Image.fromarray(a.astype(np.uint8), "RGB").convert("RGBA")
BGS = {}
def getbg(c1, c2):
    if (c1, c2) not in BGS: BGS[(c1, c2)] = bg(c1, c2)
    return BGS[(c1, c2)].copy()

rnd = random.Random(7)
SNOW = [(rnd.random() * W, rnd.random() * H, rnd.uniform(2, 7), rnd.uniform(40, 130), rnd.random() * 6.28) for _ in range(170)]
BULBS = [(150, 30, 40), (30, 170, 70), (250, 200, 50), (60, 140, 250), (250, 120, 30)]

def snow(d, t):
    for x0, y0, r, sp, ph in SNOW:
        y = (y0 + t * sp * (r / 4)) % (H + 20) - 10
        x = x0 + math.sin(t * 1.3 + ph) * 18
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(120 + r * 18)))

def lights(base, t, y0=150):
    lay = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = [(x, 60 + 38 * math.sin(x / W * math.pi * 2.2)) for x in range(-20, W + 40, 6)]
    d.line(pts, fill=(20, 40, 20, 255), width=5)
    for i, x in enumerate(range(10, W, 72)):
        y = 60 + 38 * math.sin(x / W * math.pi * 2.2) + 22
        c = BULBS[i % 5]; on = 0.55 + 0.45 * math.sin(t * 5 + i * 1.7)
        g = int(90 * on)
        d.ellipse((x - 26, y - 22, x + 26, y + 30), fill=c + (g,))
        d.rounded_rectangle((x - 11, y - 14, x + 11, y + 20), 10, fill=tuple(int(v * (0.6 + 0.4 * on)) for v in c) + (255,))
        d.rectangle((x - 6, y - 22, x + 6, y - 12), fill=(200, 190, 140, 255))
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.6)), (0, y0 - 60))

def ease_back(p):
    p = max(0, min(1, p)); c = 1.9
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2

def text_img(txt, f, fill=(255, 255, 255), stroke=(120, 10, 20), sw=10):
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    b = d0.textbbox((0, 0), txt, font=f, stroke_width=sw)
    im = Image.new("RGBA", (b[2] - b[0] + 20, b[3] - b[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - b[0], 10 - b[1]), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im

def wrap_balanced(txt, f, maxw):
    words = txt.split()
    if text_img(txt, f).width <= maxw: return [txt]
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        w = max(text_img(a, f).width, text_img(b, f).width)
        if w <= maxw and (best is None or w < best[0]): best = (w, [a, b])
    return best[1] if best else [txt]

def title_block(base, lines, f, cy, p, stroke=(120, 10, 20), fill=(255, 255, 255)):
    s = ease_back(p)
    imgs = [text_img(l, f, fill=fill, stroke=stroke) for l in lines]
    tot = sum(i.height for i in imgs) - 18 * (len(imgs) - 1)
    y = cy - tot / 2
    for im in imgs:
        if s <= 0.02: return
        im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        paste(base, im2, W / 2 - im2.width / 2, y + (im.height - im2.height) / 2, shad=True)
        y += im.height - 18

def pill(base, txt, f, cx, cy, bgc, fg=(255, 255, 255), pad=(34, 14)):
    d0 = ImageDraw.Draw(base); b = d0.textbbox((0, 0), txt, font=f)
    w, h = b[2] - b[0] + pad[0] * 2, b[3] - b[1] + pad[1] * 2
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=bgc, outline=(255, 255, 255, 255), width=5)
    d.text((pad[0] - b[0], pad[1] - b[1]), txt, font=f, fill=fg)
    paste(base, lay, cx - w / 2, cy - h / 2)

def eq(base, t, cy, col):
    d = ImageDraw.Draw(base); n = 15; bw = 22; gap = 14; x0 = W / 2 - (n * bw + (n - 1) * gap) / 2
    for i in range(n):
        hgt = 20 + 70 * abs(math.sin(t * (3 + i % 4) + i * 0.9)) * (0.6 + 0.4 * math.sin(t * 7 + i))
        x = x0 + i * (bw + gap)
        d.rounded_rectangle((x, cy - hgt / 2, x + bw, cy + hgt / 2), 10, fill=col)

F_H = font(FT, 74); F_T = font(FT, 104); F_T2 = font(FT, 88); F_S = font(FT, 52); F_N = font(FT, 46); F_B = font(FB, 46, 800); F_Bs = font(FB, 40, 700)
COV_SEG = cov(520); COV_END = cov(600); COV_HOOK = cov(640)

def frame(t):
    if t < HOOK:
        base = getbg((160, 18, 28), (40, 4, 10)); d = ImageDraw.Draw(base, "RGBA")
        snow(d, t); lights(base, t)
        s = (0.82 + 0.18 * ease_back(0.4 + t / 0.5)) * (1 + 0.02 * math.sin(t * 8))
        c = COV_HOOK.resize((int(640 * s), int(640 * s)), Image.LANCZOS)
        paste(base, c, W / 2 - c.width / 2, 860 - c.height / 2)
        title_block(base, ["THE BOOM SQUAD", "MADE A CHRISTMAS ALBUM!"], F_H, 360, 0.55 + t / 0.5)
        pill(base, "8 SONGS - HEAR THEM ALL", F_B, W / 2, 1300, (20, 110, 50, 255)) if t > 0.9 else None
        for i, h in enumerate(["ratchet", "scout", "buster"]) if t > 1.2 else []:
            pass
        return base
    if t < HOOK + 8 * SEG:
        i = int((t - HOOK) // SEG); lt = t - HOOK - i * SEG
        name, hero, c1, c2 = songs[i]
        base = getbg(c1, c2); d = ImageDraw.Draw(base, "RGBA")
        snow(d, t); lights(base, t)
        pill(base, f"SONG {i + 1} OF 8", F_N, W / 2, 255, (250, 200, 40, 255), fg=(110, 10, 20))
        lines = wrap_balanced(name.upper(), F_T, 980)
        title_block(base, lines, F_T if len(lines) == 1 else F_T2, 420 if len(lines) == 1 else 440, lt / 0.4,
                    stroke=(120, 10, 20) if c1[0] > 100 else (10, 60, 30))
        # cover (left) wobble + hero (right) dance
        cs = 1 + 0.025 * math.sin(lt * 6.3)
        c = COV_SEG.resize((int(520 * cs), int(520 * cs)), Image.LANCZOS).rotate(4 * math.sin(lt * 2), Image.BICUBIC, expand=True)
        cin = min(1, lt / 0.35)
        paste(base, c, 40 - (1 - cin) * 650 + (520 - c.width) / 2, 640 + (520 - c.height) / 2)
        hin = min(1, max(0, (lt - 0.15) / 0.35))
        sp = sprite(hero, 520, lt)
        bounce = abs(math.sin(lt * math.pi * 2.2)) * 26
        paste(base, sp, min(805, 1068 - sp.width / 2) - sp.width / 2 + (1 - hin) * 500, 1290 - sp.height - bounce)
        eq(base, t, 1335, (255, 255, 255, 210))
        pill(base, "Stream it everywhere", F_Bs, W / 2, 1450, (0, 0, 0, 120)) if lt > 0.6 else None
        # flash on cut
        if lt < 0.12:
            base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(160 * (1 - lt / 0.12)))))
        return base
    lt = t - HOOK - 8 * SEG
    base = getbg((160, 18, 28), (40, 4, 10)); d = ImageDraw.Draw(base, "RGBA")
    snow(d, t); lights(base, t)
    title_block(base, ["OUT NOW!"], F_T, 270, lt / 0.35)
    s = ease_back(lt / 0.5)
    c = COV_END.resize((max(1, int(600 * s)), max(1, int(600 * s))), Image.LANCZOS)
    paste(base, c, W / 2 - c.width / 2, 650 - c.height / 2)
    # squad lineup, correct heights
    order = ["ratchet", "scout", "gavel", "blastcaptain", "buster", "baboom", "bebot"]
    xs = [95, 235, 380, 540, 700, 845, 985]
    for k, (h, x) in enumerate(zip(order, xs)):
        if lt < 0.3 + k * 0.08: continue
        sp = sprite(h, 300, lt + k * 0.3)
        paste(base, sp, x - sp.width / 2, 1290 - sp.height - abs(math.sin(lt * 5 + k)) * 12)
    if lt > 0.8:
        pill(base, "Spotify  |  Apple Music  |  YouTube Music", F_Bs, W / 2, 1370, (20, 110, 50, 255))
    if lt > 1.1:
        title_block(base, ["LINKS IN THE COMMENTS"], F_S, 1465, (lt - 1.1) / 0.3, stroke=(10, 60, 30))
    return base

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        ts = [float(x) for x in sys.argv[2:]]
        for t in ts: frame(t).convert("RGB").resize((360, 640)).save(f"{OUT}/p_{t:05.2f}.png")
        sys.exit()
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", f"{OUT}/video.mp4"], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
        if k % 150 == 0: print(k, n, flush=True)
    p.stdin.close(); p.wait(); print("done")
