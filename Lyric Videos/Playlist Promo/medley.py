#!/usr/bin/env python3
"""Boom Squad final playlist promo: 6-song medley reel (1080x1920) + Pinterest card."""
import subprocess, math, random, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = '/home/claude/boomsquadsocialmedia'
LV = R + '/Lyric Videos'
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
LG = '/tmp/claude-0/fonts/LuckiestGuy.ttf'
FR = '/tmp/claude-0/fonts/Fredoka-Bold.ttf'
def font(p, s): return ImageFont.truetype(p, s)

PPU = Image.open(LV + '/_engine/ppu/album-card-1000.jpg').convert('RGB')
XMAS = Image.open(R + '/music/christmas-classics-vol-1/cover.png').convert('RGB')
LOGO = Image.open(LV + '/_engine/ppu/logo.png').convert('RGBA')

SEGS = [  # file, start, end, title, album
    ('Hero Spark/TheBoomSquad-HeroSpark-KaraokeCountdown-Reel-1080x1920_2026-12-20.mp4', 11.40, 16.95, 'HERO SPARK', 'Power Power Up'),
    ('Squad Groove/TheBoomSquad-SquadGroove-ChorusSingAlong-Reel-1080x1920_2026-12-22.mp4', 5.10, 9.85, 'SQUAD GROOVE', 'Power Power Up'),
    ('Christmas Classics Vol 1/Go Tell It on the Mountain/TheBoomSquad-GoTellItOnTheMountain-CharacterDuet-Reel-1080x1920_2026-12-23.mp4', 14.95, 20.05, 'GO TELL IT ON THE MOUNTAIN', 'Christmas Classics, Vol. 1'),
    ('Power Drop/TheBoomSquad-PowerDrop-HandMotionsChallenge-Reel-1080x1920_2026-12-21.mp4', 16.55, 20.80, 'POWER DROP', 'Power Power Up'),
    ('Campfire Heroes/TheBoomSquad-CampfireHeroes-GuessTheSong-Reel-1080x1920_2026-12-21.mp4', 4.40, 8.45, 'CAMPFIRE HEROES', 'Power Power Up'),
    ('Christmas Classics Vol 1/O Come All Ye Faithful/TheBoomSquad-OComeAllYeFaithful-LearnTheWords-Reel-1080x1920_2026-12-23.mp4', 18.25, 24.35, 'O COME, ALL YE FAITHFUL', 'Christmas Classics, Vol. 1'),
]
XF = 0.2
OPEN, END = 2.0, 3.6

def stroke_text(d, xy, txt, f, fill, sw=8, anchor='mm'):
    d.text(xy, txt, font=f, fill=fill, stroke_width=sw, stroke_fill=(20, 10, 40), anchor=anchor)

def fit(txt, path, size, maxw):
    while size > 20:
        f = font(path, size)
        if f.getlength(txt) <= maxw: return f
        size -= 4
    return font(path, size)

def bg(t, colors=((255, 140, 0), (255, 70, 120))):
    # sunburst rays, rotating slowly
    im = Image.new('RGB', (W, H), colors[0])
    d = ImageDraw.Draw(im)
    cx, cy = W / 2, H * 0.42
    n = 18
    for i in range(n):
        a0 = (i / n) * 2 * math.pi + t * 0.25
        a1 = a0 + math.pi / n
        L = 2600
        d.polygon([(cx, cy), (cx + L * math.cos(a0), cy + L * math.sin(a0)), (cx + L * math.cos(a1), cy + L * math.sin(a1))], fill=(255, 168, 40))
    # soft vertical tint to pink at bottom
    grad = Image.new('L', (1, H))
    for y in range(H): grad.putpixel((0, y), int(150 * max(0, (y - H * 0.55) / (H * 0.45))))
    pink = Image.new('RGB', (W, H), colors[1])
    im = Image.composite(pink, im, grad.resize((W, H)))
    return im

random.seed(7)
CONF = [(random.random() * W, random.random() * H, random.choice([(255, 255, 255), (60, 220, 90), (40, 170, 255), (255, 230, 60)]), random.uniform(60, 160)) for _ in range(70)]
def confetti(im, t):
    d = ImageDraw.Draw(im)
    for x, y, c, v in CONF:
        yy = (y + v * t) % H
        d.rectangle([x, yy, x + 9, yy + 14], fill=c)

def pop(t, t0, dur=0.35):
    """bouncy scale 0->1 with overshoot"""
    u = (t - t0) / dur
    if u <= 0: return 0.0
    if u >= 1: return 1.0
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2

def paste_scaled(im, src, cx, cy, w, s, rot=0):
    if s <= 0.01: return
    ww = max(2, int(w * s))
    hh = max(2, int(src.height * ww / src.width))
    a = src.resize((ww, hh), Image.LANCZOS)
    if a.mode != 'RGBA': a = a.convert('RGBA')
    if rot: a = a.rotate(rot, resample=Image.BICUBIC, expand=True)
    im.paste(a, (int(cx - a.width / 2), int(cy - a.height / 2)), a)

def card(src, w):
    """album cover with white border + soft shadow (artwork frame, not a sprite)"""
    c = src.resize((w, w), Image.LANCZOS)
    b = 14
    out = Image.new('RGBA', (w + 2 * b, w + 2 * b), (255, 255, 255, 255))
    out.paste(c, (b, b))
    return out

XC, PC = card(XMAS, 400), card(PPU, 400)

def text_layer(t, lines):
    """lines: (t0, y, text, fontpath, size, fill)"""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for t0, y, txt, fp, size, fill in lines:
        s = pop(t, t0)
        if s <= 0: continue
        f = fit(txt, fp, size, W - 90)
        tmp = Image.new('RGBA', (W, int(size * 1.8)), (0, 0, 0, 0))
        stroke_text(ImageDraw.Draw(tmp), (W / 2, tmp.height / 2), txt, f, fill, sw=max(4, size // 10))
        paste_scaled(lay, tmp, W / 2, y, W, s)
    return lay

def opener_frame(t):
    im = bg(t)
    confetti(im, t)
    im = im.convert('RGBA')
    paste_scaled(im, LOGO, W / 2, 170, 320, pop(t, 0.0))
    im.alpha_composite(text_layer(t, [
        (0.15, 430, 'NEW YEAR', LG, 150, (255, 230, 60)),
        (0.35, 590, 'SING-ALONG!', LG, 150, (255, 255, 255)),
        (0.60, 740, '6 SONGS. 1 BIG SING-ALONG!', FR, 70, (255, 255, 255)),
    ]))
    bob = math.sin(t * 6) * 10
    paste_scaled(im, XC, W / 2 - 235, 1130 + bob, XC.width, pop(t, 0.8), rot=5)
    paste_scaled(im, PC, W / 2 + 235, 1130 - bob, PC.width, pop(t, 0.95), rot=-5)
    im.alpha_composite(text_layer(t, [(1.15, 1520, 'SING EVERY WORD WITH US!', FR, 62, (255, 230, 60))]))
    return im.convert('RGB')

def end_frame(t):
    im = bg(t + 3, colors=((255, 120, 0), (230, 50, 140)))
    confetti(im, t)
    im = im.convert('RGBA')
    paste_scaled(im, LOGO, W / 2, 170, 320, 1.0)
    bob = math.sin(t * 6) * 10
    paste_scaled(im, XC, W / 2 - 235, 620 + bob, XC.width, pop(t, 0.0), rot=5)
    paste_scaled(im, PC, W / 2 + 235, 620 - bob, PC.width, pop(t, 0.12), rot=-5)
    im.alpha_composite(text_layer(t, [
        (0.30, 1000, 'STREAM IT EVERYWHERE', LG, 104, (255, 230, 60)),
        (0.45, 1120, 'Christmas Classics, Vol. 1', FR, 64, (255, 255, 255)),
        (0.55, 1200, '+ Power Power Up', FR, 64, (255, 255, 255)),
        (0.75, 1330, 'Spotify | Apple Music | and more', FR, 50, (255, 255, 255)),
        (1.00, 1520, 'JOIN THE SQUAD!', LG, 130, (60, 230, 100)),
    ]))
    return im.convert('RGB')

def render_frames(fn, dur, path):
    n = int(round(dur * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(fn(i / FPS).tobytes())
    p.stdin.close(); p.wait()

def pill(title, album, idx):
    lay = Image.new('RGBA', (W, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ft = fit(title, LG, 66, 860)
    fa = font(FR, 40)
    tw = max(ft.getlength(title), fa.getlength(album)) + 110
    x0 = (W - tw) / 2
    d.rounded_rectangle([x0, 30, x0 + tw, 200], radius=40, fill=(30, 20, 70, 235), outline=(255, 230, 60), width=6)
    d.text((W / 2, 95), title, font=ft, fill=(255, 230, 60), anchor='mm')
    d.text((W / 2, 158), f'Song {idx} of 6  |  {album}', font=fa, fill=(255, 255, 255), anchor='mm')
    p = f'{OUT}/pill{idx}.png'
    lay.save(p)
    return p

if __name__ == '__main__':
    render_frames(opener_frame, OPEN, f'{OUT}/v_open.mp4')
    render_frames(end_frame, END, f'{OUT}/v_end.mp4')
    # segments with title pill (pops in over 0.25 s, sits at y 1630)
    for i, (f, s, e, title, album) in enumerate(SEGS, 1):
        pp = pill(title, album, i)
        dur = e - s
        flt = (f"[1:v]format=rgba,scale=w='iw*min(1,0.6+t*2.4)':h=-1:eval=frame[p];"
               f"[0:v][p]overlay=x='(W-w)/2':y=1610+(230-h)/2:eval=frame,format=yuv420p[v];"
               f"[0:a]afade=t=in:d=0.08,afade=t=out:st={dur-0.12:.2f}:d=0.12[a]")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s}', '-t', f'{dur}', '-i', f'{LV}/{f}', '-loop', '1', '-t', f'{dur}', '-i', pp,
                        '-filter_complex', flt, '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                        '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', f'{OUT}/v_seg{i}.mov'], check=True)
    print('parts done')
