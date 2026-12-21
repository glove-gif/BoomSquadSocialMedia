import sys
import prender as P
import render as R
from PIL import Image, ImageDraw
TW, TH = 1280, 720
def make(out, lines, char, scene="rays"):
    R.W, R.H = TW, TH
    bg = P.scene_frame(scene, 3.0)
    R.paste_c(bg, P.logo(300), 200, 95)
    n = len(lines); size = 150
    top = 300
    for i, ln in enumerate(lines):
        img = R.text_img(ln, size, R.GOLD if i == 0 else R.WHITE, stroke=size // 9)
        if img.width > 760: img = R.scaled(img, 760 / img.width)
        R.paste_c(bg, img, 70 + img.width / 2, top + i * size * 1.02)
    tag = R.text_img("LYRIC VIDEO", 56, R.WHITE, stroke=6)
    pill = Image.new("RGBA", (tag.width + 30, tag.height + 4), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle((4, 12, pill.width - 4, pill.height - 12), radius=30, fill=(40, 30, 120, 255), outline=(255, 255, 255, 255), width=4)
    pill.alpha_composite(tag, (15, 2))
    R.paste_c(bg, pill, 70 + pill.width / 2, top + n * size * 1.02 + 10)
    sp = R.sprite(char, int(600 / R.HSCALE[char]))
    R.paste_c(bg, sp, 990, TH - 30 - sp.height / 2 + 24)
    bg.convert("RGB").save(out, quality=92)
if __name__ == "__main__":
    make(sys.argv[1], ["HERO", "BOUNCE!"], "buster")
