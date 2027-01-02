# Tue Jan 12 2027: short sing-along reel, Scout (dance-scout-bsb-0 fists up / dance-scout-bsb-2 marching, from Drive BSB Sprites;
# -1 rejected: pointing hand reads as 4 curled fingers; -3 rejected: thumbs-up fist shows 4 finger segments).
# Hero Spark (Power Power Up album, lyrics OK) verse 2: "When I fall down, I get back up! When I'm afraid, I pray!
# Jesus gives me courage to be a hero every day!" (song 52.9 to 64.5) + end card. The Hero Spark 3:30 PM reel (Dec 27)
# used the bridge into the chorus (1:18.2 to 1:40.6); this verse has not been used in a reel. No 3:30 PM song reel on Jan 12.
# Theme (new, first ordinary-time Tuesday): sunny morning skate park, bright cyan sky + puffy clouds, grass, a blue quarter-pipe
# ramp and a traffic cone; lyrics on a big tilted yellow comic panel with a halftone corner; the word being sung gets a hot-pink
# highlight pill and a little orange spark star hops above it (not the purple stage / green board / wooden plank of past Tuesdays).
# Rule 3: pose swaps every 2 beats (172 bpm grid from librosa, phase 53.12 s) with a squash bounce each beat.
# Rule 2: no stroke/glow/drop shadow on the sprite; only a soft ground ellipse under Scout.
from lib import *
import json, subprocess, os, shutil

W, H, FPS = 1080, 1920, 30
A0, A1 = 52.9, 64.5
END = 3.0
DUR = (A1 - A0) + END
N = int(FPS * DUR)
BEAT, PH = 0.34451, 53.119
fr = 'frames_tue0112'
shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
ROOT = '/home/claude/boomsquadsocialmedia/'
SONG = ROOT + 'music/album-power-power-up/07-Hero-Spark.mp3'
lines = json.load(open(ROOT + 'Lyric Videos/_engine/ppu/ly/07.json'))['lines'][15:19]
assert lines[0]['text'].startswith('When I fall down') and lines[3]['text'].startswith('to be a hero')

POSES = [fit(clean_sprite('sp/scout_d0p.png', strip_border=True), h=780),
         fit(clean_sprite('sp/scout_d2p.png', strip_border=True), h=770)]
lg = logo(440)
F_H = font(F_LUCKY, 110); F_L = font(F_FRED7, 66); F_S = font(F_FRED7, 44)
OUT = (30, 24, 60)
PINK = (255, 64, 160)

# static background
g = np.zeros((H, W, 4), np.uint8)
ys = np.linspace(0, 1, H)[:, None]
c0, c1 = np.array([40, 170, 255]), np.array([170, 235, 255])
col = c0 * (1 - ys) + c1 * ys
g[..., :3] = col.astype(np.uint8)[:, None, :]
g[..., 3] = 255
BASE = Image.fromarray(g)
_d = ImageDraw.Draw(BASE)
# sun with soft rays
sun = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sun)
for k in range(12):
    a = math.radians(k * 30)
    sd.polygon([(930, 190), (930 + 700 * math.cos(a - 0.08), 190 + 700 * math.sin(a - 0.08)),
                (930 + 700 * math.cos(a + 0.08), 190 + 700 * math.sin(a + 0.08))], fill=(255, 255, 210, 45))
sd.ellipse((830, 90, 1030, 290), fill=(255, 236, 120, 255))
BASE.alpha_composite(sun.filter(ImageFilter.GaussianBlur(3)))


def cloud(d, x, y, s):
    for dx, dy, r in [(0, 0, 60), (70, -30, 75), (150, 0, 60), (75, 20, 60)]:
        d.ellipse((x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s), fill=(255, 255, 255, 235))


cl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cl)
cloud(cd, 60, 1040, 0.9); cloud(cd, 760, 1120, 0.7)
BASE.alpha_composite(cl)
_d = ImageDraw.Draw(BASE)
# distant trees / hills
_d.ellipse((-300, 1250, 500, 1700), fill=(110, 205, 120, 255))
_d.ellipse((380, 1270, 1400, 1720), fill=(90, 190, 110, 255))
# quarter-pipe ramp (right)
_d.rectangle((760, 1330, W + 10, 1610), fill=(70, 120, 230, 255), outline=OUT, width=7)
_d.pieslice((540, 1110, 1000, 1570), 0, 90, fill=(170, 230, 255, 255))
_d.arc((540, 1110, 1000, 1570), 0, 90, fill=OUT, width=7)
_d.rectangle((990, 1320, W + 10, 1345), fill=(230, 235, 245, 255), outline=OUT, width=5)
for x in range(800, W, 90):
    _d.line((x, 1400, x, 1600), fill=(50, 95, 200, 255), width=3)
# ground: concrete pad + grass strip
_d.rectangle((-10, 1600, W + 10, 1760), fill=(205, 210, 220, 255), outline=OUT, width=6)
for x in range(0, W, 180):
    _d.line((x, 1603, x - 40, 1757), fill=(170, 175, 190, 255), width=4)
_d.rectangle((-10, 1760, W + 10, H + 10), fill=(80, 190, 90, 255), outline=OUT, width=6)
# traffic cone (left)
_d.polygon([(110, 1610), (150, 1470), (190, 1610)], fill=(255, 130, 30, 255), outline=OUT)
_d.rectangle((135, 1520, 165, 1545), fill=(255, 255, 255, 255))
_d.rectangle((85, 1600, 215, 1625), fill=(255, 130, 30, 255), outline=OUT, width=4)


def ease(t):
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3


def spark(d, cx, cy, r, fill):
    d.polygon(star_pts(cx, cy, r, r * 0.45, n=4, rot=-90), fill=fill, outline=OUT)


def panel(t_song):
    cur = 0
    for i, l in enumerate(lines):
        if t_song >= l['start'] - 0.3:
            cur = i
    l = lines[cur]
    bw, bh = 960, 330
    box = Image.new('RGBA', (bw + 40, bh + 140), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
    bd.rounded_rectangle((28, 98, bw + 18, bh + 88), 30, fill=(30, 24, 60, 255))  # offset comic block shadow (flat, not a sprite)
    bd.rounded_rectangle((10, 80, bw, bh + 70), 30, fill=(255, 226, 60, 255), outline=OUT, width=8)
    for yy in range(96, 96 + 110, 22):  # halftone corner
        for xx in range(bw - 150, bw - 20, 22):
            if (xx - (bw - 150)) + (yy - 96) < 150:
                bd.ellipse((xx - 5, yy - 5, xx + 5, yy + 5), fill=(255, 180, 40, 255))
    words = l['words']
    wls = [(w, bd.textlength(w['w'] + ' ', font=F_L)) for w in words]
    tot_all = sum(x for _, x in wls)
    if tot_all <= 840:
        rows = [wls]
    else:  # exactly two balanced rows, no lonely last word
        cum, best, bk = 0, 1e9, 1
        for j in range(1, len(wls)):
            cum += wls[j - 1][1]
            if abs(cum - tot_all / 2) < best:
                best, bk = abs(cum - tot_all / 2), j
        rows = [wls[:bk], wls[bk:]]
    y0 = 80 + (bh - 10) // 2 - (len(rows) - 1) * 46
    cur_w = None
    for r, rw in enumerate(rows):
        tot = sum(wl for _, wl in rw)
        x = 10 + bw / 2 - tot / 2
        for w, wl in rw:
            yy = y0 + r * 92
            tl = bd.textlength(w['w'], font=F_L)
            if w['start'] <= t_song < w['end'] + 0.15:
                cur_w = (x + tl / 2, yy, r)
                bd.rounded_rectangle((x - 10, yy - 44, x + tl + 10, yy + 44), 22, fill=PINK + (255,))
            sung = t_song >= w['start']
            bd.text((x, yy), w['w'], font=F_L, fill=(255, 255, 255) if sung else (60, 40, 90), anchor='lm',
                    stroke_width=5 if sung else 0, stroke_fill=OUT)
            x += wl
    return box, cur_w


for i in range(N):
    t = i / FPS
    ts = A0 + t
    bg = BASE.copy()
    d = ImageDraw.Draw(bg)
    # drifting little sparks in the sky
    for k in range(6):
        sx = (120 + k * 170 + 30 * math.sin(t * 1.3 + k)) % W
        sy = 930 + 60 * math.sin(t * 0.9 + k * 1.7)
        spark(d, sx, sy, 14 + 4 * math.sin(t * 5 + k), (255, 255, 255, 200))
    if t < DUR - END:
        k = ease(t / 0.5)
        text_outlined(d, (W // 2, 300 - int(60 * (1 - k))), 'GET BACK UP!', F_H, (255, 226, 60), outline=OUT, ow=10)
        text_outlined(d, (W // 2, 410 - int(60 * (1 - k))), 'Sing along with Scout', font(F_LUCKY, 68), (255, 255, 255), outline=OUT, ow=8)
        sc = min(1, ease((t - 0.2) / 0.4))
        if sc > 0:
            bx, cw = panel(ts)
            if cw:
                bdr = ImageDraw.Draw(bx)
                hop = 14 * abs(math.sin(math.pi * ((ts - PH) / BEAT)))
                sy = cw[1] - 62 - hop if cw[2] == 0 else cw[1] + 60 + hop  # row 2: spark hops below so it never covers row 1
                spark(bdr, cw[0], sy, 20, (255, 140, 30, 255))
            sw = max(1, int(bx.width * sc)); sh = max(1, int(bx.height * sc))
            bx = bx.resize((sw, sh), Image.LANCZOS).rotate(-2, resample=Image.BICUBIC, expand=True)
            bg.alpha_composite(bx, ((W - bx.width) // 2, 450 + (470 - bx.height) // 2))
        bt = (ts - PH) / BEAT
        pose = POSES[int(bt // 2) % 2]
        ph = bt % 1
        hop = 34 * math.sin(math.pi * min(1, ph / 0.6)) if ph < 0.6 else 0
        sq = 1 - 0.05 * max(0, 1 - ph / 0.2)
        pr = pose.resize((int(pose.width * (2 - sq)), int(pose.height * sq)), Image.LANCZOS)
        foot = 1700
        sw2 = int(200 - hop * 1.5)
        sh_im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sdd = ImageDraw.Draw(sh_im)
        sdd.ellipse((W // 2 - 40 - sw2, foot - 20, W // 2 - 40 + sw2, foot + 20), fill=(30, 30, 50, 90))
        bg.alpha_composite(sh_im.filter(ImageFilter.GaussianBlur(8)))
        bg.alpha_composite(pr, ((W - pr.width) // 2 - 40, foot - pr.height - int(hop)))
        d = ImageDraw.Draw(bg)
        text_outlined(d, (W // 2, 1850), 'Hero Spark  |  The Boom Squad', F_S, (255, 255, 255), outline=OUT, ow=4)
    else:
        te = t - (DUR - END)
        k = ease(te / 0.5)
        lgx = lg.resize((max(1, int(lg.width * (0.6 + 0.4 * k))), max(1, int(lg.height * (0.6 + 0.4 * k)))), Image.LANCZOS)
        bg.alpha_composite(lgx, ((W - lgx.width) // 2, 400 - lgx.height // 2))
        text_outlined(d, (W // 2, 660), 'JESUS GIVES YOU', font(F_LUCKY, 96), (255, 226, 60), outline=OUT, ow=9)
        text_outlined(d, (W // 2, 765), 'COURAGE!', font(F_LUCKY, 110), (255, 226, 60), outline=OUT, ow=9)
        text_outlined(d, (W // 2, 880), 'Power Power Up album', F_L, (255, 255, 255), outline=OUT, ow=5)
        text_outlined(d, (W // 2, 970), 'Full episodes on YouTube', F_S, (255, 255, 255), outline=OUT, ow=4)
        text_outlined(d, (W // 2, 1030), 'youtube.com/@BoomSquadBuddies', F_S, (255, 240, 170), outline=OUT, ow=4)
        bt = (ts - PH) / BEAT
        pose = fit(POSES[int(bt // 2) % 2], h=460)
        bg.alpha_composite(pose, ((W - pose.width) // 2 - 40, 1700 - pose.height))
    if t < 0.2 or t > DUR - 0.4:
        a = t / 0.2 if t < 0.2 else (DUR - t) / 0.4
        bg.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (1 - max(0, min(1, a)))))))
    bg.convert('RGB').save(f'{fr}/{i:04d}.png')

os.makedirs('out', exist_ok=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{fr}/%04d.png',
                '-ss', str(A0), '-t', str(DUR), '-i', SONG,
                '-filter_complex', f'[1:a]afade=t=in:d=0.25,afade=t=out:st={A1 - A0}:d={END - 0.2},loudnorm=I=-14:TP=-1.5:LRA=11[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-t', str(DUR), '-movflags', '+faststart',
                'out/2027-01-12-singalong-scout.mp4'], check=True)
print('ok')
