# Tue Dec 29 2026: short sing-along reel, Gavel (dance-gavel-bsb-0), O Come All Ye Faithful hero roll-call bridge
# ("Buster and Baboom, Gavel and Scout ... He's the reason that we sing!"), song 68.4 to 80.9 + end card.
# Theme: icy winter night, teal aurora ribbons, falling snow, snowy ground; lyrics on a green board with a
# bouncing gold star over the word being sung (not the purple stage / underline style of Dec 22).
from lib import *
import json, subprocess, os, shutil

W, H, FPS = 1080, 1920, 30
A0, A1 = 68.4, 80.9
END = 3.0
DUR = (A1 - A0) + END
N = int(FPS * DUR)
fr = 'frames_tue1229'
shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
MUS = '/home/claude/boomsquadsocialmedia/music/christmas-classics-vol-1/'
SONG = MUS + '07-O-Come-All-Ye-Faithful.mp3'
lines = json.load(open(MUS + 'lyrics/07-O-Come-All-Ye-Faithful.json'))['lines'][18:22]

gav = fit(clean_sprite('sp/gavel_dance.png'), h=760)
lg = logo(400)
F_H = font(F_LUCKY, 96); F_L = font(F_FRED7, 64); F_S = font(F_FRED7, 46)

# static background
g = np.zeros((H, W, 4), np.uint8)
top, bot = np.array([8, 24, 70]), np.array([20, 90, 140])
ys = np.linspace(0, 1, H)[:, None]
g[..., :3] = (top * (1 - ys) + bot * ys).astype(np.uint8)[:, None, :]
g[..., 3] = 255
BASE = Image.fromarray(g)
_d = ImageDraw.Draw(BASE)
_r = random.Random(29)
for _ in range(90):
    x, y = _r.randint(0, W), _r.randint(0, 1100)
    rr = _r.choice([1, 2, 2, 3])
    _d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255, _r.randint(120, 230)))
# snowy ground with outline
_d.ellipse((-300, 1600, 700, 2300), fill=(236, 246, 255, 255), outline=(20, 30, 60, 255), width=6)
_d.ellipse((350, 1570, 1400, 2300), fill=(248, 252, 255, 255), outline=(20, 30, 60, 255), width=6)
FLAKES = [(_r.uniform(0, W), _r.uniform(0, H), _r.uniform(40, 110), _r.randint(3, 8), _r.uniform(0, 6.28)) for _ in range(70)]


def ease(t):
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3


def scene(t):
    im = BASE.copy()
    # aurora ribbons
    au = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ad = ImageDraw.Draw(au)
    for k, (col, base_y) in enumerate((((80, 255, 200), 520), ((120, 200, 255), 600), ((200, 140, 255), 680))):
        pts = [(x, base_y + 70 * math.sin(x / 170 + t * 0.9 + k * 1.3) + 30 * math.sin(x / 60 + t * 1.7)) for x in range(-20, W + 40, 20)]
        poly = pts + [(x, y + 120) for x, y in reversed(pts)]
        ad.polygon(poly, fill=col + (46,))
    im.alpha_composite(au.filter(ImageFilter.GaussianBlur(22)))
    # falling snow
    d = ImageDraw.Draw(im)
    for x0, y0, sp, r, ph in FLAKES:
        y = (y0 + sp * t) % H
        x = x0 + 14 * math.sin(t * 1.2 + ph)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 200))
    return im


def board(t_song):
    cur = 0
    for i, l in enumerate(lines):
        if t_song >= l['start'] - 0.3:
            cur = i
    l = lines[cur]
    bw, bh = 980, 360
    box = rounded((bw, bh), 36, (30, 110, 70, 255), outline=(255, 214, 0, 255), ow=10)
    bd = ImageDraw.Draw(box)
    bd.rounded_rectangle((18, 18, bw - 18, bh - 18), 26, outline=(255, 255, 255, 120), width=3)
    words = l['words']
    rows, row, wsum = [], [], 0
    for w in words:
        wl = bd.textlength(w['w'] + ' ', font=F_L)
        if wsum + wl > 880 and row:
            rows.append(row); row, wsum = [], 0
        row.append((w, wl)); wsum += wl
    rows.append(row)
    y0 = 200 - (len(rows) - 1) * 42
    star = None
    for r, rw in enumerate(rows):
        tot = sum(wl for _, wl in rw)
        x = bw / 2 - tot / 2
        for j, (w, wl) in enumerate(rw):
            sung = t_song >= w['start']
            yy = y0 + r * 86
            bd.text((x, yy), w['w'], font=F_L, fill=(255, 230, 90) if sung else (255, 255, 255), anchor='lm')
            if sung:
                star = (x + (wl - 18) / 2, yy, t_song - w['start'], r, len(rows))
            x += wl
    if star:
        sx, sy, dt, rr, nr = star
        hop = 30 * abs(math.sin(min(dt, 0.5) / 0.5 * math.pi)) if dt < 0.5 else 0
        cy = (sy - 62 - hop) if rr == 0 else (sy + 62 + hop)
        bd.polygon(star_pts(sx, cy, 24, 10), fill=(255, 214, 0), outline=(120, 60, 0))
    return box


for i in range(N):
    t = i / FPS
    ts = A0 + t
    bg = scene(t)
    d = ImageDraw.Draw(bg)
    if t < DUR - END:
        k = ease(t / 0.5)
        text_outlined(d, (W // 2, 210 - int(60 * (1 - k))), 'HERO ROLL CALL!', F_H, (255, 214, 0), outline=(10, 20, 60), ow=9)
        text_outlined(d, (W // 2, 315 - int(60 * (1 - k))), 'Sing along with Gavel', font(F_LUCKY, 70), (255, 255, 255), outline=(10, 20, 60), ow=8)
        sc = min(1, ease((t - 0.2) / 0.4))
        if sc > 0:
            bx = board(ts)
            bx = bx.resize((max(1, int(bx.width * sc)), max(1, int(bx.height * sc))), Image.LANCZOS)
            paste_shadowed(bg, bx, ((W - bx.width) // 2, 420 + (360 - bx.height) // 2), offset=(8, 10), blur=10, alpha=110)
        # Gavel bounces on the beat
        b = abs(math.sin(t * math.pi * 1.75))
        gy = 1740 - gav.height - int(34 * b)
        tilt = 4 * math.sin(t * math.pi * 1.75)
        gr = gav.rotate(tilt, resample=Image.BICUBIC, expand=True)
        paste_shadowed(bg, gr, ((W - gr.width) // 2, gy), offset=(8, 10), blur=10, alpha=90)
        text_outlined(d, (W // 2, 1820), 'O Come, All Ye Faithful  |  The Boom Squad', F_S, (255, 255, 255), outline=(10, 20, 60), ow=4)
    else:
        te = t - (DUR - END)
        k = ease(te / 0.5)
        lgx = lg.resize((max(1, int(lg.width * (0.6 + 0.4 * k))), max(1, int(lg.height * (0.6 + 0.4 * k)))), Image.LANCZOS)
        bg.alpha_composite(lgx, ((W - lgx.width) // 2, 340 - lgx.height // 2))
        text_outlined(d, (W // 2, 610), 'EVERY HERO BOWS', font(F_LUCKY, 84), (255, 214, 0), outline=(10, 20, 60), ow=8)
        text_outlined(d, (W // 2, 705), 'TO KING JESUS!', font(F_LUCKY, 84), (255, 214, 0), outline=(10, 20, 60), ow=8)
        text_outlined(d, (W // 2, 820), 'Christmas Classics, Vol. 1', F_L, (255, 255, 255), outline=(10, 20, 60), ow=5)
        text_outlined(d, (W // 2, 915), 'Full episodes on YouTube', F_S, (255, 255, 255), outline=(10, 20, 60), ow=4)
        text_outlined(d, (W // 2, 980), 'youtube.com/@BoomSquadBuddies', F_S, (180, 240, 255), outline=(10, 20, 60), ow=4)
        gs = fit(gav, h=600)
        paste_shadowed(bg, gs, ((W - gs.width) // 2, 1740 - gs.height), offset=(8, 10), blur=10, alpha=90)
    if t < 0.2 or t > DUR - 0.4:
        a = t / 0.2 if t < 0.2 else (DUR - t) / 0.4
        bg.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (1 - max(0, min(1, a)))))))
    bg.convert('RGB').save(f'{fr}/{i:04d}.png')

subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{fr}/%04d.png',
                '-ss', str(A0), '-t', str(DUR), '-i', SONG,
                '-filter_complex', f'[1:a]afade=t=in:d=0.25,afade=t=out:st={A1 - A0}:d={END - 0.2},loudnorm=I=-14:TP=-1.5:LRA=11[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-t', str(DUR), '-movflags', '+faststart',
                'out/2026-12-29-singalong-gavel.mp4'], check=True)
print('ok')
