# Wed Jan 6 2027 (Epiphany): Bible verse graphic, Baboom (air-baboom-bsb-0, jumping, no cape)
# Isaiah 60:1 ESV (verified on esv.org + bible.com ESV)
# NEW layout: royal purple-to-magenta night, soft gold light rays rising from behind Baboom (bottom-right),
# gold sparkle stars, ARISE & SHINE header, verse on a tilted cream card with gold double frame + crown,
# small purple date pill, yellow takeaway pill bottom-left.
from lib import *

W, H = 1080, 1350
INK = (34, 16, 64)
GOLD = (255, 200, 40)

# background: radial purple -> magenta
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt((xx - 760) ** 2 + (yy - 1150) ** 2) / 1400
r = np.clip(r, 0, 1)[..., None]
inner, outer = np.array([170, 50, 150]), np.array([52, 22, 120])
g = (inner * (1 - r) + outer * r).astype(np.uint8)
bg = Image.fromarray(np.dstack([g, np.full((H, W), 255, np.uint8)]), 'RGBA')

# soft gold light rays from behind Baboom; drawn on a padded canvas, blurred, radially faded (no hard edges)
PAD = 400
rays = Image.new('RGBA', (W + 2 * PAD, H + 2 * PAD), (0, 0, 0, 0))
rd = ImageDraw.Draw(rays)
cx, cy = 780 + PAD, 1020 + PAD
for i in range(18):
    a0 = math.radians(i * 20 - 4)
    a1 = math.radians(i * 20 + 5)
    L = 2200
    rd.polygon([(cx, cy), (cx + L * math.cos(a0), cy + L * math.sin(a0)), (cx + L * math.cos(a1), cy + L * math.sin(a1))],
               fill=(255, 214, 90, 70))
rays = rays.filter(ImageFilter.GaussianBlur(10))
ra = np.array(rays)
ry, rx = np.mgrid[0:rays.height, 0:rays.width]
fade = np.clip(1 - np.sqrt((rx - cx) ** 2 + (ry - cy) ** 2) / 1250, 0, 1)
ra[..., 3] = (ra[..., 3] * fade).astype(np.uint8)
bg.alpha_composite(Image.fromarray(ra).crop((PAD, PAD, PAD + W, PAD + H)))
# warm glow pool behind Baboom (background light, fully feathered)
glow = Image.new('RGBA', (W + 600, H + 600), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse((780 + 300 - 330, 1020 + 300 - 330, 780 + 300 + 330, 1020 + 300 + 330), fill=(255, 210, 90, 120))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)).crop((300, 300, 300 + W, 300 + H)))

d = ImageDraw.Draw(bg, 'RGBA')
# sparkles: 4-point stars + dots
rnd = random.Random(106)
for _ in range(46):
    x, y = rnd.randint(20, W - 20), rnd.randint(20, H - 20)
    s = rnd.randint(6, 16)
    c = rnd.choice([(255, 230, 120), (255, 255, 255), (255, 190, 220)]) + (rnd.randint(140, 230),)
    if rnd.random() < .55:
        d.polygon([(x, y - s * 1.8), (x + s * .35, y - s * .35), (x + s * 1.8, y), (x + s * .35, y + s * .35),
                   (x, y + s * 1.8), (x - s * .35, y + s * .35), (x - s * 1.8, y), (x - s * .35, y - s * .35)], fill=c)
    else:
        d.ellipse((x - s / 3, y - s / 3, x + s / 3, y + s / 3), fill=c)

# header
text_outlined(d, (430, 112), 'ARISE & SHINE!', font(F_LUCKY, 96), (255, 226, 70), outline=INK, ow=8)
pill = rounded((520, 64), 32, (255, 255, 255, 255), outline=INK, ow=5)
pd = ImageDraw.Draw(pill)
pd.text((260, 34), 'WEDNESDAY WORD  •  EPIPHANY', font=font(F_FRED7, 30), fill=(120, 40, 160), anchor='mm')
paste_shadowed(bg, pill, (170, 186), offset=(5, 7), blur=6, alpha=90)
bg.alpha_composite(logo(200), (W - 222, 30))

# verse card: cream with gold double frame + crown on top
CW, CH = 700, 600
card = Image.new('RGBA', (CW, CH + 70), (0, 0, 0, 0))
cd = ImageDraw.Draw(card)
cd.rounded_rectangle((0, 70, CW - 1, CH + 69), 40, fill=(255, 250, 236, 255), outline=INK, width=7)
cd.rounded_rectangle((22, 92, CW - 23, CH + 47), 28, outline=GOLD + (255,), width=8)
cd.rounded_rectangle((36, 106, CW - 37, CH + 33), 22, outline=(230, 160, 30, 255), width=3)
# crown
cx0 = CW // 2
crown = [(cx0 - 80, 110), (cx0 - 92, 30), (cx0 - 44, 68), (cx0, 8), (cx0 + 44, 68), (cx0 + 92, 30), (cx0 + 80, 110)]
cd.polygon(crown, fill=GOLD + (255,), outline=INK)
cd.line(crown + [crown[0]], fill=INK, width=6, joint='curve')
for px, py, col in [(cx0 - 92, 30, (240, 60, 90)), (cx0, 8, (60, 160, 255)), (cx0 + 92, 30, (60, 200, 110))]:
    cd.ellipse((px - 13, py - 13, px + 13, py + 13), fill=col + (255,), outline=INK, width=4)
cd.ellipse((cx0 - 14, 76, cx0 + 14, 104), fill=(240, 60, 90, 255), outline=INK, width=4)
verse = '"Arise, shine, for your light has come, and the glory of the LORD has risen upon you."'
f = font(F_FRED7, 54)
cd.multiline_text((CW // 2, 70 + 270), wrap(cd, verse, f, 590), font=f, fill=INK, anchor='mm', align='center', spacing=16)
cd.text((CW // 2, 70 + CH - 90), 'Isaiah 60:1 (ESV)', font=font(F_FRED7, 40), fill=(150, 40, 170), anchor='mm')
card = card.rotate(2.5, resample=Image.BICUBIC, expand=True)
paste_shadowed(bg, card, (34, 262), offset=(10, 14), blur=14, alpha=130)

# Baboom jumping bottom-right, soft ground shadow only (no stroke/halo on sprite)
bab = fit(clean_sprite('sp/air-baboom-bsb-0.png', strip_border=True), h=600)
# clear the white sticker-gap pocket between the raised arm and the head (found at 3x zoom)
_a = np.array(bab)
_wh = ((_a[..., :3].min(axis=2) > 200) & (_a[..., 3] > 40)).astype(np.uint8)
_n, _lab = cv2.connectedComponents(_wh, connectivity=4)
_pk = (_lab == _lab[180, 229]) & (_lab[180, 229] > 0)
_pk = cv2.dilate(_pk.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (_a[..., :3].min(axis=2) > 150)
_a[..., 3] = np.where(_pk, 0, _a[..., 3])
bab = Image.fromarray(_a)
bx, by = W - bab.width - 30, H - bab.height - 60
gs = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(gs).ellipse((bx + 70, H - 70, bx + bab.width - 50, H - 30), fill=(30, 0, 50, 120))
bg.alpha_composite(gs.filter(ImageFilter.GaussianBlur(12)))
bg.alpha_composite(bab, (bx, by))

# takeaway pill bottom-left
tk = rounded((560, 270), 40, (255, 222, 60, 255), outline=INK, ow=7)
kd = ImageDraw.Draw(tk)
kd.text((280, 54), 'BABOOM SAYS:', font=font(F_LUCKY, 46), fill=(150, 40, 170), anchor='mm')
fk = font(F_FRED7, 38)
kd.multiline_text((280, 165), wrap(kd, "Jesus is the light for everyone! Let His light shine through you today.", fk, 500),
                  font=fk, fill=INK, anchor='mm', align='center', spacing=8)
paste_shadowed(bg, tk, (36, H - 320), offset=(8, 10), blur=10, alpha=120)

bg.convert('RGB').save('out/2027-01-06-verse-baboom.jpg', quality=93)
bab.save('out/_baboom_layer.png')
print('ok', bab.size, (bx, by))
