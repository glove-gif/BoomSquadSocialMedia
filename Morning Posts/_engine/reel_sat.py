# Sat Dec 19 2026: "Saturday cartoon time" reel, Buster, retro TV + sunburst (orange/teal)
from lib import *
import subprocess, os, shutil

W, H, FPS, DUR = 1080, 1920, 30, 13.0
N = int(FPS * DUR)
fr = 'frames_sat'
shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)

buster = fit(clean_sprite('sp/buster.png', strip_border=True), h=740)
lg = logo(520)
F_T = font(F_LUCKY, 120); F_T2 = font(F_LUCKY, 84); F_B = font(F_FRED7, 60); F_S = font(F_FRED7, 48)


def ease(t):
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3


def pop(t):  # overshoot scale 0..1
    t = max(0, min(1, t))
    return 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2 if t > 0 else 0


def sunburst(rot):
    im = Image.new('RGBA', (W, H), (255, 140, 30, 255))
    d = ImageDraw.Draw(im)
    cx, cy = W // 2, 700
    for i in range(24):
        a0 = math.radians(rot + i * 15); a1 = math.radians(rot + i * 15 + 7.5)
        d.polygon([(cx, cy), (cx + 2400 * math.cos(a0), cy + 2400 * math.sin(a0)),
                   (cx + 2400 * math.cos(a1), cy + 2400 * math.sin(a1))], fill=(255, 176, 50, 255))
    # teal floor
    d.rectangle((0, 1500, W, H), fill=(0, 150, 160, 255))
    d.rectangle((0, 1500, W, 1520), fill=(0, 110, 120, 255))
    return im


def tv(content_fn, t):
    """retro TV frame (teal body, screen) with content drawn on screen."""
    body = rounded((900, 760), 70, (0, 120, 140, 255), outline=(20, 20, 40, 255), ow=10)
    scr = Image.new('RGBA', (700, 560), (20, 30, 80, 255))
    content_fn(scr, t)
    m = Image.new('L', scr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 699, 559), 50, fill=255)
    scr.putalpha(m)
    body.alpha_composite(scr, (40, 100))
    bd = ImageDraw.Draw(body)
    bd.rounded_rectangle((40, 100, 739, 659), 50, outline=(20, 20, 40, 255), width=8)
    for k, y in enumerate((200, 330)):
        bd.ellipse((775, y, 865, y + 90), fill=(255, 214, 0, 255), outline=(20, 20, 40, 255), width=7)
        bd.line((820, y + 45, 820 + 30 * math.cos(t * 2 + k), y + 45 + 30 * math.sin(t * 2 + k)), fill=(20, 20, 40), width=7)
    for y in range(480, 640, 30):
        bd.line((780, y, 860, y), fill=(20, 20, 40), width=6)
    # antenna
    full = Image.new('RGBA', (900, 960), (0, 0, 0, 0))
    fd = ImageDraw.Draw(full)
    fd.line((450, 200, 300, 20), fill=(20, 20, 40), width=12); fd.line((450, 200, 600, 20), fill=(20, 20, 40), width=12)
    fd.ellipse((280, 0, 320, 40), fill=(255, 60, 80)); fd.ellipse((580, 0, 620, 40), fill=(255, 60, 80))
    full.alpha_composite(body, (0, 200))
    return full


def screen1(s, t):  # title card on screen
    d = ImageDraw.Draw(s)
    for i in range(0, 700, 60):
        d.rectangle((i, 0, i + 30, 560), fill=(30, 44, 110, 255))
    sc = pop((t - 0.3) / 0.6)
    if sc > 0:
        lay = Image.new('RGBA', s.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        text_outlined(ld, (350, 200), 'SATURDAY', F_T2, (255, 214, 0), ow=8)
        text_outlined(ld, (350, 320), 'CARTOON', F_T2, (255, 255, 255), ow=8)
        text_outlined(ld, (350, 440), 'TIME!', F_T2, (90, 230, 120), ow=8)
        lay = lay.resize((max(1, int(700 * sc)), max(1, int(560 * sc))), Image.LANCZOS)
        s.alpha_composite(lay, ((700 - lay.width) // 2, (560 - lay.height) // 2))


def screen2(s, t):  # episode card
    d = ImageDraw.Draw(s)
    s.paste((200, 30, 50, 255), (0, 0, 700, 560))
    for i in range(12):
        x = (i * 61 + int(t * 40)) % 700
        y = 22 if i % 2 == 0 else 538
        d.polygon(star_pts(x, y, 14, 6), fill=(255, 255, 255, 110))
    text_outlined(d, (350, 90), 'NEW FULL EPISODE', font(F_LUCKY, 58), (255, 214, 0), ow=6)
    text_outlined(d, (350, 230), 'Heroes Share\nChristmas Joy!', font(F_LUCKY, 72), (255, 255, 255), ow=7, spacing=10)
    text_outlined(d, (350, 420), '5 Christmas superhero\nstories for kids', font(F_FRED7, 40), (255, 255, 255), ow=4)


def screen3(s, t):
    s.paste((255, 255, 255, 255), (0, 0, 700, 560))
    d = ImageDraw.Draw(s)
    # simple play button (no brand marks)
    d.rounded_rectangle((250, 60, 450, 200), 40, fill=(230, 30, 40))
    d.polygon([(325, 95), (325, 165), (390, 130)], fill=(255, 255, 255))
    d.text((350, 270), 'Watch on YouTube', font=font(F_FRED7, 54), fill=(20, 20, 40), anchor='mm')
    d.text((350, 360), 'youtube.com/', font=font(F_FRED7, 48), fill=(200, 30, 40), anchor='mm')
    d.text((350, 420), '@BoomSquadBuddies', font=font(F_FRED7, 48), fill=(200, 30, 40), anchor='mm')


for i in range(N):
    t = i / FPS
    bg = sunburst(t * 8)
    if t < 4.2:
        scr, st = screen1, t
    elif t < 9.0:
        scr, st = screen2, t - 4.2
    else:
        scr, st = screen3, t - 9.0
    # top caption
    d = ImageDraw.Draw(bg)
    top = {screen1: 'GRAB A SNACK!', screen2: 'OUT TODAY!', screen3: 'SEE YOU THERE!'}[scr]
    text_outlined(d, (W // 2, 200), top, F_T, (255, 255, 255), outline=(120, 40, 0), ow=9)
    tvim = tv(scr, st)
    yb = 330 + int(8 * math.sin(t * 6))
    bg.alpha_composite(tvim, ((W - 900) // 2, yb))
    # Buster slides in from right at 0.6s, bounces to the beat
    k = ease((t - 0.6) / 0.7)
    bx = int(W - 20 - buster.width * k)
    by = 1920 - buster.height - 70 + int(-14 * abs(math.sin(t * math.pi * 2.1)))
    if k > 0:
        paste_shadowed(bg, buster, (bx, by), offset=(8, 10), blur=10, alpha=90)
    # logo bottom-left
    bg.alpha_composite(lg, (40, 1920 - lg.height - 90))
    # fade in/out
    if t < 0.25 or t > DUR - 0.4:
        a = t / 0.25 if t < 0.25 else (DUR - t) / 0.4
        ov = Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (1 - max(0, min(1, a))))))
        bg.alpha_composite(ov)
    bg.convert('RGB').save(f'{fr}/{i:04d}.png')

subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{fr}/%04d.png',
                '-ss', '102', '-t', str(DUR), '-i', '/home/claude/boomsquadsocialmedia/music/boomsquad.mp3',
                '-filter_complex', f'[1:a]afade=t=in:d=0.3,afade=t=out:st={DUR-1.2}:d=1.2,volume=0.9[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', 'out/2026-12-19-saturday-cartoon-buster.mp4'], check=True)
print('ok')
