# Fri Dec 25 2026: coloring page preview, Baboom, Christmas Day; deep red + gold stars, straight sheet with ribbon banner, crayon swatches
from lib import *
from lineart3 import lineart3 as lineart

W, H = 1080, 1350
INK = (25, 20, 40)
bg = Image.new('RGBA', (W, H), (150, 18, 34, 255))
# radial glow
glow = Image.new('L', (W, H), 0)
ImageDraw.Draw(glow).ellipse((-200, 150, W + 200, H + 150), fill=120)
glow = glow.filter(ImageFilter.GaussianBlur(160))
bg.paste((210, 40, 55, 255), (0, 0), glow)
d = ImageDraw.Draw(bg, 'RGBA')
rnd = random.Random(25)
for _ in range(38):
    x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(10, 26)
    d.polygon(star_pts(x, y, r, r * 0.45, rot=rnd.randint(-90, -60)), fill=(255, 210, 60, rnd.randint(110, 200)))

text_outlined(d, (W // 2, 90), 'MERRY CHRISTMAS!', font(F_LUCKY, 96), (255, 214, 0), outline=INK, ow=8)
text_outlined(d, (W // 2, 178), 'Color Baboom for Christmas Day', font(F_FRED7, 44), (255, 255, 255), outline=INK, ow=4)

# straight paper sheet
sheet = Image.new('RGBA', (800, 940), (255, 255, 255, 255))
sd = ImageDraw.Draw(sheet)
sd.rectangle((0, 0, 799, 939), outline=INK, width=6)
la = lineart('sp/baboom.png').convert('RGBA')
arr = np.array(la)
arr[..., 3] = 255 - arr[..., 0]
arr[..., :3] = 20
la = Image.fromarray(arr)
la = la.crop(la.getbbox())
la = fit(la, h=780)
sheet.alpha_composite(la, ((sheet.width - la.width) // 2, 120))
# outline-only gifts and star to color
def gift(x, y, w, h):
    sd.rectangle((x, y, x + w, y + h), outline=(20, 20, 20), width=5)
    sd.line((x + w // 2, y, x + w // 2, y + h), fill=(20, 20, 20), width=5)
    sd.line((x, y + h // 3, x + w, y + h // 3), fill=(20, 20, 20), width=5)
    sd.ellipse((x + w // 2 - 32, y - 30, x + w // 2, y + 2), outline=(20, 20, 20), width=5)
    sd.ellipse((x + w // 2, y - 30, x + w // 2 + 32, y + 2), outline=(20, 20, 20), width=5)
gift(40, 770, 130, 120)
gift(630, 790, 120, 100)
sd.polygon(star_pts(100, 200, 52, 22), outline=(20, 20, 20), width=5)
sd.polygon(star_pts(700, 230, 44, 19), outline=(20, 20, 20), width=5)
paste_shadowed(bg, sheet, (140, 250), offset=(12, 16), blur=16, alpha=120)

# ribbon banner across top of sheet
rib = Image.new('RGBA', (900, 120), (0, 0, 0, 0))
rd = ImageDraw.Draw(rib)
rd.polygon([(0, 20), (90, 20), (90, 110), (0, 110), (40, 65)], fill=(12, 110, 62), outline=INK)
rd.polygon([(900, 20), (810, 20), (810, 110), (900, 110), (860, 65)], fill=(12, 110, 62), outline=INK)
rd.rectangle((60, 0, 840, 95), fill=(20, 140, 80), outline=INK, width=6)
text_outlined(rd, (450, 50), 'JESUS IS THE GREATEST GIFT!', font(F_LUCKY, 50), (255, 255, 255), outline=INK, ow=4)
paste_shadowed(bg, rib, (90, 215), offset=(6, 8), blur=8, alpha=100)

# crayon swatches (Baboom's colors) bottom right
cols = [(255, 214, 0), (60, 220, 60), (20, 20, 20), (120, 200, 255), (245, 200, 160)]
for i, c in enumerate(cols):
    x = 975 - (i % 2) * 0
    y = 470 + i * 118
    cr = Image.new('RGBA', (110, 60), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cr)
    cd.rounded_rectangle((0, 8, 84, 52), 10, fill=c + (255,), outline=INK, width=4)
    cd.polygon([(84, 14), (108, 30), (84, 46)], fill=c, outline=INK)
    cd.line((20, 8, 20, 52), fill=INK, width=3); cd.line((62, 8, 62, 52), fill=INK, width=3)
    cr = cr.rotate(90, expand=True)
    paste_shadowed(bg, cr, (958, y - 40), offset=(4, 6), blur=6, alpha=90)
d = ImageDraw.Draw(bg)
bg.alpha_composite(logo(210), (24, H - 190))
text_outlined(d, (W // 2 + 90, H - 70), 'Free coloring pages at theboomsquad.com', font(F_FRED7, 40), (255, 255, 255), outline=INK, ow=4)
bg.convert('RGB').save('out/2026-12-25-coloring-baboom.jpg', quality=93)
print('ok')
