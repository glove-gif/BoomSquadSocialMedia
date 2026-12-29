# Fri Jan 8 2027: coloring page preview, Buster (base-buster-bsb-1, fists up), first coloring page after Christmas.
# NEW layout: comic-book teal-to-royal-blue background with halftone dot bands + speed lines,
# spiral-bound sketchbook page (straight), outline POW burst + lightning bolts to color,
# fan of markers bottom-left in Buster's colors.
from lib import *
from lineart3 import lineart3 as lineart

W, H = 1080, 1350
INK = (24, 22, 44)
grad = np.zeros((H, W, 3), np.float32)
top, bot = np.array([0, 196, 214]), np.array([36, 64, 196])
for y in range(H):
    t = y / (H - 1)
    grad[y, :] = top * (1 - t) + bot * t
bg = Image.fromarray(grad.astype(np.uint8)).convert('RGBA')
d = ImageDraw.Draw(bg, 'RGBA')
# speed lines from right edge
rnd = random.Random(108)
for i in range(26):
    y = rnd.randint(0, H)
    L = rnd.randint(160, 420)
    d.polygon([(W, y - 6), (W, y + 6), (W - L, y)], fill=(255, 255, 255, 40))
# halftone dot bands (top-left and bottom-right corners), dots shrink away from corner
for cx, cy in [(0, 0), (W, H)]:
    for gy in range(0, 520, 26):
        for gx in range(0, 520, 26):
            dist = math.hypot(gx, gy)
            r = max(0, 9 - dist / 55)
            if r < 1:
                continue
            x = gx if cx == 0 else W - gx
            y = gy if cy == 0 else H - gy
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 236, 90, 120))

text_outlined(d, (W // 2, 92), 'COLOR WITH BUSTER!', font(F_LUCKY, 100), (255, 228, 60), outline=INK, ow=8)
text_outlined(d, (W // 2, 180), 'Give our bravest hero your boldest colors', font(F_FRED7, 42), (255, 255, 255), outline=INK, ow=4)

# spiral sketchbook
sbw, sbh = 800, 980
sb = Image.new('RGBA', (sbw, sbh + 40), (0, 0, 0, 0))
sd = ImageDraw.Draw(sb)
sd.rounded_rectangle((0, 40, sbw - 1, sbh + 39), 26, fill=(255, 255, 255), outline=INK, width=6)
# faint margin line
sd.line((0 + 6, 130, sbw - 6, 130), fill=(140, 200, 240), width=3)
paper = Image.new('RGBA', (sbw - 40, sbh - 130), (255, 255, 255, 0))
pd = ImageDraw.Draw(paper)
_a = np.array(lineart('sp/buster.png', thr=22))
_b = np.array(lineart('sp/buster.png', thr=32))
_a[600:] = _b[600:]  # thin shoe/emblem lines solid below the chest; hair keeps the clean low threshold
la = Image.fromarray(_a).convert('RGBA')
arr = np.array(la)
arr[..., 3] = 255 - arr[..., 0]
arr[..., :3] = 20
la = Image.fromarray(arr)
la = la.crop(la.getbbox())
la = fit(la, h=min(la.height, 650))
paper.alpha_composite(la, (paper.width - la.width - 60, paper.height - la.height - 70))
LW = 5
K = (20, 20, 20)
# outline POW burst (complete shape) top-left of page
cxp, cyp = 165, 150
pts = []
for i in range(24):
    a = math.radians(i * 15 - 90)
    r = 135 if i % 2 == 0 else 88
    r += (12 if i % 4 == 0 else 0)
    pts.append((cxp + r * math.cos(a), cyp + r * 0.82 * math.sin(a)))
pd.polygon(pts, outline=K, width=LW)
pd.text((cxp, cyp + 4), 'POW!', font=font(F_LUCKY, 76), anchor='mm', fill=(255, 255, 255), stroke_width=4, stroke_fill=K)
# outline lightning bolts
def bolt(x, y, s):
    p = [(0, 0), (40, 0), (24, 44), (52, 44), (6, 120), (18, 62), (-8, 62)]
    return [(x + px * s, y + py * s) for px, py in p]
for bx, by, s in [(70, 360, 1.25), (150, 520, 0.95), (250, 610, 0.8)]:
    pd.polygon(bolt(bx, by, s), outline=K, width=LW)
# small outline stars
for sx, sy, r in [(330, 70, 30), (300, 300, 22)]:
    pd.polygon(star_pts(sx, sy, r, r * 0.45), outline=K, width=LW)
sb.alpha_composite(paper, (20, 140))
# spiral rings across the top
sd = ImageDraw.Draw(sb)
for i in range(13):
    x = 50 + i * 58
    sd.ellipse((x - 9, 62, x + 9, 80), fill=(36, 64, 196), outline=INK, width=3)
    sd.rounded_rectangle((x - 7, 0, x + 7, 76), 7, fill=(205, 212, 222), outline=INK, width=4)
paste_shadowed(bg, sb, ((W - sbw) // 2 + 30, 222), offset=(12, 18), blur=18, alpha=120)

# fan of markers bottom-left (Buster's colors)
fan = Image.new('RGBA', (360, 360), (0, 0, 0, 0))
cols = [(38, 160, 255), (30, 30, 36), (255, 222, 40), (255, 255, 255), (245, 196, 160)]
for i, c in enumerate(cols):
    mk = Image.new('RGBA', (56, 260), (0, 0, 0, 0))
    k = ImageDraw.Draw(mk)
    k.rounded_rectangle((6, 70, 49, 255), 12, fill=c, outline=INK, width=5)
    k.rectangle((6, 70, 49, 110), fill=(250, 250, 250) if c != (255, 255, 255) else (210, 220, 235), outline=INK, width=5)
    k.polygon([(12, 72), (28, 8), (43, 72)], fill=c, outline=INK)
    k.line([(12, 72), (28, 8), (43, 72)], fill=INK, width=5)
    mk = mk.rotate(36 - i * 14, resample=Image.BICUBIC, expand=True)
    fan.alpha_composite(mk, (40 + i * 38, 360 - mk.height))
paste_shadowed(bg, fan, (-10, H - 400), offset=(6, 10), blur=10, alpha=110)

d = ImageDraw.Draw(bg)
bg.alpha_composite(logo(200), (W - 222, H - 180))
text_outlined(d, (W // 2 + 10, H - 46), 'Free coloring pages at theboomsquad.com', font(F_FRED7, 38), (255, 255, 255), outline=INK, ow=4)
bg.convert('RGB').save('out/2027-01-08-coloring-buster.jpg', quality=93)
print('ok')
