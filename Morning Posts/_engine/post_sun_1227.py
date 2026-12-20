# Sun Dec 27 2026: Sunday verse + song lyric card, Buster (base-buster-bsb-0)
# Theme: winter sunrise (coral to gold), snowy hills, gold sunburst; verse on a hanging parchment scroll (top),
# lyric on a red music-staff ribbon with notes (left), Buster standing on the hill (right).
from lib import *

W, H = 1080, 1350
g = np.zeros((H, W, 4), np.uint8)
top, mid, bot = np.array([255, 120, 110]), np.array([255, 178, 102]), np.array([255, 226, 150])
for y in range(H):
    t = y / H
    c = top * (1 - t * 2) + mid * (t * 2) if t < 0.5 else mid * (2 - t * 2) + bot * (t * 2 - 1)
    g[y, :, :3] = c.astype(np.uint8)
g[..., 3] = 255
bg = Image.fromarray(g)

# sunburst behind Buster
sb = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sb)
cx, cy = 820, 900
for i in range(24):
    a = math.radians(i * 15)
    sd.polygon([(cx, cy), (cx + 1400 * math.cos(a - 0.09), cy + 1400 * math.sin(a - 0.09)),
                (cx + 1400 * math.cos(a + 0.09), cy + 1400 * math.sin(a + 0.09))], fill=(255, 245, 200, 60))
bg.alpha_composite(sb)
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse((cx - 260, cy - 260, cx + 260, cy + 260), fill=(255, 250, 220, 150))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))

# snowy hills
d = ImageDraw.Draw(bg)
d.ellipse((-400, 1120, 900, 1700), fill=(236, 246, 255, 255), outline=(20, 20, 40, 255), width=6)
d.ellipse((380, 1060, 1500, 1640), fill=(250, 252, 255, 255), outline=(20, 20, 40, 255), width=6)
# little evergreen trees on left hill
for tx, ty, s in ():
    for k in range(3):
        w2, hh = int((70 - k * 16) * s), int(60 * s)
        y0 = ty - int(k * 42 * s)
        d.polygon([(tx, y0 - hh), (tx - w2, y0), (tx + w2, y0)], fill=(30, 130, 70), outline=(20, 20, 40))
    d.rectangle((tx - 8 * s, ty, tx + 8 * s, ty + 22 * s), fill=(120, 70, 40), outline=(20, 20, 40))
snow(bg, n=70, seed=27, rmin=3, rmax=7, alpha=(140, 230))

# logo top-left, header
lg = logo(200)
bg.alpha_composite(lg, (24, 18))
d = ImageDraw.Draw(bg)
text_outlined(d, (640, 70), 'SUNDAY SONG', font(F_LUCKY, 66), (255, 255, 255), outline=(150, 30, 40), ow=7)
text_outlined(d, (640, 140), '+ VERSE', font(F_LUCKY, 52), (255, 230, 90), outline=(150, 30, 40), ow=6)

# parchment scroll with verse
scw, sch = 940, 430
sc = Image.new('RGBA', (scw, sch + 60), (0, 0, 0, 0))
scd = ImageDraw.Draw(sc)
scd.rounded_rectangle((30, 30, scw - 30, sch + 30), 18, fill=(255, 248, 225, 255), outline=(20, 20, 40, 255), width=6)
for x0 in (0, scw - 70):  # rolled ends
    scd.rounded_rectangle((x0, 10, x0 + 70, sch + 50), 34, fill=(240, 215, 160, 255), outline=(20, 20, 40, 255), width=6)
    scd.line((x0 + 35, 26, x0 + 35, sch + 34), fill=(200, 160, 100, 255), width=4)
verse = '"Glory to God in the highest, and on earth peace among those with whom he is pleased!"'
fv = font(F_FRED7, 52)
scd.multiline_text((scw // 2, 205), wrap(scd, verse, fv, 720), font=fv, fill=(60, 30, 20), anchor='mm', align='center', spacing=14)
scd.text((scw // 2, 395), 'Luke 2:14 (ESV)', font=font(F_FRED7, 38), fill=(190, 40, 50), anchor='mm')
paste_shadowed(bg, sc, (70, 190), offset=(8, 12), blur=12, alpha=100)

# Buster on the right hill
bu = fit(clean_sprite('sp/buster.png'), h=560)
paste_shadowed(bg, bu, (W - bu.width - 50, 1160 - bu.height + 40), offset=(8, 10), blur=10, alpha=90)

# lyric ribbon with music staff (left)
rb = rounded((600, 390), 30, (200, 36, 50, 255), outline=(255, 255, 255, 255), ow=6)
rd = ImageDraw.Draw(rb)
for k in range(5):
    rd.line((26, 82 + k * 12, 574, 82 + k * 12), fill=(255, 200, 200, 150), width=2)
for nx, ny in ((70, 106), (150, 94), (440, 112), (520, 100)):
    rd.ellipse((nx - 13, ny - 9, nx + 13, ny + 9), fill=(255, 230, 90), outline=(20, 20, 40), width=3)
    rd.line((nx + 11, ny, nx + 11, ny - 46), fill=(20, 20, 40), width=4)
rd.text((300, 36), 'WE SING IT LIKE THIS', font=font(F_LUCKY, 34), fill=(255, 255, 255), anchor='mm',
        stroke_width=4, stroke_fill=(120, 10, 20))
lyric = '"Glory to God in the highest, that\'s what it means!"'
fl = font(F_FRED7, 46)
rd.multiline_text((300, 240), wrap(rd, lyric, fl, 520), font=fl, fill=(255, 255, 255), anchor='mm', align='center', spacing=10)
rd.text((300, 352), 'Angels We Have Heard on High, The Boom Squad', font=font(F_FRED4, 23), fill=(255, 220, 220), anchor='mm')
paste_shadowed(bg, rb, (50, 690), offset=(8, 12), blur=12, alpha=110)

# takeaway
d = ImageDraw.Draw(bg)
text_outlined(d, (330, 1150), 'Sing it like the angels:', font(F_FRED7, 42), (255, 255, 255), outline=(150, 30, 40), ow=4)
text_outlined(d, (330, 1205), 'Jesus brings us peace!', font(F_FRED7, 46), (255, 230, 90), outline=(150, 30, 40), ow=4)
pl = rounded((700, 64), 32, (40, 60, 110, 255))
ImageDraw.Draw(pl).text((350, 33), 'Merry Christmas from Buster and the Squad', font=font(F_FRED7, 30), fill=(255, 255, 255), anchor='mm')
bg.alpha_composite(pl, (W // 2 - 350, 1262))
bg.convert('RGB').save('out/2026-12-27-verse-lyric-buster.jpg', quality=93)
print('ok')
