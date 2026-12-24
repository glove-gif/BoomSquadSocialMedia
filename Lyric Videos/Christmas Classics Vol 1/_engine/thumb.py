import sys, json
from PIL import Image, ImageDraw
import render as R

TW, TH = 1280, 720
CH = {"01": "blastcaptain", "02": "gavel", "03": "ratchet", "04": "scout", "05": "buster", "06": "ratchet", "07": "buster", "08": "scout"}
BG = {"01": "lights", "02": "tree", "03": "tree", "04": "star", "05": "lights", "06": "star", "07": "lights", "08": "star"}
LINES = {"01": ["JOY TO", "THE WORLD"], "02": ["GO TELL IT", "ON THE", "MOUNTAIN"], "03": ["DECK", "THE HALLS"],
         "04": ["HARK! THE", "HERALD", "ANGELS SING"], "05": ["JINGLE", "BELLS"], "06": ["ANGELS WE", "HAVE HEARD", "ON HIGH"],
         "07": ["O COME,", "ALL YE", "FAITHFUL"], "08": ["SILENT", "NIGHT"]}

def make(key, out):
    bg = R.scene_frame(BG[key], 3.0).resize((1344, 756), R.Image.LANCZOS).crop((32, 0, 32 + TW, TH))
    # darken left side a touch for contrast
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for x in range(0, 820, 4): d.rectangle((x, 0, x + 4, TH), fill=(0, 0, 20, int(110 * (1 - x / 820))))
    bg.alpha_composite(ov)
    lines = LINES[key]
    n = len(lines); size = 150 if n == 2 else 118
    top = 360 - (n - 1) * size * 0.55 - 20
    for i, ln in enumerate(lines):
        col = R.GOLD if i == n - 1 else R.WHITE
        img = R.text_img(ln, size, col, stroke=size // 9)
        if img.width > 800: img = R.scaled(img, 800 / img.width)
        R.paste_c(bg, img, 70 + img.width / 2, top + i * size * 1.08)
    tag = R.text_img("LYRIC VIDEO", 56, R.WHITE, stroke=6)
    pill = Image.new("RGBA", (tag.width + 30, tag.height + 4), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle((4, 12, pill.width - 4, pill.height - 12), radius=30, fill=(200, 20, 40, 255), outline=(255, 255, 255, 255), width=4)
    pill.alpha_composite(tag, (15, 2))
    R.paste_c(bg, pill, 70 + pill.width / 2, top + n * size * 1.08 + 20)
    sp = R.sprite(CH[key], int(590 / R.HSCALE[CH[key]]))  # one character, big
    R.paste_c(bg, sp, 960, TH - 40 - sp.height / 2 + 24)
    cv = R.cover(120, radius=14, border=4)
    R.paste_c(bg, cv, TW - 95, 95)
    bg.convert("RGB").save(out, quality=92)

if __name__ == "__main__":
    for k in sys.argv[2:]:
        make(k, f"{sys.argv[1]}/{k}.jpg")
