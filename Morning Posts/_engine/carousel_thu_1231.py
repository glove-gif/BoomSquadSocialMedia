# Thu Dec 31 2026: "This or That: New Year's Eve edition" carousel (5 slides)
# Host Blast Captain (dance-blastcaptain-bsb-0); Baboom, Buster, BeBot (dance-*-bsb-0) each ask one question.
# Midnight navy + fireworks, split pink/teal option cards with a gold OR badge, ornament + snow accents (Christmas season)
from lib import *
import os

W, H = 1080, 1350
OUT = 'out/2026-12-31'
os.makedirs(OUT, exist_ok=True)
INK = (20, 18, 44)
GOLD = (255, 205, 30)
PINK = (255, 80, 150)
TEAL = (0, 190, 200)

SP = {k: clean_sprite(f'sp/{k}.png', strip_border=True) for k in ['blastcaptain', 'baboom', 'buster', 'bebot']}


def sky(seed):
    g = np.zeros((H, W, 4), np.uint8)
    top, bot = np.array([16, 20, 70]), np.array([70, 30, 120])
    for y in range(H):
        g[y, :, :3] = top + (bot - top) * (y / H)
    g[..., 3] = 255
    im = Image.fromarray(g, 'RGBA')
    d = ImageDraw.Draw(im, 'RGBA')
    rnd = random.Random(seed)
    for _ in range(70):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.choice([2, 2, 3, 4])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randint(110, 230)))
    # fireworks bursts (soft, no outlines)
    fw = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fw)
    for cx, cy, col in [(150, 140, (255, 214, 0)), (930, 120, (255, 90, 170)), (880, 520, (80, 220, 255))]:
        cx += rnd.randint(-30, 30)
        for k in range(18):
            a = k * math.pi * 2 / 18
            r1, r2 = 30, 110
            fd.line((cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + r2 * math.cos(a), cy + r2 * math.sin(a)),
                    fill=col + (200,), width=6)
            fd.ellipse((cx + r2 * math.cos(a) - 6, cy + r2 * math.sin(a) - 6, cx + r2 * math.cos(a) + 6,
                        cy + r2 * math.sin(a) + 6), fill=col + (230,))
    im.alpha_composite(fw.filter(ImageFilter.GaussianBlur(1.5)))
    return im


def ornaments(bg):
    """hanging ornaments along the top edge (Christmas season)"""
    d = ImageDraw.Draw(bg)
    for x, L, col in [(70, 120, (230, 40, 60)), (1010, 90, (40, 170, 90))]:
        d.line((x, 0, x, L), fill=(230, 230, 240), width=3)
        d.rectangle((x - 9, L - 4, x + 9, L + 8), fill=(200, 170, 60), outline=INK, width=2)
        d.ellipse((x - 34, L + 6, x + 34, L + 74), fill=col, outline=INK, width=4)
        d.ellipse((x - 18, L + 18, x - 6, L + 30), fill=(255, 255, 255, 200))


def dots(bg, n, tot=5):
    d = ImageDraw.Draw(bg)
    for i in range(tot):
        x = W // 2 + (i - (tot - 1) / 2) * 34
        r = 11 if i + 1 == n else 7
        d.ellipse((x - r, H - 50 - r, x + r, H - 50 + r), fill=(255, 255, 255) if i + 1 == n else (150, 150, 200),
                  outline=INK, width=2)


def ground_shadow(bg, x, y, w, h):
    gs = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gs).ellipse((x + w * .12, y + h - 28, x + w * .88, y + h + 22), fill=(0, 0, 20, 120))
    bg.alpha_composite(gs.filter(ImageFilter.GaussianBlur(12)))


def hero(bg, key, h, x, y):
    s = fit(SP[key], h=h)
    ground_shadow(bg, x, y, s.width, s.height)
    bg.alpha_composite(s, (int(x), int(y)))
    return s


# ---- simple drawn icons (no outlines on glow effects) ----
def icon(kind, size=230):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size // 2
    if kind == 'clock':
        d.ellipse((15, 15, size - 15, size - 15), fill=(255, 255, 255), outline=INK, width=9)
        for k in range(12):
            a = k * math.pi / 6
            d.ellipse((c + 82 * math.cos(a) - 6, c + 82 * math.sin(a) - 6, c + 82 * math.cos(a) + 6, c + 82 * math.sin(a) + 6), fill=INK)
        d.line((c, c, c, 45), fill=INK, width=12)
        d.line((c, c, c - 8, 62), fill=(230, 40, 60), width=8)
        d.ellipse((c - 12, c - 12, c + 12, c + 12), fill=INK)
    elif kind == 'moon':
        d.ellipse((30, 30, 200, 200), fill=(255, 225, 90), outline=INK, width=8)
        d.ellipse((80, 10, 240, 170), fill=TEAL)
        for sx, sy, r in [(185, 190, 22), (200, 70, 14)]:
            d.polygon(star_pts(sx, sy, r, r * .45), fill=(255, 255, 255), outline=INK)
    elif kind == 'popper':
        d.polygon([(40, 200), (95, 90), (150, 145)], fill=(255, 214, 0), outline=INK, width=8)
        d.line((60, 160, 110, 115), fill=(230, 40, 60), width=10)
        rnd = random.Random(4)
        for _ in range(16):
            x, y = rnd.randint(110, 215), rnd.randint(15, 120)
            col = rnd.choice([(255, 255, 255), (255, 214, 0), (130, 240, 200), (80, 160, 255)])
            d.rectangle((x - 7, y - 4, x + 7, y + 4), fill=col, outline=INK, width=2)
    elif kind == 'horn':
        d.polygon([(30, 150), (150, 110), (210, 60), (220, 200), (150, 150)], fill=(80, 160, 255), outline=INK, width=8)
        d.line((60, 140, 190, 95), fill=(255, 255, 255), width=8)
        d.rectangle((15, 135, 45, 165), fill=(255, 214, 0), outline=INK, width=6)
    elif kind == 'mug':
        d.rounded_rectangle((35, 70, 165, 205), 18, fill=(230, 40, 60), outline=INK, width=8)
        d.arc((140, 100, 210, 170), -90, 90, fill=INK, width=12)
        d.ellipse((45, 60, 155, 92), fill=(120, 70, 40), outline=INK, width=6)
        for x in (70, 100, 130):
            d.arc((x - 14, 10, x + 14, 60), 100, 260, fill=(255, 255, 255), width=6)
        d.ellipse((60, 52, 88, 74), fill=(255, 255, 255), outline=INK, width=3)
    elif kind == 'cookie':
        d.polygon(star_pts(c, c + 8, 100, 46), fill=(214, 150, 80), outline=INK)
        d.line(star_pts(c, c + 8, 100, 46) + [star_pts(c, c + 8, 100, 46)[0]], fill=INK, width=7, joint='curve')
        for x, y, col in [(c, c - 10, (230, 40, 60)), (c - 30, c + 30, (40, 170, 90)), (c + 30, c + 30, (255, 255, 255))]:
            d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=col, outline=INK, width=3)
    return im


def option_card(label, text, col, ic):
    card = rounded((440, 520), 40, col + (255,), outline=INK, ow=8)
    cd = ImageDraw.Draw(card)
    cd.ellipse((22, 22, 112, 112), fill=(255, 255, 255), outline=INK, width=6)
    cd.text((67, 70), label, font=font(F_LUCKY, 62), fill=INK, anchor='mm')
    card.alpha_composite(icon(ic), (105, 80))
    f = font(F_LUCKY, 52)
    text_outlined(cd, (220, 410), wrap(cd, text, f, 380), f, (255, 255, 255), outline=INK, ow=5, spacing=6)
    return card


def or_badge():
    b = Image.new('RGBA', (170, 170), (0, 0, 0, 0))
    bd = ImageDraw.Draw(b)
    bd.ellipse((6, 6, 164, 164), fill=GOLD, outline=INK, width=8)
    text_outlined(bd, (85, 90), 'OR', font(F_LUCKY, 72), (255, 255, 255), outline=INK, ow=6)
    return b


def cover():
    bg = sky(1); ornaments(bg)
    d = ImageDraw.Draw(bg)
    bg.alpha_composite(logo(280), (W // 2 - 140, 40))
    text_outlined(d, (W // 2, 330), 'THIS', font(F_LUCKY, 150), PINK, outline=INK, ow=9)
    text_outlined(d, (W // 2, 455), 'or', font(F_LUCKY, 90), GOLD, outline=INK, ow=7)
    text_outlined(d, (W // 2, 575), 'THAT?', font(F_LUCKY, 150), TEAL, outline=INK, ow=9)
    rib = rounded((760, 96), 48, (255, 255, 255, 255), outline=INK, ow=6)
    ImageDraw.Draw(rib).text((380, 50), "New Year's Eve edition", font=font(F_FRED7, 50), fill=INK, anchor='mm')
    paste_shadowed(bg, rib, (W // 2 - 380, 680))
    s = hero(bg, 'blastcaptain', 520, 70, H - 520 - 80)
    pan = rounded((470, 300), 40, (255, 255, 255, 255), outline=INK, ow=7)
    ImageDraw.Draw(pan).multiline_text((235, 150), 'Blast Captain here!\nPick one each slide,\nthen tell us below!',
                                       font=font(F_FRED7, 40), fill=INK, anchor='mm', align='center', spacing=8)
    paste_shadowed(bg, pan, (560, 860))
    text_outlined(d, (795, 1215), 'SWIPE  >', font(F_LUCKY, 64), (255, 255, 255), outline=INK, ow=6)
    dots(bg, 1)
    return bg


def question(n, key, name, a, ia, b, ib):
    bg = sky(n + 10); ornaments(bg)
    d = ImageDraw.Draw(bg)
    tag = rounded((620, 100), 50, (255, 255, 255, 255), outline=INK, ow=6)
    text_outlined(ImageDraw.Draw(tag), (310, 52), f"{name.upper()} ASKS...", font(F_LUCKY, 58), GOLD, outline=INK, ow=5)
    paste_shadowed(bg, tag, (W // 2 - 310, 60))
    ca, cb = option_card('A', a, PINK, ia), option_card('B', b, TEAL, ib)
    ca = ca.rotate(2, resample=Image.BICUBIC, expand=True)
    cb = cb.rotate(-2, resample=Image.BICUBIC, expand=True)
    paste_shadowed(bg, ca, (60, 200))
    paste_shadowed(bg, cb, (W - cb.width - 60, 200))
    ob = or_badge()
    paste_shadowed(bg, ob, (W // 2 - 85, 380), offset=(6, 8), blur=8)
    s = fit(SP[key], h=480)
    x = W // 2 - s.width // 2
    hero(bg, key, 480, x, H - 480 - 85)
    text_outlined(d, (215, 1000), 'A or B?', font(F_LUCKY, 76), (255, 255, 255), outline=INK, ow=6)
    text_outlined(d, (870, 1000), 'Comment!', font(F_LUCKY, 64), GOLD, outline=INK, ow=6)
    dots(bg, n + 1)
    return bg


def finale():
    bg = sky(9); ornaments(bg)
    d = ImageDraw.Draw(bg)
    text_outlined(d, (W // 2, 150), 'YOUR TURN!', font(F_LUCKY, 130), GOLD, outline=INK, ow=9)
    pan = rounded((860, 330), 46, (255, 255, 255, 255), outline=INK, ow=7)
    pd = ImageDraw.Draw(pan)
    pd.multiline_text((430, 120), 'Comment your 3 picks,\nlike "A, B, A"!', font=font(F_FRED7, 54), fill=INK,
                      anchor='mm', align='center', spacing=10)
    pd.text((430, 265), 'Grown-ups, help your hero type it in.', font=font(F_FRED4, 36), fill=(90, 90, 120), anchor='mm')
    paste_shadowed(bg, pan, (W // 2 - 430, 260))
    # the whole crew, nose-height order kept (Blast Captain tallest, kids level), no faces covered
    xs = [(60, 'baboom', 400), (300, 'blastcaptain', 520), (590, 'buster', 400), (820, 'bebot', 380)]
    for x, k, h in xs:
        hero(bg, k, h, x, H - h - 130)
    rib = rounded((900, 110), 55, PINK + (255,), outline=INK, ow=7)
    text_outlined(ImageDraw.Draw(rib), (450, 58), 'Happy New Year, Squad!', font(F_LUCKY, 64), (255, 255, 255), outline=INK, ow=6)
    paste_shadowed(bg, rib, (W // 2 - 450, 630))
    dots(bg, 5)
    return bg


slides = [cover(),
          question(1, 'baboom', 'Baboom', 'Stay up for the countdown', 'clock', 'Cozy in bed early', 'moon'),
          question(2, 'buster', 'Buster', 'Confetti popper', 'popper', 'Party horn', 'horn'),
          question(3, 'bebot', 'BeBot', 'Hot cocoa', 'mug', 'Christmas cookies', 'cookie'),
          finale()]
for i, s in enumerate(slides, 1):
    s.convert('RGB').save(f'{OUT}/2026-12-31-this-or-that-{i}.jpg', quality=93)
print('ok')
