# Wed Dec 23 2026: Bible verse graphic, Blast Captain, Isaiah 9:6 ESV; red gift-wrap + gold ribbon, gift-tag verse panel
from lib import *

W, H = 1080, 1350
bg = Image.new('RGBA', (W, H), (196, 28, 48, 255))
d = ImageDraw.Draw(bg)
# gift-wrap polka dots
for yy in range(0, H + 80, 80):
    for xx in range(0 if (yy // 80) % 2 == 0 else 40, W + 80, 80):
        d.ellipse((xx - 9, yy - 9, xx + 9, yy + 9), fill=(170, 18, 38, 255))
# gold ribbon (vertical band) and bow at the top-right
d.rectangle((800, 0, 880, H), fill=(240, 186, 40, 255))
d.line((812, 0, 812, H), fill=(255, 226, 120, 255), width=6)
d.line((868, 0, 868, H), fill=(200, 140, 20, 255), width=6)
bow = Image.new('RGBA', (360, 240), (0, 0, 0, 0))
bd = ImageDraw.Draw(bow)
bd.ellipse((10, 40, 190, 170), fill=(240, 186, 40, 255), outline=(150, 100, 10, 255), width=8)
bd.ellipse((170, 40, 350, 170), fill=(240, 186, 40, 255), outline=(150, 100, 10, 255), width=8)
bd.ellipse((60, 75, 160, 135), fill=(200, 140, 20, 255))
bd.ellipse((200, 75, 300, 135), fill=(200, 140, 20, 255))
bd.ellipse((140, 60, 220, 150), fill=(255, 205, 60, 255), outline=(150, 100, 10, 255), width=8)
bg.alpha_composite(bow, (660, 10))

# logo + header
bg.alpha_composite(logo(230), (36, 28))
text_outlined(d, (360, 205), 'WEDNESDAY WORD', font(F_LUCKY, 70), (255, 230, 110), outline=(90, 0, 15), ow=7)

glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse((560, 620, 1100, 1350), fill=(255, 220, 120, 110))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
# gift-tag verse panel
tag = Image.new('RGBA', (700, 720), (0, 0, 0, 0))
td = ImageDraw.Draw(tag)
poly = [(90, 0), (700, 0), (700, 720), (90, 720), (0, 640), (0, 80)]
td.polygon(poly, fill=(255, 250, 238, 255))
td.line(poly + [poly[0]], fill=(150, 100, 10, 255), width=8, joint='curve')
td.ellipse((26, 340, 66, 380), fill=(196, 28, 48, 255), outline=(150, 100, 10, 255), width=5)
verse = ('"For to us a child is born, to us a son is given; and the government shall be upon his shoulder, '
         'and his name shall be called Wonderful Counselor, Mighty God, Everlasting Father, Prince of Peace."')
f = font(F_FRED7, 44)
td.multiline_text((395, 320), wrap(td, verse, f, 540), font=f, fill=(60, 14, 24), anchor='mm', align='center', spacing=12)
td.text((395, 665), 'Isaiah 9:6 (ESV)', font=font(F_FRED7, 36), fill=(196, 28, 48), anchor='mm')
paste_shadowed(bg, tag, (40, 270), offset=(10, 14), blur=14, alpha=120)

# Blast Captain bottom-right over the ribbon
bc = fit(clean_sprite('sp/blastcaptain.png', strip_border=True), h=740)
paste_shadowed(bg, bc, (W - bc.width - 6, H - bc.height - 10), offset=(10, 12), blur=12, alpha=110)

# takeaway bubble (no tail)
tk = rounded((620, 250), 36, (255, 214, 0, 255), outline=(60, 14, 24, 255), ow=7)
kd = ImageDraw.Draw(tk)
kd.text((310, 52), "BLAST CAPTAIN SAYS:", font=font(F_LUCKY, 40), fill=(196, 28, 48), anchor='mm')
fk = font(F_FRED7, 40)
kd.multiline_text((310, 155), wrap(kd, 'The Mighty God came as a baby to rescue us!', fk, 560),
                  font=fk, fill=(40, 10, 20), anchor='mm', align='center', spacing=8)
paste_shadowed(bg, tk, (40, 1040), offset=(8, 10), blur=10, alpha=110)
bg.convert('RGB').save('out/2026-12-23-verse-blastcaptain.jpg', quality=93)
print('ok')
