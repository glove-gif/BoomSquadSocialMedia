# Mon Dec 28 2026: character card, BeBot (sp-bebot-bsb-0, holding the Squadlink Super Computer)
# Theme: evergreen green + gold confetti dots, holly corners; layout: big BeBot left, "SQUADLINK HERO FILE" monitor
# panel right with stat bars (site stats Power 50 / Speed 50 / Heart 100), gear, fun fact, verse tie-in strip at bottom.
from lib import *

W, H = 1080, 1350
g = np.zeros((H, W, 4), np.uint8)
c0, c1 = np.array([20, 120, 70]), np.array([6, 60, 40])
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt((xx - 300) ** 2 + (yy - 700) ** 2) / 1100
t = np.clip(r, 0, 1)[..., None]
g[..., :3] = (c0 * (1 - t) + c1 * t).astype(np.uint8)
g[..., 3] = 255
bg = Image.fromarray(g)
d = ImageDraw.Draw(bg)
rnd = random.Random(28)
for _ in range(120):
    x, y = rnd.randint(0, W), rnd.randint(0, H)
    rr = rnd.choice([3, 4, 5, 6])
    col = rnd.choice([(255, 214, 0), (255, 240, 160), (255, 255, 255)])
    d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (rnd.randint(110, 220),))


def holly(cx, cy, s, flip=1):
    for ang in (-35, 35):
        a = math.radians(ang + (180 if flip < 0 else 0))
        lx, ly = cx + 70 * s * math.cos(a), cy + 70 * s * math.sin(a)
        pts = []
        for k in range(9):
            tt = k / 8
            px = cx + (lx - cx) * tt; py = cy + (ly - cy) * tt
            nx, ny = -(ly - cy) / (70 * s), (lx - cx) / (70 * s)
            w2 = 26 * s * math.sin(math.pi * tt) * (1 if k % 2 == 0 else 0.6)
            pts.append((px + nx * w2, py + ny * w2))
        for k in range(8, -1, -1):
            tt = k / 8
            px = cx + (lx - cx) * tt; py = cy + (ly - cy) * tt
            nx, ny = -(ly - cy) / (70 * s), (lx - cx) / (70 * s)
            w2 = 26 * s * math.sin(math.pi * tt) * (1 if k % 2 == 0 else 0.6)
            pts.append((px - nx * w2, py - ny * w2))
        d.polygon(pts, fill=(40, 170, 80), outline=(10, 40, 20))
    for ox, oy in ((-12, 4), (12, 4), (0, -12)):
        d.ellipse((cx + ox * s - 14 * s, cy + oy * s - 14 * s, cx + ox * s + 14 * s, cy + oy * s + 14 * s),
                  fill=(220, 30, 50), outline=(60, 0, 10), width=3)


holly(W - 75, H - 60, 0.9, flip=-1); holly(70, H - 60, 0.9)

# header
lg = logo(230)
bg.alpha_composite(lg, (W - lg.width - 30, 18))
text_outlined(d, (60, 80), 'MEET THE HERO', font(F_LUCKY, 76), (255, 214, 0), outline=(10, 40, 20), ow=8, anchor='lm')
text_outlined(d, (60, 160), 'BeBot: the smartest helper on the team!', font(F_FRED7, 40), (255, 255, 255), outline=(10, 40, 20), ow=4, anchor='lm')

# BeBot big, left, on a gold spotlight disc
disc = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(disc).ellipse((40, 1010, 480, 1110), fill=(255, 214, 0, 140))
bg.alpha_composite(disc.filter(ImageFilter.GaussianBlur(6)))
bb = fit(clean_sprite('sp/bebot_sp.png'), h=780)
paste_shadowed(bg, bb, (250 - bb.width // 2 + 10, 1070 - bb.height), offset=(8, 10), blur=12, alpha=100)

# monitor panel (Squadlink hero file)
mw, mh = 560, 800
mon = rounded((mw, mh), 34, (20, 30, 70, 255), outline=(20, 20, 40, 255), ow=8)
md = ImageDraw.Draw(mon)
md.rounded_rectangle((18, 18, mw - 18, mh - 18), 24, fill=(14, 60, 120, 255), outline=(120, 220, 255, 255), width=4)
md.rounded_rectangle((18, 18, mw - 18, 92), 24, fill=(255, 214, 0, 255))
md.rectangle((18, 60, mw - 18, 92), fill=(255, 214, 0, 255))
md.text((mw // 2, 56), 'SQUADLINK HERO FILE', font=font(F_LUCKY, 40), fill=(20, 30, 70), anchor='mm')
md.text((mw // 2, 150), 'BEBOT', font=font(F_LUCKY, 92), fill=(255, 255, 255), anchor='mm',
        stroke_width=6, stroke_fill=(10, 20, 50))
# stat bars
y = 230
for lab, val, col in (('POWER', 50, (255, 120, 40)), ('SPEED', 50, (80, 200, 255)), ('HEART', 100, (255, 70, 110))):
    md.text((44, y + 20), lab, font=font(F_LUCKY, 34), fill=(255, 255, 255), anchor='lm')
    md.rounded_rectangle((190, y + 4, 510, y + 36), 16, fill=(10, 25, 60), outline=(255, 255, 255), width=3)
    md.rounded_rectangle((194, y + 8, 194 + int(312 * val / 100), y + 32), 13, fill=col)
    y += 58
fh, fb = font(F_LUCKY, 32), font(F_FRED7, 33)
y += 14
for lab, txt, col in (('GEAR', 'Squadlink Super Computer with maps and plans', (255, 214, 0)),
                      ('FUN FACT', 'Finds the answer before you finish asking!', (120, 220, 255)),
                      ('HERO TRAIT', 'Always ready to help a friend!', (140, 235, 150))):
    md.text((44, y), lab, font=fh, fill=col, anchor='la')
    y += 40
    wt = wrap(md, txt, fb, 470)
    md.multiline_text((44, y), wt, font=fb, fill=(255, 255, 255), anchor='la', spacing=6)
    y += (wt.count('\n') + 1) * 41 + 16
mon_stand = Image.new('RGBA', (mw, mh + 40), (0, 0, 0, 0))
mon_stand.alpha_composite(mon, (0, 0))
paste_shadowed(bg, mon_stand, (490, 225), offset=(10, 14), blur=14, alpha=120)

# verse strip
vs = rounded((980, 190), 30, (255, 250, 235, 255), outline=(255, 214, 0, 255), ow=7)
vd = ImageDraw.Draw(vs)
vd.text((490, 52), '"Bear one another\'s burdens,', font=font(F_FRED7, 44), fill=(20, 60, 40), anchor='mm')
vd.text((490, 104), 'and so fulfill the law of Christ."', font=font(F_FRED7, 44), fill=(20, 60, 40), anchor='mm')
vd.text((490, 154), 'Galatians 6:2 (ESV)  |  BeBot\'s verse', font=font(F_FRED7, 32), fill=(200, 30, 50), anchor='mm')
paste_shadowed(bg, vs, (50, 1060), offset=(8, 12), blur=12, alpha=110)

d = ImageDraw.Draw(bg)
text_outlined(d, (W // 2, 1300), 'You can be a helper hero this week too!', font(F_FRED7, 38), (255, 255, 255), outline=(10, 40, 20), ow=4)
bg.convert('RGB').save('out/2026-12-28-character-card-bebot.jpg', quality=93)
print('ok')
