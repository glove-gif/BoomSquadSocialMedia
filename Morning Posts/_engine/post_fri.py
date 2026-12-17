# Fri Dec 18 2026: coloring page preview, Scout, candy-cane theme
from lib import *
from lineart import lineart

W, H = 1080, 1350
bg = Image.new('RGBA', (W, H), (255, 255, 255, 255))
# candy cane diagonal stripes
st = Image.new('RGBA', (W * 2, H * 2), (250, 244, 236, 255))
d = ImageDraw.Draw(st)
for i in range(-40, 60):
    x = i * 90
    d.polygon([(x, 0), (x + 45, 0), (x + 45 + H * 2, H * 2), (x + H * 2, H * 2)], fill=(214, 38, 52, 255))
st = st.crop((0, 0, W, H))
bg.alpha_composite(st)
# soft vignette band top and bottom
d = ImageDraw.Draw(bg)
d.rectangle((0, 0, W, 250), fill=(12, 110, 62, 255))
d.rectangle((0, H - 170, W, H), fill=(12, 110, 62, 255))
for x in range(0, W, 40):  # scalloped trims
    d.ellipse((x - 4, 230, x + 44, 272), fill=(12, 110, 62, 255))
    d.ellipse((x - 4, H - 192, x + 44, H - 148), fill=(12, 110, 62, 255))
# (no snow dots: keep clean)

lg = logo(250)
bg.alpha_composite(lg, (24, 18))
d = ImageDraw.Draw(bg)
text_outlined(d, (650, 92), 'COLOR WITH SCOUT!', font(F_LUCKY, 74), (255, 214, 0), ow=7)
text_outlined(d, (650, 178), 'A Christmas coloring page', font(F_FRED7, 40), (255, 255, 255), outline=(8, 70, 40), ow=4)

# paper card with line art
card = rounded((760, 900), 34, (255, 255, 255, 255), outline=(30, 30, 40, 255), ow=6)
la = lineart('sp/scout.png').convert('RGBA')
# make white transparent so we can place on card
arr = np.array(la)
arr[..., 3] = 255 - arr[..., 0]
arr[..., :3] = 20
la = Image.fromarray(arr)
la = la.crop(la.getbbox())
la = fit(la, h=760)
card.alpha_composite(la, ((card.width - la.width) // 2 - 20, 90))
cd = ImageDraw.Draw(card)
# outline stars and ornaments for kids to color
for (cx, cy, r) in [(90, 120, 46), (670, 140, 38), (640, 640, 30)]:
    cd.polygon(star_pts(cx, cy, r, r * 0.45), outline=(20, 20, 20), width=5)
for (cx, cy, r) in [(95, 560, 34), (110, 760, 26)]:
    cd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(20, 20, 20), width=5)
    cd.rectangle((cx - 9, cy - r - 14, cx + 9, cy - r + 2), outline=(20, 20, 20), width=4)
    cd.arc((cx - 24, cy - r * 0.3, cx + 24, cy + r * 0.3), 0, 180, fill=(20, 20, 20), width=4)
cd.line((40, 868, 720, 868), fill=(20, 20, 20), width=4)
card = card.rotate(-2.2, resample=Image.BICUBIC, expand=True)
paste_shadowed(bg, card, (70, 300))

# color-guide sticker: small full-color Scout
sc = clean_sprite('sp/scout.png')
head = sc.crop((0, 0, sc.width, int(sc.height * 0.47)))
head = fit(head, h=210)
disc = Image.new('RGBA', (270, 270), (0, 0, 0, 0))
dd = ImageDraw.Draw(disc)
dd.ellipse((0, 0, 269, 269), fill=(255, 214, 0, 255), outline=(30, 30, 40, 255), width=7)
mask = Image.new('L', (270, 270), 0)
ImageDraw.Draw(mask).ellipse((10, 10, 259, 259), fill=255)
inner = Image.new('RGBA', (270, 270), (0, 0, 0, 0))
inner.alpha_composite(head, ((270 - head.width) // 2, 40))
inner.putalpha(Image.fromarray(np.minimum(np.array(inner.split()[3]), np.array(mask))))
disc.alpha_composite(inner)
paste_shadowed(bg, disc, (780, 900))
d = ImageDraw.Draw(bg)
text_outlined(d, (915, 1196), "Scout's colors", font(F_FRED7, 34), (255, 255, 255), outline=(30, 30, 40), ow=4)

text_outlined(d, (W // 2, H - 80), 'Free coloring pages at theboomsquad.com', font(F_FRED7, 44), (255, 255, 255), outline=(8, 60, 34), ow=4)
bg.convert('RGB').save('out/2026-12-18-coloring-scout.jpg', quality=93)
print('ok')
