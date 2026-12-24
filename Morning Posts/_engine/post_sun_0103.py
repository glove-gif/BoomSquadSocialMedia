# Sun Jan 3 2027: Sunday verse + song lyric card, Scout (dance-scout-bsb-2, walking pose, sticker border stripped)
# Theme: Epiphany "follow the star": twilight teal-to-indigo sky, giant 8-point star with a light beam,
# golden desert dunes, tiny stable silhouette, three treasure gifts. Layout: header ribbon top-center,
# verse in an arched gold-framed window (center-left), lyric on a teal music card (bottom-left), Scout walking (right).
from lib import *

W, H = 1080, 1350
g = np.zeros((H, W, 4), np.uint8)
stops = [(0.0, (22, 30, 92)), (0.45, (28, 110, 140)), (0.72, (250, 150, 110)), (1.0, (255, 200, 120))]
for y in range(H):
    t = y / H
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0)
            g[y, :, :3] = [int(c0[i] * (1 - k) + c1[i] * k) for i in range(3)]
            break
g[..., 3] = 255
bg = Image.fromarray(g)

# tiny background stars
rnd = random.Random(103)
d = ImageDraw.Draw(bg)
for _ in range(90):
    x, y = rnd.randint(0, W), rnd.randint(0, 560)
    r = rnd.choice((1, 2, 2, 3))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 230, rnd.randint(120, 230)))

# light beam from the big star
sx, sy = 905, 250
beam = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(beam).polygon([(sx - 14, sy), (sx + 14, sy), (sx + 150, 1060), (sx - 110, 1060)], fill=(255, 244, 190, 70))
bg.alpha_composite(beam.filter(ImageFilter.GaussianBlur(18)))
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse((sx - 170, sy - 170, sx + 170, sy + 170), fill=(255, 245, 200, 160))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
d = ImageDraw.Draw(bg)
d.polygon(star_pts(sx, sy, 96, 30, n=8, rot=-90), fill=(255, 236, 120), outline=(20, 20, 40), width=5)
d.polygon(star_pts(sx, sy, 44, 18, n=8, rot=-67.5), fill=(255, 255, 235))

# dunes
d.ellipse((-500, 1000, 760, 1600), fill=(236, 168, 82), outline=(20, 20, 40), width=6)
d.ellipse((300, 960, 1600, 1560), fill=(248, 190, 98), outline=(20, 20, 40), width=6)
d.ellipse((-200, 1130, 1300, 1700), fill=(255, 212, 120), outline=(20, 20, 40), width=6)
# stable silhouette on far dune under the beam
bx, by = 930, 1000
if False:
  d.polygon([(bx - 60, by), (bx - 60, by - 50), (bx, by - 92), (bx + 60, by - 50), (bx + 60, by)], fill=(90, 50, 40), outline=(20, 20, 40))
  d.rectangle((bx - 18, by - 42, bx + 18, by), fill=(255, 220, 130), outline=(20, 20, 40), width=3)

# logo + header ribbon
bg.alpha_composite(logo(190), (24, 20))
rib = rounded((560, 112), 56, (255, 214, 72, 255), outline=(20, 20, 40, 255), ow=6)
rdd = ImageDraw.Draw(rib)
rdd.text((280, 58), 'SUNDAY SONG + VERSE', font=font(F_LUCKY, 46), fill=(150, 40, 120), anchor='mm')
paste_shadowed(bg, rib, (330, 40), offset=(6, 8), blur=8, alpha=90)
d = ImageDraw.Draw(bg)
text_outlined(d, (610, 196), 'Follow the star!', font(F_FRED7, 40), (255, 255, 255), outline=(22, 30, 92), ow=5)

# arched verse window (gold frame)
aw, ah = 640, 560
ar = Image.new('RGBA', (aw, ah), (0, 0, 0, 0))
ad = ImageDraw.Draw(ar)
def arch(dr, inset, fill, outline=None, width=0):
    r = aw // 2 - inset
    dr.pieslice((inset, inset, aw - inset, inset + 2 * r), 180, 360, fill=fill, outline=outline, width=width)
    dr.rectangle((inset, inset + r, aw - inset, ah - inset), fill=fill)
    if outline:
        dr.arc((inset, inset, aw - inset, inset + 2 * r), 180, 360, fill=outline, width=width)
        dr.line((inset, inset + r, inset, ah - inset), fill=outline, width=width)
        dr.line((aw - inset, inset + r, aw - inset, ah - inset), fill=outline, width=width)
        dr.line((inset, ah - inset, aw - inset, ah - inset), fill=outline, width=width)
arch(ad, 3, (20, 20, 40, 255))
arch(ad, 9, (242, 190, 60, 255))
arch(ad, 30, (255, 250, 236, 255))
ad.polygon(star_pts(aw // 2, 104, 30, 12, n=5), fill=(255, 205, 60), outline=(20, 20, 40), width=3)
verse = '"When they saw the star, they rejoiced exceedingly with great joy."'
fv = font(F_FRED7, 50)
ad.multiline_text((aw // 2, 300), wrap(ad, verse, fv, 500), font=fv, fill=(40, 30, 80), anchor='mm', align='center', spacing=14)
ad.text((aw // 2, 486), 'Matthew 2:10 (ESV)', font=font(F_FRED7, 36), fill=(170, 50, 120), anchor='mm')
paste_shadowed(bg, ar, (60, 250), offset=(8, 12), blur=12, alpha=110)

# Scout walking on the right dune
sc = fit(clean_sprite('sp/scout.png', strip_border=True), h=520)
paste_shadowed(bg, sc, (W - sc.width - 40, 1150 - sc.height + 30), offset=(8, 10), blur=10, alpha=90)

# three treasure gifts at Scout's feet (gold, frankincense, myrrh)
d = ImageDraw.Draw(bg)
for gx, gy, gw, col in ((622, 1196, 62, (255, 200, 60)), (696, 1206, 52, (120, 60, 160)), (760, 1212, 46, (40, 150, 120))):
    d.rectangle((gx, gy, gx + gw, gy + gw), fill=col, outline=(20, 20, 40), width=4)
    d.rectangle((gx + gw // 2 - 6, gy, gx + gw // 2 + 6, gy + gw), fill=(230, 40, 60), outline=(20, 20, 40), width=2)
    d.ellipse((gx + gw // 2 - 14, gy - 16, gx + gw // 2 + 14, gy + 4), fill=(230, 40, 60), outline=(20, 20, 40), width=3)

# lyric card (teal, music note badge)
lc = rounded((560, 300), 34, (18, 140, 150, 255), outline=(255, 255, 255, 255), ow=6)
ld = ImageDraw.Draw(lc)
ld.text((280, 46), 'SING IT WITH THE SQUAD', font=font(F_LUCKY, 32), fill=(255, 236, 120), anchor='mm')
lyric = '"Silent night, holy night, Son of God, love\'s pure light"'
fl = font(F_FRED7, 44)
ld.multiline_text((280, 152), wrap(ld, lyric, fl, 470), font=fl, fill=(255, 255, 255), anchor='mm', align='center', spacing=10)
ld.text((280, 262), 'Silent Night, The Boom Squad', font=font(F_FRED4, 26), fill=(210, 250, 250), anchor='mm')
paste_shadowed(bg, lc, (50, 850), offset=(8, 12), blur=12, alpha=110)
d = ImageDraw.Draw(bg)
nx, ny = 580, 860
d.ellipse((nx - 44, ny - 44, nx + 44, ny + 44), fill=(255, 214, 72), outline=(20, 20, 40), width=5)
d.ellipse((nx - 22, ny + 2, nx + 2, ny + 20), fill=(20, 20, 40))
d.line((nx, ny + 10, nx, ny - 26), fill=(20, 20, 40), width=6)
d.line((nx, ny - 26, nx + 18, ny - 14), fill=(20, 20, 40), width=6)

# takeaway + footer pill
text_outlined(d, (330, 1210), 'Jesus is the best treasure', font(F_FRED7, 42), (255, 255, 255), outline=(150, 70, 30), ow=4)
text_outlined(d, (330, 1262), 'to find!', font(F_FRED7, 46), (120, 30, 110), outline=(255, 240, 200), ow=4)
pl = rounded((440, 54), 27, (22, 30, 92, 255))
ImageDraw.Draw(pl).text((220, 28), 'Happy Sunday from Scout!', font=font(F_FRED7, 28), fill=(255, 255, 255), anchor='mm')
bg.alpha_composite(pl, (W - 470, 1278))
bg.convert('RGB').save('out/2027-01-03-verse-lyric-scout.jpg', quality=93)
print('ok')
