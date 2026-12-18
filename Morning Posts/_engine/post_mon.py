# Mon Dec 21 2026: character card, Ratchet, icy-blue trading card with orange trim + snowflakes
from lib import *

W, H = 1080, 1350
# diagonal gradient: icy blue to deep teal
g = np.zeros((H, W, 4), np.uint8)
a, b = np.array([120, 210, 255]), np.array([10, 90, 160])
yy, xx = np.mgrid[0:H, 0:W]
t = ((xx / W) * 0.4 + (yy / H) * 0.6)[..., None]
g[..., :3] = (a * (1 - t) + b * t).astype(np.uint8)
g[..., 3] = 255
bg = Image.fromarray(g)

# snowflakes
d = ImageDraw.Draw(bg)
rnd = random.Random(21)
for _ in range(34):
    x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(10, 26)
    if (90 < x < 990 and 150 < y < 1210) or y > 1250 or (330 < x < 750 and y < 150):
        continue
    for k in range(3):
        an = math.radians(k * 60)
        d.line((x - r * math.cos(an), y - r * math.sin(an), x + r * math.cos(an), y + r * math.sin(an)),
               fill=(255, 255, 255, 170), width=4)

# card
card = rounded((900, 1100), 48, (255, 255, 255, 255), outline=(20, 20, 40, 255), ow=10)
cd = ImageDraw.Draw(card)
cd.rounded_rectangle((26, 26, 873, 1073), 34, outline=(255, 130, 20, 255), width=12)
# art window
win = Image.new('RGBA', (790, 560), (255, 150, 40, 255))
wd = ImageDraw.Draw(win)
for i in range(0, 1600, 70):
    wd.polygon([(i, 0), (i + 35, 0), (i - 525, 560), (i - 560, 560)], fill=(255, 176, 70, 255))
m = Image.new('L', win.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 789, 559), 30, fill=255)
win.putalpha(m)
card.alpha_composite(win, (55, 150))
cd.rounded_rectangle((55, 150, 844, 709), 30, outline=(20, 20, 40, 255), width=7)
pts = [(70 + i * 10, 165 + 28 * math.sin(math.pi * i / 77)) for i in range(78)]
cd.line(pts, fill=(30, 120, 60), width=6)
cols = [(230, 40, 60), (255, 214, 0), (0, 160, 220), (40, 170, 90)]
for k, i in enumerate(range(6, 78, 12)):
    if 30 <= i <= 48:
        continue
    x, yv = pts[i]
    cd.rectangle((x - 7, yv + 2, x + 7, yv + 12), fill=(200, 200, 210), outline=(20, 20, 40), width=2)
    cd.ellipse((x - 20, yv + 10, x + 20, yv + 50), fill=cols[k % 4], outline=(20, 20, 40), width=4)
    cd.ellipse((x - 10, yv + 18, x - 2, yv + 26), fill=(255, 255, 255, 200))
# header
text_outlined(cd, (450, 92), 'MEET THE SQUAD', font(F_LUCKY, 64), (255, 130, 20), outline=(20, 20, 40), ow=5)
# sprite
rt = fit(clean_sprite('sp/ratchet.png', strip_border=True), h=470)
sh = shadow(rt, offset=(8, 10), blur=10, alpha=90)
card.alpha_composite(sh, (450 - rt.width // 2 - 40, 172 - 40))
card.alpha_composite(rt, (450 - rt.width // 2, 172))
# name banner
nb = rounded((560, 110), 26, (20, 20, 40, 255))
ImageDraw.Draw(nb).text((280, 58), 'RATCHET', font=font(F_LUCKY, 86), fill=(255, 214, 0), anchor='mm')
card.alpha_composite(nb, (170, 668))

# stat rows
rows = [((255, 130, 20), 'SUPER POWER', 'Hologram shield'),
        ((0, 150, 200), 'FUN FACT', 'Smallest hero, BIGGEST heart!'),
        ((40, 170, 90), 'HERO TRAIT', 'Kindness! He always spots a kid who needs a friend.')]
y = 805
fl, fv = font(F_LUCKY, 36), font(F_FRED7, 36)
for col, lab, val in rows:
    pill = rounded((250, 56), 28, col + (255,))
    ImageDraw.Draw(pill).text((125, 30), lab, font=fl, fill=(255, 255, 255), anchor='mm')
    card.alpha_composite(pill, (60, y))
    txt = wrap(cd, val, fv, 500)
    cd.multiline_text((330, y + 6), txt, font=fv, fill=(20, 20, 40), anchor='la', spacing=6)
    nl = txt.count('\n') + 1
    y += max(56, nl * 44) + 26

paste_shadowed(bg, card, (90, 150), offset=(12, 16), blur=16, alpha=120)

# logo + footer
d = ImageDraw.Draw(bg)
lg = logo(250)
bg.alpha_composite(lg, (W // 2 - lg.width // 2, 20))
text_outlined(d, (W // 2, 1300), 'Merry Christmas from Ratchet!', font(F_FRED7, 44), (255, 255, 255), outline=(10, 60, 110), ow=4)
bg.convert('RGB').save('out/2026-12-21-character-card-ratchet.jpg', quality=93)
print('ok')
