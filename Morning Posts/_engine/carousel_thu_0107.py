# Thu Jan 7 2027: "Which hero are you? Snow Day edition" carousel (6 slides)
# Scout, BeBot, Ratchet, Blast Captain (base-*-bsb-0 from Drive BSB Sprites). No Baboom (he is Jan 6).
# NEW layout: frosty mint-to-lavender winter sky, rolling snow hills, mitten-tag header, each hero slide in the
# hero's own color with diagonal candy-stripe band and a "You might be ___ if..." checklist clipboard card.
# Post-Christmas (after Jan 6): plain winter, no Christmas decor.
from lib import *
import os

W, H = 1080, 1350
OUT = 'out/2027-01-07'
os.makedirs(OUT, exist_ok=True)
INK = (24, 22, 48)
WHITE = (255, 255, 255)
GOLD = (255, 205, 30)

SP = {k: clean_sprite(f'sp/{k}.png', strip_border=True) for k in ['scout', 'bebot', 'ratchet', 'blastcaptain']}

HEROES = {
    'scout': dict(name='SCOUT', col=(230, 45, 55), dark=(140, 20, 30), tag='Thinks before the Squad leaps',
                  items=['You make a plan before the snowball fight',
                         'You spot the best sledding hill first',
                         'You notice when a friend is left out'],
                  pick='Snow day pick: designing the snow fort'),
    'bebot': dict(name='BEBOT', col=(30, 140, 235), dark=(15, 70, 150), tag='The smartest helper on the team',
                  items=['You ask a hundred "how does it work?" questions',
                         'You help shovel a neighbor\'s sidewalk',
                         'You love solving a tricky puzzle'],
                  pick='Snow day pick: counting snowflake shapes'),
    'ratchet': dict(name='RATCHET', col=(255, 130, 20), dark=(170, 70, 0), tag='If it can be built, he builds it',
                    items=['You build the tallest snowman on the block',
                           'You turn a cardboard box into a sled',
                           'You might be small, but your heart is BIG'],
                    pick='Snow day pick: inventing a snowball launcher'),
    'blastcaptain': dict(name='BLAST CAPTAIN', col=(60, 190, 70), dark=(20, 110, 40), tag='Leader. Protector. Always forward.',
                         items=['You are first out the door when it snows',
                                'You look out for the little kids on the hill',
                                'You cheer everybody on, even when they fall'],
                         pick='Snow day pick: leading the sled train'),
}
ORDER = ['scout', 'bebot', 'ratchet', 'blastcaptain']


def grad(top, bot):
    g = np.zeros((H, W, 4), np.uint8)
    top, bot = np.array(top), np.array(bot)
    for y in range(H):
        g[y, :, :3] = top + (bot - top) * (y / H)
    g[..., 3] = 255
    return Image.fromarray(g, 'RGBA')


def hills(bg, y0=1120, seed=3):
    d = ImageDraw.Draw(bg)
    rnd = random.Random(seed)
    # back hill (pale blue) and front hill (white), smooth sine curves
    for base, amp, col in [(y0 - 40, 50, (215, 232, 250)), (y0 + 30, 40, (255, 255, 255))]:
        ph = rnd.random() * 6
        pts = [(x, base + amp * math.sin(x / 210 + ph)) for x in range(0, W + 10, 10)]
        d.polygon(pts + [(W, H), (0, H)], fill=col)
        d.line(pts, fill=(170, 200, 235), width=4)


def frost_bg(seed, top=(160, 235, 220), bot=(190, 170, 245)):
    bg = grad(top, bot)
    snow(bg, n=80, seed=seed, rmin=3, rmax=8)
    # big soft snowflake shapes (simple 6-arm, no outlines)
    d = ImageDraw.Draw(bg)
    rnd = random.Random(seed + 7)
    for _ in range(6):
        cx, cy, r = rnd.randint(40, W - 40), rnd.randint(40, 900), rnd.randint(22, 40)
        for k in range(6):
            a = k * math.pi / 3
            d.line((cx, cy, cx + r * math.cos(a), cy + r * math.sin(a)), fill=(255, 255, 255, 170), width=5)
    return bg


def stripe_band(bg, col):
    """diagonal candy stripes in the hero color across the upper-middle (soft, transparent)"""
    band = Image.new('RGBA', (W * 2, 360), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    for x in range(-400, W * 2 + 400, 90):
        bd.polygon([(x, 0), (x + 45, 0), (x - 135, 360), (x - 180, 360)], fill=col + (60,))
    # feather all four edges so no straight cut shows
    m = np.ones((360, W * 2), np.float32)
    ramp = np.linspace(0, 1, 90)
    m[:90] *= ramp[:, None]; m[-90:] *= ramp[::-1][:, None]
    rx = np.linspace(0, 1, 300)
    m[:, :300] *= rx[None, :]; m[:, -300:] *= rx[::-1][None, :]
    a = np.array(band); a[..., 3] = (a[..., 3] * m).astype(np.uint8); band = Image.fromarray(a)
    band = band.rotate(-8, resample=Image.BICUBIC, expand=True)
    bg.alpha_composite(band, (-W // 2, 330))


def dots(bg, n, tot=6):
    d = ImageDraw.Draw(bg)
    for i in range(tot):
        x = W // 2 + (i - (tot - 1) / 2) * 34
        r = 11 if i + 1 == n else 7
        d.ellipse((x - r, H - 46 - r, x + r, H - 46 + r), fill=WHITE if i + 1 == n else (170, 180, 220),
                  outline=INK, width=2)


def ground_shadow(bg, x, y, w, h):
    gs = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gs).ellipse((x + w * .12, y + h - 26, x + w * .88, y + h + 20), fill=(40, 50, 110, 110))
    bg.alpha_composite(gs.filter(ImageFilter.GaussianBlur(12)))


def hero(bg, key, h, x, y):
    s = fit(SP[key], h=h)
    ground_shadow(bg, x, y, s.width, s.height)
    bg.alpha_composite(s, (int(x), int(y)))
    return s


def mitten_tag(text, col, w=720, h=110):
    """rounded header tag with knit-cuff stripes"""
    t = rounded((w, h), 30, col + (255,), outline=INK, ow=7)
    td = ImageDraw.Draw(t)
    td.rectangle((7, h - 34, w - 8, h - 22), fill=WHITE)
    for x in range(20, w - 20, 26):
        td.ellipse((x - 5, h - 33, x + 5, h - 23), fill=col)
    text_outlined(td, (w // 2, (h - 34) // 2 + 6), text, font(F_LUCKY, 62), WHITE, outline=INK, ow=5)
    return t


def cover():
    bg = frost_bg(1)
    hills(bg, 1110)
    d = ImageDraw.Draw(bg)
    bg.alpha_composite(logo(260), (W // 2 - 130, 34))
    text_outlined(d, (W // 2, 300), 'WHICH HERO', font(F_LUCKY, 128), WHITE, outline=INK, ow=9)
    text_outlined(d, (W // 2, 430), 'ARE YOU?', font(F_LUCKY, 150), GOLD, outline=INK, ow=10)
    tag = mitten_tag('SNOW DAY EDITION', (120, 90, 220), w=700)
    paste_shadowed(bg, tag, (W // 2 - 350, 520))
    # line-up on the snow: Ratchet shortest, Scout and BeBot kid height, Blast Captain ~1.3x
    kid = 400
    line = [('ratchet', int(kid * .86), 30), ('scout', kid, 270), ('bebot', kid, 520), ('blastcaptain', int(kid * 1.3), 740)]
    foot = 1250
    for k, h, x in line:
        hero(bg, k, h, x, foot - h)
    text_outlined(d, (W // 2, 700), 'Swipe to find your match  >', font(F_FRED7, 46), INK, outline=WHITE, ow=4)
    dots(bg, 1)
    return bg


def hero_slide(n, key, side):
    h = HEROES[key]
    bg = frost_bg(n + 20)
    stripe_band(bg, h['col'])
    hills(bg, 1150, seed=n)
    d = ImageDraw.Draw(bg)
    tag = mitten_tag(f"YOU'RE {h['name']} IF...", h['col'], w=860 if len(h['name']) > 8 else 740)
    paste_shadowed(bg, tag, (W // 2 - tag.width // 2, 50))
    sub = rounded((640, 70), 35, (255, 255, 255, 235), outline=INK, ow=5)
    ImageDraw.Draw(sub).text((320, 37), h['tag'], font=font(F_FRED7, 34), fill=h['dark'], anchor='mm')
    paste_shadowed(bg, sub, (W // 2 - 320, 185), offset=(5, 7), blur=8)

    # checklist clipboard card
    cw, ch = 600, 720
    card = rounded((cw, ch), 34, (255, 253, 245, 255), outline=INK, ow=7)
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((cw // 2 - 90, -2, cw // 2 + 90, 46), 14, fill=(150, 155, 175), outline=INK, width=5)
    f = font(F_FRED7, 38)
    y = 90
    for it in h['items']:
        cd.rounded_rectangle((34, y, 94, y + 60), 12, fill=WHITE, outline=INK, width=5)
        cd.line((46, y + 32, 60, y + 47, 84, y + 12), fill=h['col'], width=10, joint='curve')
        txt = wrap(cd, it, f, cw - 150)
        cd.multiline_text((120, y + 2), txt, font=f, fill=INK, spacing=8)
        nl = txt.count('\n') + 1
        y += max(150, nl * 48 + 50)
    pk = rounded((cw - 60, 110), 26, h['col'] + (255,), outline=INK, ow=5)
    pkd = ImageDraw.Draw(pk)
    fp = font(F_FRED7, 32)
    pkd.multiline_text(((cw - 60) // 2, 56), wrap(pkd, h['pick'], fp, cw - 110), font=fp, fill=WHITE,
                       anchor='mm', align='center', spacing=4)
    card.alpha_composite(pk, (30, ch - 140))
    card = card.rotate(1.5 if side == 'L' else -1.5, resample=Image.BICUBIC, expand=True)

    hh = {'ratchet': 560, 'scout': 640, 'bebot': 640, 'blastcaptain': 800}[key]
    s = fit(SP[key], h=hh)
    foot = 1265
    if side == 'L':   # hero left, card right
        hero(bg, key, hh, 20, foot - hh)
        paste_shadowed(bg, card, (W - card.width - 30, 300))
    else:             # card left, hero right
        hero(bg, key, hh, W - s.width - 20, foot - hh)
        paste_shadowed(bg, card, (30, 300))
    dots(bg, n + 1)
    return bg


def finale():
    bg = frost_bg(9, top=(190, 170, 245), bot=(160, 235, 220))
    hills(bg, 1110, seed=9)
    d = ImageDraw.Draw(bg)
    text_outlined(d, (W // 2, 140), 'WHO DID', font(F_LUCKY, 120), WHITE, outline=INK, ow=9)
    text_outlined(d, (W // 2, 260), 'YOU GET?', font(F_LUCKY, 130), GOLD, outline=INK, ow=10)
    pan = rounded((900, 360), 44, (255, 255, 255, 255), outline=INK, ow=7)
    pd = ImageDraw.Draw(pan)
    pd.multiline_text((450, 105), 'Comment your hero:\nScout, BeBot, Ratchet or Blast Captain!',
                      font=font(F_FRED7, 44), fill=INK, anchor='mm', align='center', spacing=10)
    pd.line((90, 195, 810, 195), fill=(210, 210, 230), width=4)
    pd.multiline_text((450, 270), 'God made every one of us different, on purpose.\n"I am fearfully and wonderfully made." Psalm 139:14',
                      font=font(F_FRED4, 31), fill=(70, 70, 110), anchor='mm', align='center', spacing=10)
    paste_shadowed(bg, pan, (W // 2 - 450, 350))
    kid = 380
    line = [('scout', kid, 40), ('ratchet', int(kid * .86), 290), ('bebot', kid, 520), ('blastcaptain', int(kid * 1.3), 760)]
    foot = 1250
    for k, h, x in line:
        hero(bg, k, h, x, foot - h)
    dots(bg, 6)
    return bg


slides = [cover()] + [hero_slide(i + 1, k, 'L' if i % 2 == 0 else 'R') for i, k in enumerate(ORDER)] + [finale()]
for i, s in enumerate(slides, 1):
    s.convert('RGB').save(f'{OUT}/2027-01-07-which-hero-{i}.jpg', quality=93)
print('ok')
