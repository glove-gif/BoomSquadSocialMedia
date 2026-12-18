# Tue Dec 22 2026: short sing-along reel, Baboom (sing-baboom-bsb-0), Joy to the World verse 2
# ("He rules the world with truth and grace ... and wonders of His love."), song 51.0 to 62.2 + end card.
# Theme: purple concert stage, sweeping spotlights, Christmas string lights, karaoke word highlight.
from lib import *
import json, subprocess, os, shutil

W, H, FPS = 1080, 1920, 30
A0, A1 = 51.0, 62.2          # audio window in the song
END = 3.0                    # end card seconds
DUR = (A1 - A0) + END
N = int(FPS * DUR)
fr = 'frames_tue'
shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
SONG = '/home/claude/boomsquadsocialmedia/music/christmas-classics-vol-1/01-Joy-to-the-World.mp3'
lines = json.load(open('/home/claude/boomsquadsocialmedia/music/christmas-classics-vol-1/lyrics/01-Joy-to-the-World.json'))['lines'][13:17]

bab = fit(clean_sprite('sp/baboom_sing.png', strip_border=True), h=820)
lg = logo(420)
F_H = font(F_LUCKY, 92); F_L = font(F_FRED7, 66); F_S = font(F_FRED7, 46)


def ease(t):
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3


def stage(t):
    g = np.zeros((H, W, 4), np.uint8)
    top, bot = np.array([40, 10, 90]), np.array([150, 30, 140])
    ys = np.linspace(0, 1, H)[:, None]
    g[..., :3] = (top * (1 - ys) + bot * ys).astype(np.uint8)[:, None, :]
    g[..., 3] = 255
    im = Image.fromarray(g)
    # spotlights
    sp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
    for k, (ox, ph) in enumerate(((120, 0), (960, 1.7))):
        ang = math.radians(90 + 22 * math.sin(t * 1.3 + ph))
        tx, ty = ox + 1900 * math.cos(ang), 1900 * math.sin(ang)
        px, py = -math.sin(ang) * 260, math.cos(ang) * 260
        sd.polygon([(ox, 0), (tx + px, ty + py), (tx - px, ty - py)], fill=(255, 240, 180, 46))
    im.alpha_composite(sp.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im)
    # stage floor
    d.rectangle((0, 1640, W, H), fill=(30, 12, 60, 255))
    d.rectangle((0, 1640, W, 1656), fill=(255, 200, 60, 255))
    # string lights across the top, twinkling
    pts = [(i * 12, 70 + 40 * math.sin(math.pi * i / 45)) for i in range(91)]
    d.line(pts, fill=(20, 90, 40), width=6)
    cols = [(255, 60, 70), (255, 214, 0), (60, 200, 255), (80, 230, 120)]
    for j, i in enumerate(range(4, 91, 8)):
        x, y = pts[i]
        on = (int(t * 4) + j) % 3 != 0
        c = cols[j % 4]
        if on:
            gl = Image.new('RGBA', (80, 80), (0, 0, 0, 0))
            ImageDraw.Draw(gl).ellipse((20, 20, 60, 60), fill=c + (160,))
            im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10)), (int(x) - 40, int(y) - 12))
        d.rectangle((x - 6, y, x + 6, y + 10), fill=(180, 180, 190), outline=(20, 20, 40))
        d.ellipse((x - 13, y + 8, x + 13, y + 40), fill=c if on else tuple(v // 2 for v in c), outline=(20, 20, 40), width=3)
    return im


def lyric_box(t_song):
    """karaoke box: current line big, words light up gold as they are sung; next line small below."""
    cur = None
    for i, l in enumerate(lines):
        if t_song >= l['start'] - 0.35:
            cur = i
    if cur is None:
        cur = 0
    l = lines[cur]
    box = rounded((980, 330), 40, (255, 255, 255, 235), outline=(20, 20, 40, 255), ow=8)
    bd = ImageDraw.Draw(box)
    # layout words, wrap to 2 lines
    words = l['words']
    rows, row, wsum = [], [], 0
    for w in words:
        wl = bd.textlength(w['w'] + ' ', font=F_L)
        if wsum + wl > 900 and row:
            rows.append(row); row, wsum = [], 0
        row.append((w, wl)); wsum += wl
    rows.append(row)
    y0 = 165 - (len(rows) - 1) * 42 - 30
    for r, rw in enumerate(rows):
        tot = sum(wl for _, wl in rw)
        x = 490 - tot / 2
        for w, wl in rw:
            sung = t_song >= w['start']
            bd.text((x, y0 + r * 84), w['w'], font=F_L, fill=(200, 30, 140) if sung else (40, 30, 70), anchor='lm')
            if sung:
                bd.line((x, y0 + r * 84 + 40, x + wl - 18, y0 + r * 84 + 40), fill=(255, 200, 0), width=7)
            x += wl
    if cur + 1 < len(lines):
        bd.text((490, 290), lines[cur + 1]['text'], font=font(F_FRED4, 36), fill=(120, 110, 150), anchor='mm')
    return box


for i in range(N):
    t = i / FPS
    ts = A0 + t
    bg = stage(t)
    d = ImageDraw.Draw(bg)
    if t < DUR - END:
        k = ease(t / 0.5)
        text_outlined(d, (W // 2, 230 - int(60 * (1 - k))), 'SING ALONG', F_H, (255, 214, 0), outline=(40, 10, 60), ow=9)
        text_outlined(d, (W // 2, 330 - int(60 * (1 - k))), 'WITH BABOOM!', F_H, (255, 255, 255), outline=(40, 10, 60), ow=9)
        box = lyric_box(ts)
        sc = min(1, ease((t - 0.2) / 0.4))
        if sc > 0:
            bx = box.resize((max(1, int(box.width * sc)), max(1, int(box.height * sc))), Image.LANCZOS)
            paste_shadowed(bg, bx, ((W - bx.width) // 2, 420 + (330 - bx.height) // 2), offset=(8, 10), blur=10, alpha=100)
        # Baboom sways to the beat
        sway = int(10 * math.sin(t * math.pi * 1.6))
        by = 1660 - bab.height + int(-10 * abs(math.sin(t * math.pi * 1.6)))
        paste_shadowed(bg, bab, ((W - bab.width) // 2 + sway, by), offset=(8, 10), blur=10, alpha=90)
        text_outlined(d, (W // 2, 1760), 'Joy to the World  |  The Boom Squad', F_S, (255, 255, 255), outline=(40, 10, 60), ow=4)
    else:
        te = t - (DUR - END)
        k = ease(te / 0.5)
        lgx = lg.resize((max(1, int(lg.width * (0.6 + 0.4 * k))), max(1, int(lg.height * (0.6 + 0.4 * k)))), Image.LANCZOS)
        bg.alpha_composite(lgx, ((W - lgx.width) // 2, 360 - lgx.height // 2))
        text_outlined(d, (W // 2, 640), 'SING THE WHOLE SONG!', font(F_LUCKY, 80), (255, 214, 0), outline=(40, 10, 60), ow=8)
        text_outlined(d, (W // 2, 760), 'Christmas Classics, Vol. 1', F_L, (255, 255, 255), outline=(40, 10, 60), ow=5)
        text_outlined(d, (W // 2, 860), 'Full episodes on YouTube', F_S, (255, 255, 255), outline=(40, 10, 60), ow=4)
        text_outlined(d, (W // 2, 925), 'youtube.com/@BoomSquadBuddies', F_S, (255, 230, 120), outline=(40, 10, 60), ow=4)
        bs = fit(bab, h=640)
        paste_shadowed(bg, bs, ((W - bs.width) // 2, 1660 - bs.height), offset=(8, 10), blur=10, alpha=90)
    if t < 0.2 or t > DUR - 0.4:
        a = t / 0.2 if t < 0.2 else (DUR - t) / 0.4
        bg.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (1 - max(0, min(1, a)))))))
    bg.convert('RGB').save(f'{fr}/{i:04d}.png')

subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{fr}/%04d.png',
                '-ss', str(A0), '-t', str(DUR), '-i', SONG,
                '-filter_complex', f'[1:a]afade=t=in:d=0.25,afade=t=out:st={A1 - A0}:d={END - 0.2},loudnorm=I=-14:TP=-1.5:LRA=11[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-t', str(DUR), '-movflags', '+faststart',
                'out/2026-12-22-singalong-baboom.mp4'], check=True)
print('ok')
