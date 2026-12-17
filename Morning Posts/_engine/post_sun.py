# Sun Dec 20 2026: Sunday verse + song lyric card, BeBot, starry night / gold theme
from lib import *

W, H = 1080, 1350
# vertical gradient night sky
g = np.zeros((H, W, 4), np.uint8)
top, bot = np.array([16, 28, 84]), np.array([58, 30, 110])
for y in range(H):
    t = y / H
    g[y, :, :3] = (top * (1 - t) + bot * t).astype(np.uint8)
g[..., 3] = 255
bg = Image.fromarray(g)
_r = random.Random(20); _d = ImageDraw.Draw(bg)
for _ in range(110):
    x, y = _r.randint(0, W), _r.randint(0, H)
    if (40 < x < 1040 and 280 < y < 740) or (380 < x < 1060 and 750 < y < 1340) or (20 < x < 360 and 760 < y < 1330):
        continue
    r = _r.choice([1, 2, 2, 3]); _d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, _r.randint(120, 230)))
# star of Bethlehem with rays
rays = Image.new('RGBA', (W, H), (0, 0, 0, 0))
rd = ImageDraw.Draw(rays)
cx, cy = 900, 170
for i in range(16):
    a = math.radians(i * 22.5)
    rd.polygon([(cx, cy), (cx + 900 * math.cos(a - 0.04), cy + 900 * math.sin(a - 0.04)),
                (cx + 900 * math.cos(a + 0.04), cy + 900 * math.sin(a + 0.04))], fill=(255, 220, 120, 26))
rays = rays.filter(ImageFilter.GaussianBlur(6))
bg.alpha_composite(rays)
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse((cx - 110, cy - 110, cx + 110, cy + 110), fill=(255, 220, 120, 120))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
d = ImageDraw.Draw(bg)
d.polygon(star_pts(cx, cy, 78, 30, n=4, rot=-90), fill=(255, 226, 110, 255))
d.polygon(star_pts(cx, cy, 44, 18, n=4, rot=-45), fill=(255, 245, 200, 255))

bg.alpha_composite(logo(220), (30, 26))
text_outlined(d, (120 + 300, 210), 'SUNDAY SONG + VERSE', font(F_LUCKY, 62), (255, 214, 0), outline=(30, 14, 60), ow=6)

# verse panel
vp = rounded((960, 430), 36, (255, 255, 255, 255), outline=(255, 214, 0, 255), ow=6)
vd = ImageDraw.Draw(vp)
verse = '"For unto you is born this day in the city of David a Savior, who is Christ the Lord."'
f = font(F_FRED7, 50)
vd.multiline_text((480, 190), wrap(vd, verse, f, 860), font=f, fill=(24, 28, 80), anchor='mm', align='center', spacing=14)
vd.text((480, 375), 'Luke 2:11 (ESV)', font=font(F_FRED7, 38), fill=(200, 40, 60), anchor='mm')
paste_shadowed(bg, vp, (60, 290))

# lyric panel (no speech tail)
lp = rounded((640, 330), 32, (18, 150, 80, 255), outline=(255, 255, 255, 255), ow=6)
ld = ImageDraw.Draw(lp)
ld.text((34, 22), 'WE SING IT LIKE THIS:', font=font(F_LUCKY, 34), fill=(255, 214, 0))
lyric = '"The greatest hero ever came in a manger for real!"'
fl = font(F_FRED7, 44)
ld.multiline_text((320, 160), wrap(ld, lyric, fl, 570), font=fl, fill=(255, 255, 255), anchor='mm', align='center', spacing=10)
ld.text((320, 288), 'from Joy to the World by The Boom Squad', font=font(F_FRED4, 30), fill=(220, 255, 230), anchor='mm')
paste_shadowed(bg, lp, (400, 770))

# BeBot with soft glow, bottom-left
bb = fit(clean_sprite('sp/bebot.png'), h=520)
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(gl).ellipse((20, 760, 420, 1300), fill=(120, 200, 255, 90))
bg.alpha_composite(gl.filter(ImageFilter.GaussianBlur(50)))
paste_shadowed(bg, bb, (40, 790))

d = ImageDraw.Draw(bg)
text_outlined(d, (700, 1180), 'Jesus is the greatest', font(F_FRED7, 44), (255, 255, 255), outline=(30, 14, 60), ow=4)
text_outlined(d, (700, 1236), 'hero of all!', font(F_FRED7, 44), (255, 255, 255), outline=(30, 14, 60), ow=4)
text_outlined(d, (700, 1300), 'Merry Christmas from the Squad', font(F_FRED4, 30), (255, 226, 140), outline=(30, 14, 60), ow=3)
bg.convert('RGB').save('out/2026-12-20-verse-lyric-bebot.jpg', quality=93)
print('ok')
