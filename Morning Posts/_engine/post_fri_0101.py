# Fri Jan 1 2027: coloring page preview, Gavel, New Year's Day; sunrise yellow-orange gradient + streamers,
# page on a wooden clipboard, outline "2027" balloons to color, crayon cup bottom-left
from lib import *
from lineart3 import lineart3 as lineart

W, H = 1080, 1350
INK = (30, 22, 40)
# sunrise gradient: warm yellow top to coral bottom
grad = np.zeros((H, W, 3), np.float32)
top, bot = np.array([255, 222, 89]), np.array([255, 128, 92])
for y in range(H):
    t = y / (H - 1)
    grad[y, :] = top * (1 - t) + bot * t
bg = Image.fromarray(grad.astype(np.uint8)).convert('RGBA')
d = ImageDraw.Draw(bg, 'RGBA')
# soft sun rays from top center
for i in range(18):
    a0 = math.radians(i * 20)
    a1 = a0 + math.radians(9)
    cx, cy, R = W // 2, -80, 1700
    d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))],
              fill=(255, 255, 255, 34))
# curly streamers + confetti
rnd = random.Random(101)
pal = [(56, 132, 255), (30, 190, 120), (240, 60, 110), (130, 80, 220), (255, 255, 255)]
for k in range(7):
    x0 = rnd.randint(-40, W)
    c = pal[k % len(pal)]
    pts = [(x0 + 26 * math.sin(t / 9), -20 + t * 4) for t in range(0, 70)]
    d.line(pts, fill=c + (200,), width=9, joint='curve')
for _ in range(70):
    x, y = rnd.randint(0, W), rnd.randint(0, H)
    c = rnd.choice(pal)
    if rnd.random() < 0.5:
        d.rectangle((x, y, x + 14, y + 8), fill=c + (190,))
    else:
        d.ellipse((x, y, x + 11, y + 11), fill=c + (190,))

text_outlined(d, (W // 2, 92), 'HAPPY NEW YEAR!', font(F_LUCKY, 104), (255, 255, 255), outline=INK, ow=8)
text_outlined(d, (W // 2, 182), 'Color Gavel for a fresh new start', font(F_FRED7, 46), (255, 236, 120), outline=INK, ow=4)

# wooden clipboard
cbw, cbh = 820, 1000
cb = Image.new('RGBA', (cbw, cbh), (0, 0, 0, 0))
cd = ImageDraw.Draw(cb)
cd.rounded_rectangle((0, 0, cbw - 1, cbh - 1), 34, fill=(196, 138, 78), outline=INK, width=6)
wr = random.Random(7)
for _ in range(26):
    y = wr.randint(20, cbh - 20)
    cd.arc((wr.randint(-200, 200), y - 30, cbw + wr.randint(0, 300), y + 30), 180, 360, fill=(170, 112, 58), width=3)
# paper
px, py, pw, ph = 50, 90, cbw - 100, cbh - 130
cd.rectangle((px, py, px + pw, py + ph), fill=(255, 255, 255), outline=INK, width=5)
paper = Image.new('RGBA', (pw - 10, ph - 10), (255, 255, 255, 255))
pd = ImageDraw.Draw(paper)
la = lineart('sp/gavel.png').convert('RGBA')
arr = np.array(la)
arr[..., 3] = 255 - arr[..., 0]
arr[..., :3] = 20
la = Image.fromarray(arr)
la = la.crop(la.getbbox())
la = fit(la, h=min(la.height, 660))
paper.alpha_composite(la, (paper.width - la.width - 20, paper.height - la.height - 30))
# outline balloons with 2 0 2 7 to color
LW = 5
blue = [(95, 120), (215, 110), (95, 330), (215, 320)]
for (bx, by), ch in zip(blue, '2027'):
    pd.ellipse((bx - 58, by - 72, bx + 58, by + 72), outline=(20, 20, 20), width=LW)
    pd.polygon([(bx - 10, by + 72), (bx + 10, by + 72), (bx, by + 86)], outline=(20, 20, 20), width=LW)
    pd.line([(bx, by + 86), (bx + 8, by + 106), (bx - 6, by + 126), (bx + 4, by + 142)], fill=(20, 20, 20), width=3, joint='curve')
    f = font(F_LUCKY, 84)
    pd.text((bx, by + 4), ch, font=f, anchor='mm', fill=(255, 255, 255), stroke_width=4, stroke_fill=(20, 20, 20))
# outline stars
for sx, sy, r in [(610, 70, 40), (110, 620, 36), (240, 720, 26), (420, 150, 30)]:
    pd.polygon(star_pts(sx, sy, r, r * 0.45), outline=(20, 20, 20), width=LW)
cb.alpha_composite(paper, (px + 5, py + 5))
# metal clip
cd = ImageDraw.Draw(cb)
cd.rounded_rectangle((cbw // 2 - 150, 22, cbw // 2 + 150, 120), 22, fill=(205, 212, 222), outline=INK, width=6)
cd.rounded_rectangle((cbw // 2 - 90, 46, cbw // 2 + 90, 86), 14, fill=(160, 170, 184), outline=INK, width=4)
cd.ellipse((cbw // 2 - 22, 2, cbw // 2 + 22, 46), fill=(205, 212, 222), outline=INK, width=5)
cb = cb.rotate(2.5, resample=Image.BICUBIC, expand=True)
paste_shadowed(bg, cb, ((W - cb.width) // 2 + 40, 232), offset=(12, 18), blur=18, alpha=120)

# crayon cup bottom-left (Gavel's colors)
cup = Image.new('RGBA', (240, 330), (0, 0, 0, 0))
ud = ImageDraw.Draw(cup)
cols = [(255, 214, 0), (40, 40, 40), (120, 70, 35), (140, 210, 250), (210, 150, 105)]
for i, c in enumerate(cols):
    x = 34 + i * 38
    ang = (i - 2) * 6
    cr = Image.new('RGBA', (40, 210), (0, 0, 0, 0))
    k = ImageDraw.Draw(cr)
    k.rectangle((4, 34, 35, 209), fill=c, outline=INK, width=4)
    k.polygon([(4, 36), (20, 2), (35, 36)], fill=c, outline=INK)
    k.line((4, 80, 35, 80), fill=INK, width=3)
    cr = cr.rotate(-ang, resample=Image.BICUBIC, expand=True)
    cup.alpha_composite(cr, (x - 10, 0))
ud = ImageDraw.Draw(cup)
ud.polygon([(14, 150), (226, 150), (204, 326), (36, 326)], fill=(56, 132, 255), outline=INK)
ud.line([(14, 150), (226, 150), (204, 326), (36, 326), (14, 150)], fill=INK, width=6)
text_outlined(ud, (120, 240), '2027', font(F_LUCKY, 54), (255, 255, 255), outline=INK, ow=4)
paste_shadowed(bg, cup, (18, H - 360), offset=(6, 10), blur=10, alpha=110)

d = ImageDraw.Draw(bg)
bg.alpha_composite(logo(200), (W - 222, H - 180))
text_outlined(d, (W // 2 + 10, H - 46), 'Free coloring pages at theboomsquad.com', font(F_FRED7, 38), (255, 255, 255), outline=INK, ow=4)
bg.convert('RGB').save('out/2027-01-01-coloring-gavel.jpg', quality=93)
print('ok')
