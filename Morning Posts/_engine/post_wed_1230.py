# Wed Dec 30 2026: Bible verse graphic, Ratchet (sp-ratchet-bsb-0), Lamentations 3:22-23 ESV (verified on esv.org)
# Teal + mint confetti, Christmas string lights across the top, tear-off calendar verse page, sunrise corner
from lib import *

W, H = 1080, 1350
INK = (18, 36, 52)
bg = Image.new('RGBA', (W, H), (0, 0, 0, 255))
# vertical teal gradient
g = np.zeros((H, W, 4), np.uint8)
top, bot = np.array([0, 170, 178]), np.array([0, 96, 120])
for y in range(H):
    g[y, :, :3] = top + (bot - top) * (y / H)
g[..., 3] = 255
bg = Image.fromarray(g, 'RGBA')
d = ImageDraw.Draw(bg, 'RGBA')
# soft sunrise glow bottom-right ("new every morning")
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse((520, 860, 1400, 1700), fill=(255, 196, 80, 150))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
# confetti dots + diamonds
rnd = random.Random(30)
cols = [(255, 214, 0), (255, 110, 150), (255, 255, 255), (130, 240, 200)]
for _ in range(90):
    x, y, r = rnd.randint(0, W), rnd.randint(150, H), rnd.randint(4, 9)
    c = rnd.choice(cols) + (rnd.randint(120, 220),)
    if rnd.random() < .5:
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    else:
        d.polygon([(x, y - r * 1.4), (x + r, y), (x, y + r * 1.4), (x - r, y)], fill=c)
# Christmas string lights across the top (wire + bulbs)
pts = [(x, 70 + 34 * math.sin(x / 1080 * math.pi * 3)) for x in range(-20, W + 40, 6)]
d.line(pts, fill=(20, 60, 40, 255), width=5)
bulb_cols = [(255, 60, 60), (255, 214, 0), (60, 200, 90), (80, 160, 255), (255, 120, 200)]
for i, x in enumerate(range(30, W, 90)):
    y = 70 + 34 * math.sin(x / 1080 * math.pi * 3)
    c = bulb_cols[i % len(bulb_cols)]
    hal = Image.new('RGBA', (120, 120), (0, 0, 0, 0))
    ImageDraw.Draw(hal).ellipse((20, 20, 100, 100), fill=c + (110,))
    bg.alpha_composite(hal.filter(ImageFilter.GaussianBlur(12)), (int(x - 60), int(y - 30)))
    d.rectangle((x - 8, y - 4, x + 8, y + 10), fill=(90, 90, 90, 255))
    d.ellipse((x - 13, y + 6, x + 13, y + 44), fill=c + (255,), outline=(40, 40, 40, 255), width=2)
    d.ellipse((x - 6, y + 12, x + 1, y + 22), fill=(255, 255, 255, 200))

# logo + header
bg.alpha_composite(logo(220), (W - 250, 118))
text_outlined(d, (360, 175), 'WEDNESDAY WORD', font(F_LUCKY, 72), (255, 236, 120), outline=INK, ow=7)

# tear-off calendar page with the verse
cal = Image.new('RGBA', (760, 720), (0, 0, 0, 0))
cd = ImageDraw.Draw(cal)
cd.rounded_rectangle((0, 0, 759, 719), 34, fill=(255, 252, 244, 255), outline=INK, width=7)
cd.rounded_rectangle((0, 0, 759, 140), 34, fill=(240, 60, 90, 255), outline=INK, width=7)
cd.rectangle((4, 100, 755, 140), fill=(240, 60, 90, 255))
cd.line((0, 140, 759, 140), fill=INK, width=7)
for x in range(110, 700, 130):  # binder rings
    cd.ellipse((x - 16, -6, x + 16, 26), fill=(200, 205, 215, 255), outline=INK, width=4)
text_outlined(cd, (380, 80), 'NEW EVERY MORNING', font(F_LUCKY, 58), (255, 255, 255), outline=INK, ow=5)
# torn bottom edge
tear = [(0, 690)]
for i, x in enumerate(range(0, 780, 26)):
    tear.append((x, 700 if i % 2 else 719))
tear += [(760, 720), (0, 720)]
cd.polygon(tear, fill=(0, 0, 0, 0))
verse = ('"The steadfast love of the LORD never ceases; his mercies never come to an end; '
         'they are new every morning; great is your faithfulness."')
f = font(F_FRED7, 48)
cd.multiline_text((380, 395), wrap(cd, verse, f, 640), font=f, fill=INK, anchor='mm', align='center', spacing=14)
cd.text((380, 640), 'Lamentations 3:22-23 (ESV)', font=font(F_FRED7, 38), fill=(220, 40, 80), anchor='mm')
cal = cal.rotate(-2, resample=Image.BICUBIC, expand=True)
paste_shadowed(bg, cal, (W - cal.width - 40, 262), offset=(10, 14), blur=14, alpha=120)

# Ratchet bottom-left with a soft ground shadow (no stroke or halo on the sprite)
rat = fit(clean_sprite('sp/ratchet.png', strip_border=True), h=560)
gx, gy = 30, H - rat.height - 40
gs = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(gs).ellipse((gx + 40, gy + rat.height - 40, gx + rat.width - 20, gy + rat.height + 20), fill=(0, 30, 40, 110))
bg.alpha_composite(gs.filter(ImageFilter.GaussianBlur(12)))
bg.alpha_composite(rat, (gx, gy))

# takeaway card (no tail)
tk = rounded((500, 300), 36, (255, 214, 0, 255), outline=INK, ow=7)
kd = ImageDraw.Draw(tk)
kd.text((250, 56), 'RATCHET SAYS:', font=font(F_LUCKY, 46), fill=(220, 40, 80), anchor='mm')
fk = font(F_FRED7, 40)
kd.multiline_text((250, 180), wrap(kd, "New year, same faithful God! His love never runs out.", fk, 450),
                  font=fk, fill=INK, anchor='mm', align='center', spacing=8)
paste_shadowed(bg, tk, (W - 535, H - 350), offset=(8, 10), blur=10, alpha=110)
bg.convert('RGB').save('out/2026-12-30-verse-ratchet.jpg', quality=93)
print('ok', rat.size)
