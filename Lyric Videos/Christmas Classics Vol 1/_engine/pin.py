import sys, random
import render as R
from PIL import Image, ImageDraw
R.W, R.H = 1000, 1500
_r = random.Random(7)
R.SNOW = [(_r.random() * 1000, _r.random() * 1500, _r.uniform(2, 6.5), _r.uniform(30, 90), _r.random() * 6.28) for _ in range(150)]
R.scene_base.cache_clear(); R.wire_layer.cache_clear()
def make(out, title_lines, chorus, char):
    im = R.scene_frame("lights", 2.2)
    y = 230
    for i, ln in enumerate(title_lines):
        img = R.text_img(ln, 128, R.WHITE if i == 0 else R.GOLD, stroke=14)
        if img.width > 900: img = R.scaled(img, 900 / img.width)
        R.paste_c(im, img, 500, y); y += 135
    tg = R.text_img("THE BOOM SQUAD  |  CHRISTMAS SING-ALONG", 40, R.WHITE, stroke=5)
    R.paste_c(im, tg, 500, y + 5); y += 70
    # chorus line in a card
    card = Image.new("RGBA", (880, 220), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle((0, 0, 879, 219), radius=36, fill=(255, 255, 255, 235), outline=(250, 200, 40, 255), width=8)
    R.paste_c(im, card, 500, y + 130)
    for i, ln in enumerate(chorus):
        t = R.text_img(ln, 64, (200, 20, 40, 255), stroke=0, shadow=False)
        if t.width > 820: t = R.scaled(t, 820 / t.width)
        R.paste_c(im, t, 500, y + 85 + i * 82)
    sp = R.sprite(char, int(560 / R.HSCALE[char]))
    R.paste_c(im, sp, 330, 1500 - 60 - sp.height / 2 + 24)
    cv = R.cover(300, radius=20, border=6)
    R.paste_c(im, cv, 745, 1125)
    btn = R.text_img("STREAM NOW", 52, R.WHITE, stroke=7)
    pill = Image.new("RGBA", (btn.width + 60, btn.height + 10), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle((4, 14, pill.width - 4, pill.height - 14), radius=40, fill=(20, 140, 60, 255), outline=(255, 255, 255, 255), width=5)
    pill.alpha_composite(btn, (30, 5))
    R.paste_c(im, pill, 745, 1365)
    im.convert("RGB").save(out, quality=92)
if __name__ == "__main__":
    make(sys.argv[1], ["JOY TO", "THE WORLD"], ["\"JOY TO THE WORLD! JOY!", "JESUS IS HERE!\""], "blastcaptain")
