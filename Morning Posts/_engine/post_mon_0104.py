# Mon Jan 4 2027: character card, Buster (guitar-buster-bsb-0 from Drive BSB Sprites, white sticker border stripped)
# Theme: warm "backstage pass" concert look: hot coral-to-orange gradient with soft stage spotlight beams,
# Christmas string lights across the top (Christmas season through Jan 6), gold stars.
# Layout (new): lanyard BACKSTAGE PASS card on the LEFT with stats (site: Power 80 / Speed 80 / Heart 90),
# power, fun fact, trait; big Buster with guitar on the RIGHT on a stage riser; navy verse ribbon at bottom.
import sys
from lib import *

W, H = 1080, 1350
yy, xx = np.mgrid[0:H, 0:W]
t = np.clip(yy / H, 0, 1)[..., None]
c0, c1 = np.array([255, 110, 90]), np.array([255, 170, 40])
g = np.zeros((H, W, 4), np.uint8)
g[..., :3] = (c0 * (1 - t) + c1 * t).astype(np.uint8)
g[..., 3] = 255
bg = Image.fromarray(g)

# spotlight beams from top right
beams = Image.new('RGBA', (W, H), (0, 0, 0, 0))
bd = ImageDraw.Draw(beams)
for x0, x1, x2 in ((800, 520, 980), (980, 760, 1180), (620, 380, 700)):
    bd.polygon([(x0 - 20, 0), (x0 + 20, 0), (x2, H), (x1, H)], fill=(255, 250, 220, 55))
bg.alpha_composite(beams.filter(ImageFilter.GaussianBlur(18)))

d = ImageDraw.Draw(bg)
rnd = random.Random(104)
for _ in range(26):
    x, y = rnd.randint(0, W), rnd.randint(220, H - 260)
    r = rnd.choice([8, 10, 13])
    d.polygon(star_pts(x, y, r, r * 0.45), fill=(255, 240, 150, rnd.randint(120, 210)))

# Christmas string lights (wire + bulbs)
pts = [(x, 30 + 28 * math.sin(x / 1080 * math.pi * 3)) for x in range(-10, W + 20, 6)]
d.line(pts, fill=(30, 50, 30), width=4)
cols = [(255, 60, 60), (60, 200, 90), (255, 214, 0), (80, 170, 255), (255, 120, 200)]
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
bulbs = []
for i, x in enumerate(range(20, W, 62)):
    y = 30 + 28 * math.sin(x / 1080 * math.pi * 3)
    col = cols[i % len(cols)]
    bulbs.append((x, y, col))
    gd.ellipse((x - 20, y - 4, x + 20, y + 40), fill=col + (120,))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
d = ImageDraw.Draw(bg)
for x, y, col in bulbs:
    d.rectangle((x - 6, y - 2, x + 6, y + 8), fill=(70, 70, 70))
    d.ellipse((x - 11, y + 4, x + 11, y + 34), fill=col, outline=(40, 20, 20), width=2)
    d.ellipse((x - 5, y + 9, x, y + 16), fill=(255, 255, 255, 200))

# header
text_outlined(d, (60, 120), 'MEET THE HERO', font(F_LUCKY, 80), (255, 255, 255), outline=(30, 20, 70), ow=8, anchor='lm')
text_outlined(d, (60, 196), 'Buster: first in, every time!', font(F_FRED7, 42), (255, 240, 120), outline=(30, 20, 70), ow=4, anchor='lm')
lg = logo(210)
bg.alpha_composite(lg, (W - lg.width - 34, 82))

# stage riser right
riser = Image.new('RGBA', (W, H), (0, 0, 0, 0))
rd = ImageDraw.Draw(riser)
rd.rounded_rectangle((560, 1000, 1110, 1080), 18, fill=(40, 30, 80, 255), outline=(20, 10, 40, 255), width=5)
rd.rectangle((560, 1000, 1110, 1016), fill=(255, 214, 0, 255))
bg.alpha_composite(riser)

bu = fit(clean_sprite('sp/guitar_buster.png', strip_border=True), h=820)
paste_shadowed(bg, bu, (806 - bu.width // 2, 1010 - bu.height), offset=(8, 10), blur=12, alpha=90)

# lanyard + backstage pass card (left)
pw, ph = 520, 808
px, py = 44, 252
d = ImageDraw.Draw(bg)
d.line([(px + 150, 230), (px + 210, py + 26)], fill=(30, 60, 160), width=14)
d.line([(px + 370, 230), (px + 310, py + 26)], fill=(30, 60, 160), width=14)
card = rounded((pw, ph), 36, (255, 255, 255, 255), outline=(30, 20, 70, 255), ow=8)
cd = ImageDraw.Draw(card)
cd.rounded_rectangle((8, 8, pw - 8, 150), 30, fill=(30, 110, 230, 255))
cd.rectangle((8, 110, pw - 8, 150), fill=(30, 110, 230, 255))
cd.rounded_rectangle((pw // 2 - 50, 20, pw // 2 + 50, 40), 10, fill=(230, 240, 255), outline=(30, 20, 70), width=3)
cd.text((pw // 2, 92), 'BACKSTAGE PASS', font=font(F_LUCKY, 52), fill=(255, 255, 255), anchor='mm',
        stroke_width=4, stroke_fill=(20, 30, 90))
cd.text((pw // 2, 200), 'BUSTER', font=font(F_LUCKY, 88), fill=(30, 110, 230), anchor='mm',
        stroke_width=5, stroke_fill=(30, 20, 70))
y = 262
for lab, val, col in (('POWER', 80, (255, 110, 60)), ('SPEED', 80, (40, 190, 230)), ('HEART', 90, (240, 60, 110))):
    cd.text((36, y + 20), lab, font=font(F_LUCKY, 34), fill=(30, 20, 70), anchor='lm')
    cd.rounded_rectangle((180, y + 4, 484, y + 36), 16, fill=(235, 238, 250), outline=(30, 20, 70), width=3)
    cd.rounded_rectangle((184, y + 8, 184 + int(296 * val / 100), y + 32), 13, fill=col)
    y += 56
fh, fb = font(F_LUCKY, 31), font(F_FRED7, 31)
y += 10
for lab, txt, col in (('GEAR', 'The blue Boomstick!', (30, 110, 230)),
                      ('FUN FACT', 'When the Squad sings, Buster grabs the guitar!', (240, 90, 40)),
                      ('HERO TRAIT', 'Brave: he goes first so nobody else has to.', (30, 150, 80))):
    cd.text((36, y), lab, font=fh, fill=col, anchor='la')
    y += 38
    wt = wrap(cd, txt, fb, 450)
    cd.multiline_text((36, y), wt, font=fb, fill=(30, 20, 70), anchor='la', spacing=5)
    y += (wt.count('\n') + 1) * 38 + 14
if y > ph - 20:
    sys.exit(f'card overflow {y}')
paste_shadowed(bg, card, (px, py), offset=(10, 14), blur=14, alpha=110)

# verse ribbon
vw, vh = 1000, 200
vs = rounded((vw, vh), 34, (25, 30, 90, 255), outline=(255, 214, 0, 255), ow=7)
vd = ImageDraw.Draw(vs)
vd.text((vw // 2, 50), 'BUSTER\'S VERSE', font=font(F_LUCKY, 36), fill=(255, 214, 0), anchor='mm')
vd.text((vw // 2, 104), '"Be watchful, stand firm in the faith,', font=font(F_FRED7, 42), fill=(255, 255, 255), anchor='mm')
vd.text((vw // 2, 152), 'act like men, be strong."  1 Corinthians 16:13 (ESV)', font=font(F_FRED7, 34), fill=(255, 255, 255), anchor='mm')
paste_shadowed(bg, vs, (40, 1080), offset=(8, 12), blur=12, alpha=110)

d = ImageDraw.Draw(bg)
text_outlined(d, (W // 2, 1312), 'Who will you be brave for this week?', font(F_FRED7, 38), (255, 255, 255), outline=(30, 20, 70), ow=4)
import os
os.makedirs('out', exist_ok=True)
bg.convert('RGB').save('out/2027-01-04-character-card-buster.jpg', quality=93)
print('ok', y)
