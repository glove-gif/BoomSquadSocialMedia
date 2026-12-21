import sys
import prender as P
import render as R
from PIL import Image, ImageDraw
R.W, R.H = 1000, 1500
def make(out, title_lines, chorus, char, scene="rays"):
    im = P.scene_frame(scene, 2.2) if scene != "camp" else P.scene_base("camp", R.W, R.H).copy()
    R.paste_c(im, P.logo(330), 500, 110)
    y = 300
    for i, ln in enumerate(title_lines):
        img = R.text_img(ln, 140, R.WHITE if i == 0 else R.GOLD, stroke=15)
        if img.width > 900: img = R.scaled(img, 900 / img.width)
        R.paste_c(im, img, 500, y); y += 145
    tg = R.text_img("THE BOOM SQUAD  |  KIDS SING-ALONG", 42, R.WHITE, stroke=5)
    R.paste_c(im, tg, 500, y - 10); y += 60
    card = Image.new("RGBA", (880, 220), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle((0, 0, 879, 219), radius=36, fill=(255, 255, 255, 240), outline=(250, 200, 40, 255), width=8)
    R.paste_c(im, card, 500, y + 120)
    for i, ln in enumerate(chorus):
        t = R.text_img(ln, 60, (40, 30, 120, 255), stroke=0, shadow=False)
        if t.width > 820: t = R.scaled(t, 820 / t.width)
        R.paste_c(im, t, 500, y + 78 + i * 82)
    sp = R.sprite(char, 640)
    R.paste_c(im, sp, 300, 1500 - 50 - sp.height / 2 + 24)
    cv = P.cover(300, radius=20, border=6)
    R.paste_c(im, cv, 745, 1135)
    btn = R.text_img("STREAM NOW", 52, R.WHITE, stroke=7)
    pill = Image.new("RGBA", (btn.width + 60, btn.height + 10), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle((4, 14, pill.width - 4, pill.height - 14), radius=40, fill=(20, 140, 60, 255), outline=(255, 255, 255, 255), width=5)
    pill.alpha_composite(btn, (30, 5))
    R.paste_c(im, pill, 745, 1375)
    im.convert("RGB").save(out, quality=92)
if __name__ == "__main__":
    make(sys.argv[1], ["HERO", "BOUNCE"], ["\"GOD MADE YOU A HERO,", "BE WHO YOU'RE MADE TO BE!\""], "gavel")
