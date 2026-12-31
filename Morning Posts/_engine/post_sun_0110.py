# Sun Jan 10 2027: Sunday verse + song lyric card, Gavel (base-gavel-bsb-0 from Drive, fists, no open hands)
# Theme: first ordinary-time Sunday, "Mega Big City morning": sky-blue to mint daytime sky, puffy clouds,
# sun top-right, pastel skyline with lit windows, rooftop ledge. Layout: verse on a rooftop BILLBOARD with
# marquee bulbs (top/center-left), lyric on a red amp-style card with speaker cones (bottom-left),
# Gavel standing on the rooftop (right). Song: Rock the Squad (Power Power Up album, lyric allowed by Rule 1).
from lib import *

W, H = 1080, 1350
g = np.zeros((H, W, 4), np.uint8)
stops = [(0.0, (70, 170, 245)), (0.55, (140, 220, 240)), (1.0, (190, 245, 215))]
for y in range(H):
    t = y / H
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0)
            g[y, :, :3] = [int(c0[i] * (1 - k) + c1[i] * k) for i in range(3)]
            break
g[..., 3] = 255
bg = Image.fromarray(g)

# sun with soft glow (padded canvas so the glow fades out fully)
sun = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sun).ellipse((820, 60, 1060, 300), fill=(255, 245, 170, 170))
bg.alpha_composite(sun.filter(ImageFilter.GaussianBlur(45)))
d = ImageDraw.Draw(bg)
d.ellipse((880, 120, 1000, 240), fill=(255, 222, 80), outline=(20, 20, 40), width=5)

# puffy clouds
def cloud(cx, cy, s):
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(c)
    for dx, dy, r in ((-60, 10, 42), (-15, -18, 55), (40, 0, 46), (80, 16, 32), (-95, 22, 28)):
        cd.ellipse((cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s), fill=(255, 255, 255, 235))
    cd.ellipse((cx - 120 * s, cy + 6 * s, cx + 115 * s, cy + 52 * s), fill=(255, 255, 255, 235))
    bg.alpha_composite(c)
cloud(900, 400, 0.75)
cloud(960, 610, 0.55)

# pastel skyline (far row lighter, near row brighter) with lit windows
rnd = random.Random(110)
d = ImageDraw.Draw(bg)
far = [(-10, 760), (90, 700), (180, 800), (260, 660), (360, 740), (450, 690), (560, 780), (650, 640), (760, 720), (860, 680), (960, 760)]
for i, (x, top) in enumerate(far):
    d.rectangle((x, top, x + 110, 1100), fill=(178, 205, 240), outline=(120, 150, 200), width=3)
palette = [(255, 150, 120), (255, 200, 90), (130, 200, 160), (170, 140, 230), (110, 190, 230), (255, 170, 200)]
near = [(-20, 860, 150), (120, 900, 120), (230, 830, 140), (360, 920, 130), (480, 870, 150), (620, 940, 120)]
for i, (x, top, w) in enumerate(near):
    col = palette[i % len(palette)]
    d.rectangle((x, top, x + w, 1120), fill=col, outline=(20, 20, 40), width=5)
    for wy in range(top + 24, 1100, 46):
        for wx in range(x + 18, x + w - 24, 34):
            lit = rnd.random() < 0.55
            d.rectangle((wx, wy, wx + 18, wy + 24), fill=(255, 245, 190) if lit else (255, 255, 255, 0) if False else tuple(max(0, v - 50) for v in col), outline=(20, 20, 40), width=2)

# rooftop ledge across the bottom
d.rectangle((-10, 1110, W + 10, H + 10), fill=(120, 110, 150), outline=(20, 20, 40), width=6)
d.rectangle((-10, 1110, W + 10, 1140), fill=(160, 150, 190), outline=(20, 20, 40), width=5)
for x in range(0, W, 90):
    d.line((x, 1140, x, H), fill=(100, 92, 130), width=3)

# logo + header pill
bg.alpha_composite(logo(180), (24, 22))
hp = rounded((520, 96), 48, (140, 220, 60, 255), outline=(20, 20, 40, 255), ow=6)
ImageDraw.Draw(hp).text((260, 50), 'SUNDAY SONG + VERSE', font=font(F_LUCKY, 42), fill=(20, 60, 120), anchor='mm')
paste_shadowed(bg, hp, (300, 34), offset=(6, 8), blur=8, alpha=90)

# rooftop billboard: posts, frame, marquee bulbs, verse
bw, bh = 700, 560
bx, by = 46, 170
d = ImageDraw.Draw(bg)
for px in (bx + 150, bx + bw - 190):
    d.rectangle((px, by + bh - 10, px + 34, 1120), fill=(90, 90, 110), outline=(20, 20, 40), width=5)
    d.line((px, by + bh + 60, px + 34, by + bh + 160), fill=(20, 20, 40), width=4)
    d.line((px + 34, by + bh + 60, px, by + bh + 160), fill=(20, 20, 40), width=4)
bb = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
bd = ImageDraw.Draw(bb)
bd.rounded_rectangle((0, 0, bw - 1, bh - 1), 30, fill=(255, 120, 60), outline=(20, 20, 40), width=7)
bd.rounded_rectangle((44, 44, bw - 45, bh - 45), 18, fill=(255, 252, 240), outline=(20, 20, 40), width=5)
n_top = 13
for i in range(n_top):
    x = 22 + i * (bw - 44) / (n_top - 1)
    for yy in (22, bh - 22):
        bd.ellipse((x - 10, yy - 10, x + 10, yy + 10), fill=(255, 236, 110), outline=(20, 20, 40), width=3)
for j in range(1, 8):
    yy = 22 + j * (bh - 44) / 8
    for x in (22, bw - 22):
        bd.ellipse((x - 10, yy - 10, x + 10, yy + 10), fill=(255, 236, 110), outline=(20, 20, 40), width=3)
bd.text((bw // 2, 100), 'GOD SAYS:', font=font(F_LUCKY, 44), fill=(230, 80, 40), anchor='mm')
verse = '"Not by might, nor by power, but by my Spirit, says the LORD of hosts."'
fv = font(F_FRED7, 50)
bd.multiline_text((bw // 2, 285), wrap(bd, verse, fv, 590), font=fv, fill=(30, 40, 90), anchor='mm', align='center', spacing=14)
bd.text((bw // 2, 462), 'Zechariah 4:6 (ESV)', font=font(F_FRED7, 36), fill=(40, 130, 200), anchor='mm')
paste_shadowed(bg, bb, (bx, by), offset=(8, 12), blur=12, alpha=110)

# Gavel on the rooftop, right side (feet on the ledge line)
gv = fit(clean_sprite('sp/gavel.png', strip_border=True), h=600)
paste_shadowed(bg, gv, (W - gv.width - 30, 1160 - gv.height), offset=(8, 10), blur=10, alpha=90)

# lyric card: red amp with two speaker cones
lw, lh = 600, 300
lc = rounded((lw, lh), 30, (220, 50, 70, 255), outline=(20, 20, 40, 255), ow=6)
ld = ImageDraw.Draw(lc)
ld.rounded_rectangle((16, 16, lw - 17, 70), 16, fill=(40, 30, 50))
ld.text((lw // 2, 44), 'SING IT WITH THE SQUAD', font=font(F_LUCKY, 32), fill=(255, 225, 90), anchor='mm')
for cx in (70, lw - 70):
    ld.ellipse((cx - 44, 150 - 44, cx + 44, 150 + 44), fill=(40, 30, 50), outline=(20, 20, 40), width=4)
    ld.ellipse((cx - 22, 150 - 22, cx + 22, 150 + 22), fill=(90, 80, 110))
    ld.ellipse((cx - 8, 150 - 8, cx + 8, 150 + 8), fill=(30, 20, 40))
lyric = '"Not by our power but God\'s in me!"'
fl = font(F_FRED7, 40)
ld.multiline_text((lw // 2, 160), wrap(ld, lyric, fl, 400), font=fl, fill=(255, 255, 255), anchor='mm', align='center', spacing=8)
ld.text((lw // 2, 262), 'Rock the Squad, The Boom Squad', font=font(F_FRED4, 26), fill=(255, 220, 220), anchor='mm')
paste_shadowed(bg, lc, (40, 790), offset=(8, 12), blur=12, alpha=110)

# takeaway + footer pill
d = ImageDraw.Draw(bg)
text_outlined(d, (330, 1172), "God's power helps you", font(F_FRED7, 44), (255, 255, 255), outline=(20, 40, 90), ow=5)
text_outlined(d, (330, 1228), 'do hard things!', font(F_FRED7, 48), (255, 225, 80), outline=(20, 40, 90), ow=5)
pl = rounded((430, 54), 27, (20, 40, 90, 255))
ImageDraw.Draw(pl).text((215, 28), 'Happy Sunday from Gavel!', font=font(F_FRED7, 28), fill=(255, 255, 255), anchor='mm')
bg.alpha_composite(pl, (W - 460, 1276))
bg.convert('RGB').save('out/2027-01-10-verse-lyric-gavel.jpg', quality=93)
print('ok', gv.size)
