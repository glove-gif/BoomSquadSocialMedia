#!/usr/bin/env python3
"""Boom Squad lyric video engine (PIL + ffmpeg). Song-agnostic core; per-song plan in a JSON/py config."""
import json, math, os, sys, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = "/home/claude/boomsquadsocialmedia"
SPR = REPO + "/bsb-sprite-refs/clean/"
FONTS = "/tmp/claude-0/fonts/"
LOGO = REPO + "/bsb-comic-assets/BSB00-v2/bsbv1-logo-tbs-only.png"
FPS = 30
INK = (26, 20, 70, 255)
YEL = (255, 214, 31, 255)
WHITE = (255, 255, 255, 255)

# relative heights: Blast Captain tallest, Ratchet shortest
HSCALE = dict(blastcaptain=1.0, buster=0.88, baboom=0.88, gavel=0.87, scout=0.86, bebot=0.80, ratchet=0.76, vylex=0.98, nobots=0.82)

def ease_back(x):
    x = min(max(x, 0.0), 1.0); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

@functools.lru_cache(None)
def font(name, size):
    return ImageFont.truetype(FONTS + name, size)

@functools.lru_cache(None)
def sprite(fn, h):
    im = Image.open(SPR + fn).convert("RGBA")
    im = im.crop(im.getbbox())
    w = int(im.width * h / im.height)
    # premultiplied resize: no dark fringe on the outline (Dec 20 2026 outline fix)
    return im.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")

@functools.lru_cache(None)
def logo(w):
    im = Image.open(LOGO).convert("RGBA")
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)

@functools.lru_cache(None)
def text_img(txt, size, fill, stroke=None, fname="LuckiestGuy.ttf", shadow=True):
    f = font(fname, size)
    sw = stroke if stroke is not None else max(4, size // 11)
    bb = f.getbbox(txt, stroke_width=sw)
    pad = sw + 14
    W = bb[2] - bb[0] + pad * 2 + 10; H = bb[3] - bb[1] + pad * 2 + 10
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ox, oy = pad - bb[0], pad - bb[1]
    if shadow:
        d.text((ox + size // 18, oy + size // 14), txt, font=f, fill=(10, 8, 40, 150), stroke_width=sw, stroke_fill=(10, 8, 40, 150))
    d.text((ox, oy), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=INK)
    return im

def lerp(a, b, t): return a + (b - a) * t

def mix(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

class Canvas:
    def __init__(self, W, H):
        self.W, self.H = W, H
        R = int(math.hypot(W, H)) + 40
        self.R = R
        yy, xx = np.mgrid[0:R, 0:R]
        ang = np.arctan2(yy - R / 2, xx - R / 2)
        self.raymask = ((np.sin(ang * 12) > 0).astype(np.uint8) * 255)
        yy, xx = np.mgrid[0:H, 0:W]
        self.radial = np.clip(1 - np.hypot((xx - W / 2) / W, (yy - H * 0.45) / H) * 1.25, 0, 1)[..., None]
        # halftone dot tile
        T = 64
        tile = Image.new("L", (T, T), 0); dd = ImageDraw.Draw(tile)
        dd.ellipse((T / 2 - 9, T / 2 - 9, T / 2 + 9, T / 2 + 9), fill=255); dd.ellipse((-9, -9, 9, 9), fill=255)
        dd.ellipse((T - 9, -9, T + 9, 9), fill=255); dd.ellipse((-9, T - 9, 9, T + 9), fill=255); dd.ellipse((T - 9, T - 9, T + 9, T + 9), fill=255)
        big = Image.new("L", (W + T * 2, H + T * 2))
        for x in range(0, W + T * 2, T):
            for y in range(0, H + T * 2, T):
                big.paste(tile, (x, y))
        self.dots = big
        self.cache = {}

    def background(self, pal, t, style, pulse):
        """pal = (c_center, c_edge, c_ray). style 'rays' or 'dots'."""
        key = (pal, style)
        if key not in self.cache:
            c0 = np.array(pal[0], float); c1 = np.array(pal[1], float)
            base = (c1 + (c0 - c1) * self.radial).astype(np.uint8)
            self.cache[key] = Image.fromarray(base, "RGB")
        img = self.cache[key].copy()
        W, H = self.W, self.H
        if style == "rays":
            rot = (t * 9) % 30
            rk = ("ray", int(rot * 4))
            if rk not in self.cache:
                m = Image.fromarray(self.raymask).rotate(rot, resample=Image.BILINEAR)
                l = (m.width - W) // 2; tp = (m.height - H) // 2
                self.cache[rk] = m.crop((l, tp + int(H * -0.05), l + W, tp + H + int(H * -0.05)))
            m = self.cache[rk].point(lambda v: v * 0.30)
            img.paste(Image.new("RGB", (W, H), pal[2]), (0, 0), m)
        else:
            off = int(t * 22) % 64
            m = self.dots.crop((off, off, off + W, off + H)).point(lambda v: v * 0.16)
            img.paste(Image.new("RGB", (W, H), pal[2]), (0, 0), m)
        if pulse > 0.01:
            img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.10 * pulse)
        return img.convert("RGBA")

def paste_c(dst, im, cx, cy, alpha=1.0):
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    dst.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def paste_bottom(dst, im, cx, by, alpha=1.0):
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    x, y = int(cx - im.width / 2), int(by - im.height)
    dst.alpha_composite(im, (x, y)) if x >= 0 and y >= 0 and x + im.width <= dst.width and y + im.height <= dst.height else _safe(dst, im, x, y)

def _safe(dst, im, x, y):
    tmp = Image.new("RGBA", dst.size, (0, 0, 0, 0)); tmp.paste(im, (x, y), im); dst.alpha_composite(tmp)

def wrap_words(words, size, maxw, fname="LuckiestGuy.ttf"):
    f = font(fname, size); space = f.getlength(" ")
    lens = [f.getlength(w) for w in words]
    tot = sum(lens) + space * (len(words) - 1)
    if tot <= maxw: return [list(range(len(words)))]
    best = None
    for k in range(1, len(words)):
        a = sum(lens[:k]) + space * (k - 1); b = sum(lens[k:]) + space * (len(words) - k - 1)
        if a <= maxw and b <= maxw:
            m = max(a, b)
            if best is None or m < best[0]: best = (m, k)
    if best: return [list(range(best[1])), list(range(best[1], len(words)))]
    lines = [[]]; cur = 0
    for i, w in enumerate(words):
        wl = f.getlength(w)
        if lines[-1] and cur + space + wl > maxw:
            lines.append([]); cur = 0
        cur += (space if lines[-1] else 0) + wl
        lines[-1].append(i)
    return lines

class LyricRenderer:
    def __init__(self, lines, size, maxw, cy, next_gap, next_scale=0.58, upper=True):
        self.lines = lines; self.size = size; self.maxw = maxw; self.cy = cy
        self.next_gap = next_gap; self.next_scale = next_scale; self.upper = upper
        # display window for each line
        for i, l in enumerate(lines):
            nxt = lines[i + 1]['start'] if i + 1 < len(lines) else 1e9
            l['show_from'] = l['start'] - 0.32
            l['show_to'] = min(l['end'] + 0.9, nxt - 0.12)
            l['_toks'] = [w['w'] for w in l['words']]
            l['_disp'] = self._display_tokens(l)

    def _display_tokens(self, l):
        # attach punctuation from line text to tokens in order
        import re
        parts = re.findall(r"[A-Za-z][A-Za-z'\-]*[^\sA-Za-z]*", l['text'])
        if len(parts) != len(l['words']):
            parts = [w['w'] for w in l['words']]
        return [p.upper() if self.upper else p for p in parts]

    def fit_size(self, l, base):
        s = base
        while True:
            rows = wrap_words(l['_disp'], s, self.maxw)
            if len(rows) <= 2 or s < 50: return s, rows
            s -= 6

    def draw(self, frame, t, beat_pulse):
        cur = None; nxt = None
        for i, l in enumerate(self.lines):
            if l['show_from'] <= t < l['show_to']:
                cur = l; nxt = self.lines[i + 1] if i + 1 < len(self.lines) else None
                break
        if cur is None:
            # preview of the upcoming line shortly before it starts
            return
        size, rows = self.fit_size(cur, self.size)
        f = font("LuckiestGuy.ttf", size); space = f.getlength(" ") + size * 0.08
        lh = size * 1.12
        top = self.cy - lh * (len(rows) - 1) / 2
        appear = t - cur['show_from']
        fade_out = min(1.0, max(0.0, (cur['show_to'] - t) / 0.18))
        for ri, row in enumerate(rows):
            widths = [f.getlength(cur['_disp'][k]) for k in row]
            total = sum(widths) + space * (len(row) - 1)
            x = self.frame_w / 2 - total / 2
            for j, k in enumerate(row):
                w = cur['words'][k]
                st, en = w['start'], w['end']
                sung = t >= st - 0.04
                active = st - 0.04 <= t < max(en, st + 0.18)
                col = YEL if sung else WHITE
                img = text_img(cur['_disp'][k], size, col)
                pop = ease_back((appear - k * 0.035) / 0.26)
                sc = max(0.01, pop)
                dy = 0
                if active:
                    ph = min(1.0, (t - st + 0.04) / 0.22)
                    sc *= 1.0 + 0.16 * math.sin(math.pi * min(ph, 1))
                    dy = -size * 0.14 * math.sin(math.pi * min(ph, 1))
                cx = x + widths[j] / 2 + 5
                if sc != 1.0:
                    img = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.BILINEAR)
                paste_c(frame, img, cx, top + ri * lh + dy, alpha=fade_out * min(1, max(0, pop * 1.4)))
                x += widths[j] + space
        # next line preview
        if nxt is not None and nxt['start'] - t < 6 and fade_out > 0.5:
            ns = int(size * self.next_scale)
            disp = " ".join(nxt['_disp'])
            rows2 = wrap_words(nxt['_disp'], ns, self.maxw * 1.0)
            ny = top + lh * (len(rows) - 1) + self.next_gap
            for ri, row in enumerate(rows2[:2]):
                s = " ".join(nxt['_disp'][k] for k in row)
                img = text_img(s, ns, (235, 240, 255, 255), stroke=max(3, ns // 12))
                paste_c(frame, img, self.frame_w / 2, ny + ri * ns * 1.1, alpha=0.62)

def beat_info(t, beats):
    i = np.searchsorted(beats, t) - 1
    if i < 0: return 0.0, 0, 0.0
    dt = t - beats[i]
    return math.exp(-dt / 0.16), i, dt
