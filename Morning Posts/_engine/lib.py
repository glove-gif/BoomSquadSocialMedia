import math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

F_LUCKY = '/tmp/fnt/lucky.ttf'
F_FRED7 = '/tmp/fnt/fredoka700.ttf'
F_FRED4 = '/tmp/fnt/fredoka400.ttf'
LOGO = '/home/claude/boomsquadsocialmedia/bsb-comic-assets/BSB00-v2/bsbv1-logo-tbs-only.png'


import os as _os, sys as _sys
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'bsb-sprite-refs', 'tools'))
from clean_sprite import clean as _bsb_clean  # noqa: E402  (Dec 20 2026 outline fix)


def font(path, size):
    return ImageFont.truetype(path, size)


def clean_sprite(path, min_area=400, strip_border=False):
    """Load sprite, drop tiny detached alpha specks (stray dots), crop to content.
    strip_border: remove the white sticker border (and white gap fills) by flood-filling
    near-white pixels connected to the outside; interior whites enclosed by the black outline stay."""
    im = Image.open(path).convert('RGBA')
    a = np.array(im)
    if strip_border:
        rgb = a[..., :3].astype(int)
        passable = ((a[..., 3] < 40) | (rgb.min(axis=2) > 200)).astype(np.uint8)
        pad = np.pad(passable, 1, constant_values=1)
        n, lab = cv2.connectedComponents(pad, connectivity=4)
        outside = (lab == lab[0, 0])[1:-1, 1:-1]
        # soften: also clear light antialias fringe touching the cleared area
        a[..., 3] = np.where(outside, 0, a[..., 3])
        fr = cv2.dilate(outside.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (rgb.min(axis=2) > 150)
        a[..., 3] = np.where(fr, 0, a[..., 3])
    al = (a[..., 3] > 20).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(al, 8)
    keep = np.zeros_like(al)
    for i in range(1, n):
        if st[i, 4] >= min_area:
            keep[lab == i] = 1
    a[..., 3] = a[..., 3] * keep
    im = Image.fromarray(a)
    # Dec 20 2026 (Aaron: Scout's outline "sketchy and messy"): every sprite
    # gets ONE smooth, solid black outline from the shared cleaner; effects
    # inside the sprite (shields, glows, bursts) get no outline. Never add a
    # stroke, glow or dilate pass on top of this in a post script.
    im, _ = _bsb_clean(im)
    return im.crop(im.getbbox())


def fit(im, h=None, w=None):
    """Premultiplied-alpha resize (no dark fringe). Sprites are never blown up more than 10%."""
    if h:
        size = (int(im.width * h / im.height), h)
    else:
        size = (w, int(im.height * w / im.width))
    if im.mode == 'RGBA':
        if size[1] > im.height * 1.10:
            raise ValueError(f'sprite upscaled {size[1] / im.height:.2f}x: use the hi-res original from Drive BSB Sprites')
        return im.convert('RGBa').resize(size, Image.LANCZOS).convert('RGBA')
    return im.resize(size, Image.LANCZOS)


def logo(width):
    return fit(Image.open(LOGO).convert('RGBA'), w=width)


def text_outlined(draw, xy, txt, f, fill, outline=(20, 20, 40), ow=6, anchor='mm', spacing=8, align='center'):
    draw.multiline_text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=ow,
                        stroke_fill=outline, spacing=spacing, align=align)


def wrap(draw, txt, f, maxw):
    words, lines, cur = txt.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return '\n'.join(lines)


def shadow(im, offset=(10, 14), blur=14, alpha=110):
    a = im.split()[3].point(lambda v: v * alpha // 255)
    sh = Image.new('RGBA', (im.width + 80, im.height + 80), (0, 0, 0, 0))
    blk = Image.new('RGBA', im.size, (0, 0, 0, 255))
    blk.putalpha(a)
    sh.paste(blk, (40 + offset[0], 40 + offset[1]), blk)
    return sh.filter(ImageFilter.GaussianBlur(blur))


def paste_shadowed(bg, im, xy, **kw):
    sh = shadow(im, **kw)
    bg.alpha_composite(sh, (xy[0] - 40, xy[1] - 40))
    bg.alpha_composite(im, xy)


def rounded(size, r, fill, outline=None, ow=0):
    im = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=fill, outline=outline, width=ow)
    return im


def snow(bg, n=60, seed=1, color=(255, 255, 255), alpha=(90, 200), rmin=3, rmax=9):
    rnd = random.Random(seed)
    d = ImageDraw.Draw(bg)
    for _ in range(n):
        x, y = rnd.randint(0, bg.width), rnd.randint(0, bg.height)
        r = rnd.randint(rmin, rmax)
        d.ellipse((x - r, y - r, x + r, y + r), fill=color + (rnd.randint(*alpha),))


def star_pts(cx, cy, r1, r2, n=5, rot=-90):
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.radians(rot + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts
