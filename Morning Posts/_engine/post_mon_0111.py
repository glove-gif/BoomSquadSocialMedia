# Mon Jan 11 2027: character card, Blast Captain (base-blastcaptain-bsb-3 from Drive BSB Sprites, fists only)
# Theme (new): "Hall of Heroes" museum exhibit. Deep teal damask wall, warm wood floor, gold ornate frame
# with a sky-blue sunburst behind Blast Captain (left), cream EXHIBIT placard with brass screws (right),
# red velvet rope + brass stanchions in front, long brass verse plaque at the bottom.
# Stats from theboomsquad.com/squad/blast-captain: Power 100 / Speed 95 / Heart 100. Verse 2 Cor 5:17 ESV (esv.org).
import sys, os
from lib import *

W, H = 1080, 1350
yy, xx = np.mgrid[0:H, 0:W]
t = np.clip(yy / 1040, 0, 1)[..., None]
c0, c1 = np.array([14, 92, 100]), np.array([8, 58, 70])
g = np.zeros((H, W, 4), np.uint8)
g[..., :3] = (c0 * (1 - t) + c1 * t).astype(np.uint8)
g[..., 3] = 255
bg = Image.fromarray(g)

# damask-ish diamond wallpaper
wp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
wd = ImageDraw.Draw(wp)
for row, y in enumerate(range(0, 1060, 90)):
    for x in range(-45 if row % 2 else 0, W + 90, 90):
        wd.polygon([(x, y - 26), (x + 18, y), (x, y + 26), (x - 18, y)], fill=(255, 255, 255, 18))
        wd.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 214, 90, 30))
bg.alpha_composite(wp)

# gallery spotlight glow onto the frame
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse((20, 180, 640, 1000), fill=(255, 240, 190, 60))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))

d = ImageDraw.Draw(bg)
# wainscot rail + wood floor
d.rectangle((0, 1040, W, H), fill=(150, 92, 52))
for i, x in enumerate(range(-60, W + 60, 150)):
    d.line([(x + (i % 2) * 40, 1060), (x + (i % 2) * 40, H)], fill=(120, 70, 38), width=4)
for y in (1100, 1170, 1240, 1310):
    d.line([(0, y), (W, y)], fill=(130, 78, 42), width=3)
d.rectangle((0, 1026, W, 1046), fill=(212, 160, 60))
d.line([(0, 1046), (W, 1046)], fill=(90, 50, 20), width=4)

# header
text_outlined(d, (56, 96), 'HALL OF HEROES', font(F_LUCKY, 84), (255, 214, 60), outline=(20, 30, 40), ow=8, anchor='lm')
text_outlined(d, (58, 170), 'Today\'s exhibit: The Mighty Blast Captain', font(F_FRED7, 38), (255, 255, 255), outline=(20, 30, 40), ow=4, anchor='lm')
lg = logo(200)
bg.alpha_composite(lg, (W - lg.width - 36, 52))

# gold ornate frame (left) with sky sunburst inside
fx, fy, fw, fh = 50, 226, 560, 780
frame = Image.new('RGBA', (fw, fh), (0, 0, 0, 0))
fd = ImageDraw.Draw(frame)
fd.rounded_rectangle((0, 0, fw - 1, fh - 1), 22, fill=(200, 146, 40), outline=(90, 56, 10), width=6)
fd.rounded_rectangle((16, 16, fw - 17, fh - 17), 16, fill=(246, 204, 90), outline=(150, 100, 20), width=4)
fd.rounded_rectangle((34, 34, fw - 35, fh - 35), 10, fill=(170, 116, 24))
# bead ornaments on the frame
for x in range(40, fw - 30, 34):
    fd.ellipse((x - 5, 4, x + 5, 14), fill=(255, 236, 150))
    fd.ellipse((x - 5, fh - 14, x + 5, fh - 4), fill=(255, 236, 150))
for y in range(40, fh - 30, 34):
    fd.ellipse((4, y - 5, 14, y + 5), fill=(255, 236, 150))
    fd.ellipse((fw - 14, y - 5, fw - 4, y + 5), fill=(255, 236, 150))
iw, ih = fw - 88, fh - 88
inner = Image.new('RGBA', (iw, ih), (120, 205, 250, 255))
idr = ImageDraw.Draw(inner)
cx, cy = iw // 2, int(ih * 0.42)
for k in range(24):
    a0 = math.radians(k * 15)
    a1 = math.radians(k * 15 + 7.5)
    R = 900
    if k % 2 == 0:
        idr.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))],
                    fill=(170, 228, 255, 255))
# lime cloud band at the bottom of the painting
for i, x in enumerate(range(-40, iw + 80, 110)):
    idr.ellipse((x, ih - 150 + (i % 2) * 20, x + 170, ih + 40), fill=(255, 255, 255, 235))
sun = Image.new('RGBA', (iw, ih), (0, 0, 0, 0))
ImageDraw.Draw(sun).ellipse((cx - 190, cy - 190, cx + 190, cy + 190), fill=(255, 255, 235, 200))
inner.alpha_composite(sun.filter(ImageFilter.GaussianBlur(40)))
frame.alpha_composite(inner, (44, 44))
fd = ImageDraw.Draw(frame)
fd.rectangle((44, 44, 44 + iw, 44 + ih), outline=(90, 56, 10), width=4)
paste_shadowed(bg, frame, (fx, fy), offset=(12, 16), blur=16, alpha=120)

bc = fit(clean_sprite('sp/base_blastcaptain_3.png', strip_border=True), h=700)
bx = fx + fw // 2 - bc.width // 2
by = fy + fh - 46 - bc.height
paste_shadowed(bg, bc, (bx, by), offset=(6, 8), blur=10, alpha=70)

# exhibit placard (right)
px, py, pw, ph = 636, 236, 404, 770
card = rounded((pw, ph), 20, (252, 246, 228, 255), outline=(90, 56, 10, 255), ow=6)
cd = ImageDraw.Draw(card)
cd.rounded_rectangle((16, 16, pw - 16, 112), 14, fill=(20, 30, 40))
cd.text((pw // 2, 46), 'EXHIBIT  No. 7', font=font(F_FRED7, 26), fill=(255, 214, 60), anchor='mm')
cd.text((pw // 2, 86), 'BLAST CAPTAIN', font=font(F_LUCKY, 44), fill=(120, 205, 250), anchor='mm')
for sx, sy in ((30, 130), (pw - 30, 130), (30, ph - 26), (pw - 30, ph - 26)):
    cd.ellipse((sx - 9, sy - 9, sx + 9, sy + 9), fill=(212, 160, 60), outline=(90, 56, 10), width=2)
    cd.line([(sx - 5, sy), (sx + 5, sy)], fill=(90, 56, 10), width=2)
cd.text((pw // 2, 150), 'Leader. Protector. Always forward.', font=font(F_FRED7, 21), fill=(30, 120, 60), anchor='mm')
y = 180
for lab, val, col in (('POWER', 100, (255, 110, 60)), ('SPEED', 95, (60, 180, 240)), ('HEART', 100, (240, 60, 110))):
    cd.text((28, y + 18), lab, font=font(F_LUCKY, 30), fill=(20, 30, 40), anchor='lm')
    cd.rounded_rectangle((150, y + 4, pw - 28, y + 32), 14, fill=(236, 228, 206), outline=(20, 30, 40), width=3)
    cd.rounded_rectangle((154, y + 8, 154 + int((pw - 186) * val / 100), y + 28), 11, fill=col)
    y += 44
fh_, fb = font(F_LUCKY, 27), font(F_FRED7, 25)
y += 8
for lab, txt, col in (('POWERS', 'Flight, strength and energy blasts!', (200, 80, 30)),
                      ('GEAR', 'The Trusty Boomerang. It comes back when he calls it!', (30, 110, 200)),
                      ('FUN FACT', 'He\'s the world\'s greatest hero AND Baboom and Buster\'s dad!', (170, 60, 150)),
                      ('HERO TRAIT', 'He trains new heroes and hands the glory forward.', (30, 130, 70))):
    cd.text((28, y), lab, font=fh_, fill=col, anchor='la')
    y += 30
    wt = wrap(cd, txt, fb, pw - 56)
    cd.multiline_text((28, y), wt, font=fb, fill=(20, 30, 40), anchor='la', spacing=4)
    y += (wt.count('\n') + 1) * 31 + 8
if y > ph - 40:
    sys.exit(f'card overflow {y}')
paste_shadowed(bg, card, (px, py), offset=(10, 14), blur=14, alpha=110)

# velvet rope + brass stanchions in front of the exhibit
d = ImageDraw.Draw(bg)
posts = [70, 540, 1010]
ry = 1060
rope = []
for a, b in zip(posts, posts[1:]):
    for i in range(41):
        tt = i / 40
        rope.append((a + (b - a) * tt, ry + 58 * math.sin(math.pi * tt)))
d.line(rope, fill=(120, 10, 30), width=18, joint='curve')
d.line([(x, y - 5) for x, y in rope], fill=(200, 40, 60), width=5, joint='curve')
for x in posts:
    d.rounded_rectangle((x - 9, ry - 10, x + 9, 1180), 6, fill=(212, 160, 60), outline=(90, 56, 10), width=3)
    d.ellipse((x - 20, ry - 34, x + 20, ry + 4), fill=(240, 196, 80), outline=(90, 56, 10), width=3)
    d.ellipse((x - 36, 1170, x + 36, 1194), fill=(200, 146, 40), outline=(90, 56, 10), width=3)

# brass verse plaque
vw, vh = 1000, 118
vs = rounded((vw, vh), 20, (214, 164, 64, 255), outline=(90, 56, 10, 255), ow=5)
vd = ImageDraw.Draw(vs)
vd.rounded_rectangle((10, 10, vw - 10, vh - 10), 14, outline=(255, 232, 150), width=2)
vd.text((vw // 2, 40), '"If anyone is in Christ, he is a new creation."', font=font(F_FRED7, 36), fill=(40, 24, 6), anchor='mm')
vd.text((vw // 2, 84), 'BLAST CAPTAIN\'S VERSE:  2 Corinthians 5:17 (ESV)', font=font(F_LUCKY, 28), fill=(110, 20, 30), anchor='mm')
paste_shadowed(bg, vs, (40, 1188), offset=(8, 10), blur=10, alpha=110)

d = ImageDraw.Draw(bg)
text_outlined(d, (W // 2, 1326), 'Which power would YOU pick: flight, strength or energy blasts?', font(F_FRED7, 27), (255, 255, 255), outline=(40, 20, 10), ow=4)
os.makedirs('out', exist_ok=True)
bg.convert('RGB').save('out/2027-01-11-character-card-blastcaptain.jpg', quality=93)
print('ok', y, bc.size, (bx, by))
