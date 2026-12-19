# Thu Dec 24 2026: Christmas Story quiz carousel (5 slides), Gavel host, gold + tartan game-show theme
from lib import *
import os

W, H = 1080, 1350
OUT = 'out/2026-12-24'
os.makedirs(OUT, exist_ok=True)
INK = (25, 20, 40)
GOLD = (255, 205, 30)
RED = (200, 30, 45)
GREEN = (20, 120, 70)

gav = clean_sprite('sp/gavel.png', strip_border=True)


def tartan():
    im = Image.new('RGBA', (W, H), (190, 28, 42, 255))
    d = ImageDraw.Draw(im, 'RGBA')
    for x in range(0, W, 180):
        d.rectangle((x, 0, x + 70, H), fill=(16, 100, 60, 150))
        d.rectangle((x + 100, 0, x + 112, H), fill=(255, 210, 40, 170))
    for y in range(0, H, 180):
        d.rectangle((0, y, W, y + 70), fill=(16, 100, 60, 150))
        d.rectangle((0, y + 100, W, y + 112), fill=(255, 210, 40, 170))
    return im


def frame(bg):
    """gold marquee border with bulbs"""
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((26, 26, W - 27, H - 27), 50, outline=GOLD, width=22)
    d.rounded_rectangle((26, 26, W - 27, H - 27), 50, outline=INK, width=5)
    pts = []
    for x in range(90, W - 60, 75):
        pts += [(x, 37), (x, H - 38)]
    for y in range(110, H - 80, 75):
        pts += [(37, y), (W - 38, y)]
    for i, (x, y) in enumerate(pts):
        c = (255, 255, 230) if i % 2 else (255, 240, 120)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=c, outline=INK, width=2)


def counter(bg, n, tot=5):
    d = ImageDraw.Draw(bg)
    for i in range(tot):
        x = W // 2 + (i - (tot - 1) / 2) * 34
        r = 10 if i + 1 == n else 7
        d.ellipse((x - r, H - 92 - r, x + r, H - 92 + r), fill=(255, 255, 255) if i + 1 == n else (255, 255, 255, 120), outline=INK, width=2)


def cover():
    bg = tartan(); frame(bg)
    d = ImageDraw.Draw(bg)
    bg.alpha_composite(logo(300), (W // 2 - 150, 70))
    panel = rounded((880, 330), 46, (255, 248, 225, 255), outline=INK, ow=7)
    pd = ImageDraw.Draw(panel)
    text_outlined(pd, (440, 105), 'CHRISTMAS STORY', font(F_LUCKY, 92), RED, outline=INK, ow=5)
    text_outlined(pd, (440, 215), 'QUIZ!', font(F_LUCKY, 130), GOLD, outline=INK, ow=7)
    panel = panel.rotate(2, resample=Image.BICUBIC, expand=True)
    paste_shadowed(bg, panel, ((W - panel.width) // 2, 300))
    g = fit(gav, h=640)
    paste_shadowed(bg, g, (W // 2 - g.width // 2 - 170, H - g.height - 90))
    # speech bubble (round, tail pointing to Gavel)
    bub = Image.new('RGBA', (470, 330), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bub)
    bd.polygon([(70, 250), (20, 325), (150, 260)], fill=(255, 255, 255), outline=INK)
    bd.ellipse((30, 10, 460, 280), fill=(255, 255, 255), outline=INK, width=7)
    bd.polygon([(78, 236), (34, 312), (140, 250)], fill=(255, 255, 255))
    bd.line((70, 245, 22, 322), fill=INK, width=7); bd.line((22, 322, 150, 262), fill=INK, width=7)
    bd.multiline_text((245, 145), 'Gavel here!\n3 questions.\nCan you get\nthem all?', font=font(F_FRED7, 42),
                      fill=INK, anchor='mm', align='center', spacing=4)
    bg.alpha_composite(bub, (560, 720))
    text_outlined(d, (800, 1135), 'SWIPE TO PLAY  >', font(F_LUCKY, 58), (255, 255, 255), outline=INK, ow=6)
    counter(bg, 1)
    return bg


def question(n, q, a, b):
    bg = tartan(); frame(bg)
    d = ImageDraw.Draw(bg)
    tag = rounded((360, 96), 48, GOLD + (255,), outline=INK, ow=6)
    text_outlined(ImageDraw.Draw(tag), (180, 50), f'QUESTION {n}', font(F_LUCKY, 54), (255, 255, 255), outline=INK, ow=5)
    paste_shadowed(bg, tag, (W // 2 - 180, 90))
    card = rounded((900, 340), 44, (255, 248, 225, 255), outline=INK, ow=7)
    cd = ImageDraw.Draw(card)
    f = font(F_LUCKY, 76)
    cd.multiline_text((450, 170), wrap(cd, q, f, 800), font=f, fill=INK, anchor='mm', align='center', spacing=12)
    paste_shadowed(bg, card, (90, 230))
    for i, (lab, txt, col) in enumerate([('A', a, (30, 140, 230)), ('B', b, GREEN)]):
        y = 640 + i * 190
        btn = rounded((640, 150), 75, col + (255,), outline=INK, ow=7)
        bd = ImageDraw.Draw(btn)
        bd.ellipse((18, 18, 132, 132), fill=(255, 255, 255), outline=INK, width=6)
        bd.text((75, 78), lab, font=font(F_LUCKY, 76), fill=INK, anchor='mm')
        text_outlined(bd, (390, 78), txt, font(F_LUCKY, 62), (255, 255, 255), outline=INK, ow=5)
        paste_shadowed(bg, btn, (70, y))
    g = fit(gav, h=520)
    paste_shadowed(bg, g, (W - g.width - 60, H - g.height - 120))
    text_outlined(d, (360, 1080), 'Pick A or B!', font(F_FRED7, 52), (255, 255, 255), outline=INK, ow=5)
    text_outlined(d, (360, 1150), 'Answers on the last slide', font(F_FRED7, 38), GOLD, outline=INK, ow=4)
    counter(bg, n + 1)
    return bg


def answers():
    bg = tartan(); frame(bg)
    d = ImageDraw.Draw(bg)
    text_outlined(d, (W // 2, 140), 'ANSWERS!', font(F_LUCKY, 120), GOLD, outline=INK, ow=8)
    rows = [('1', 'A: Bethlehem', 'Luke 2:4-7'), ('2', 'A: In a manger', 'Luke 2:7'), ('3', 'B: An angel', 'Luke 2:9-11')]
    for i, (n, ans, ref) in enumerate(rows):
        y = 250 + i * 195
        row = rounded((900, 165), 40, (255, 248, 225, 255), outline=INK, ow=6)
        rd = ImageDraw.Draw(row)
        rd.ellipse((20, 22, 140, 142), fill=RED, outline=INK, width=6)
        text_outlined(rd, (80, 86), n, font(F_LUCKY, 72), (255, 255, 255), outline=INK, ow=4)
        rd.text((175, 62), ans, font=font(F_LUCKY, 64), fill=INK, anchor='lm')
        rd.text((178, 125), ref, font=font(F_FRED7, 38), fill=GREEN, anchor='lm')
        # check mark
        rd.line((790, 85, 825, 120), fill=GREEN, width=16); rd.line((825, 120, 875, 50), fill=GREEN, width=16)
        paste_shadowed(bg, row, (90, y))
    panel = rounded((560, 300), 40, (255, 255, 255, 255), outline=INK, ow=6)
    pd = ImageDraw.Draw(panel)
    pd.multiline_text((280, 150), 'How many did\nyou get right?\nTell us below!', font=font(F_FRED7, 50), fill=INK,
                      anchor='mm', align='center', spacing=8)
    paste_shadowed(bg, panel, (80, 880))
    g = fit(gav, h=470)
    paste_shadowed(bg, g, (W - g.width - 80, H - g.height - 110))
    bg.alpha_composite(logo(230), (110, H - 200))
    counter(bg, 5)
    return bg


slides = [cover(),
          question(1, 'Where was baby Jesus born?', 'Bethlehem', 'Nazareth'),
          question(2, 'Where did Mary lay baby Jesus?', 'In a manger', 'In a castle'),
          question(3, 'Who told the shepherds the good news?', 'A king', 'An angel'),
          answers()]
for i, s in enumerate(slides, 1):
    s.convert('RGB').save(f'{OUT}/2026-12-24-quiz-gavel-{i}.jpg', quality=93)
print('ok')
