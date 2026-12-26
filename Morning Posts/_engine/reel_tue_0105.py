# Tue Jan 5 2027: short sing-along reel, Ratchet (dance-ratchet-bsb-0 / -1 from Drive BSB Sprites; -2 rejected: 4 fingers),
# Deck the Halls verse "Up the ladder to the treehouse, string the lights up high! Every light reminds us of the light
# that came to shine!" (song 28.4 to 39.7) + end card. The 3:30 PM Deck the Halls reel (Dec 19) used the chorus x2 (80.6-106.6).
# Theme: Twelfth Night dusk, coral-to-indigo sky, big treehouse deck, a swooping string of colored bulbs across the top;
# lyrics on a hanging wooden plank sign, sung words turn gold and a glowing bulb lights above the word being sung
# (not the purple stage underline of Dec 22 or the green board + star of Dec 29).
# Rule 3: pose swaps every 2 beats (172 bpm, beat phase 20.32 s) with a squash bounce each beat.
# Rule 2: no stroke/glow/drop shadow on sprites; only a soft ground ellipse under Ratchet.
from lib import *
import json, subprocess, os, shutil

W, H, FPS = 1080, 1920, 30
A0, A1 = 28.4, 39.7
END = 3.0
DUR = (A1 - A0) + END
N = int(FPS * DUR)
BEAT, PH = 60 / 172.0, 20.32
fr = 'frames_tue0105'
shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
MUS = '/home/claude/boomsquadsocialmedia/music/christmas-classics-vol-1/'
SONG = MUS + '03-Deck-the-Halls.mp3'
lines = json.load(open(MUS + 'lyrics/03-Deck-the-Halls.json'))['lines'][4:8]

def clear_white_at(im, pts):
    """Remove enclosed sticker-white gap fills (no transparent hole, so prep_pockets misses them) at given points."""
    a = np.array(im); rgb = a[..., :3].astype(int)
    m = ((rgb.min(2) > 200) & (a[..., 3] > 200)).astype(np.uint8)
    n, lab = cv2.connectedComponents(m, connectivity=4)
    for x, y in pts:
        k = lab[y, x]
        if k:
            sel = cv2.dilate((lab == k).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (rgb.min(2) > 150)
            a[..., 3] = np.where(sel, 0, a[..., 3])
    return Image.fromarray(a)


_r1 = clean_sprite('sp/ratchet_d1p.png', strip_border=True)
_r1 = clear_white_at(_r1, [(178, 490)])  # white sliver between hip hand and coat
POSES = [fit(clean_sprite('sp/ratchet_d0p.png', strip_border=True), h=640), fit(_r1, h=640)]
lg = logo(420)
F_H = font(F_LUCKY, 100); F_L = font(F_FRED7, 62); F_S = font(F_FRED7, 44)
OUT = (40, 20, 50)
BULB_COLS = [(255, 70, 70), (60, 210, 110), (255, 200, 40), (70, 160, 255), (255, 120, 220)]

# static background: dusk sky, stars, treehouse deck
g = np.zeros((H, W, 4), np.uint8)
ys = np.linspace(0, 1, H)[:, None]
c0, c1, c2 = np.array([28, 26, 92]), np.array([120, 60, 140]), np.array([255, 140, 110])
col = np.where(ys < 0.55, c0 * (1 - ys / 0.55) + c1 * (ys / 0.55), c1 * (1 - (ys - 0.55) / 0.45) + c2 * ((ys - 0.55) / 0.45))
g[..., :3] = col.astype(np.uint8)[:, None, :]
g[..., 3] = 255
BASE = Image.fromarray(g)
_d = ImageDraw.Draw(BASE)
_r = random.Random(105)
for _ in range(70):
    x, y = _r.randint(0, W), _r.randint(0, 900)
    rr = _r.choice([1, 2, 2, 3])
    _d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 250, 220, _r.randint(110, 220)))
# distant snowy hills
_d.ellipse((-400, 1380, 600, 1900), fill=(190, 170, 220, 255))
_d.ellipse((450, 1360, 1500, 1900), fill=(210, 190, 235, 255))
# tree trunk + branches behind the deck
_d.rectangle((90, 1450, 230, H), fill=(110, 66, 40, 255), outline=OUT, width=6)
_d.rectangle((860, 1450, 1000, H), fill=(110, 66, 40, 255), outline=OUT, width=6)
# wooden deck planks
_d.rectangle((-10, 1560, W + 10, 1660), fill=(176, 110, 60, 255), outline=OUT, width=7)
for x in range(0, W, 120):
    _d.line((x, 1563, x, 1657), fill=(120, 70, 36, 255), width=4)
_d.rectangle((-10, 1660, W + 10, 1700), fill=(130, 78, 40, 255), outline=OUT, width=6)
# railing posts + rail
for x in (40, 1040):
    _d.rectangle((x - 16, 1400, x + 16, 1565), fill=(160, 98, 52, 255), outline=OUT, width=5)
_d.rectangle((20, 1400, 1060, 1430), fill=(160, 98, 52, 255), outline=OUT, width=5)
# ladder going down
for x in (440, 640):
    _d.rectangle((x - 12, 1700, x + 12, H + 10), fill=(150, 90, 48, 255), outline=OUT, width=5)
for y in range(1740, H, 70):
    _d.rectangle((428, y, 652, y + 18), fill=(176, 110, 60, 255), outline=OUT, width=4)


def light_string(t):
    """Swooping wire of bulbs across the top; bulbs twinkle in a chase."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for seg in range(3):
        x0, x1 = seg * 380 - 40, seg * 380 + 380
        for k in range(21):
            u = k / 20
            pts.append((x0 + (x1 - x0) * u, 70 + 90 * math.sin(math.pi * u)))
    d.line(pts, fill=(30, 50, 30, 255), width=5)
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    n = 0
    for i, (x, y) in enumerate(pts):
        if i % 3: continue
        c = BULB_COLS[n % len(BULB_COLS)]
        on = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * 6 - n * 0.9))
        gd.ellipse((x - 26, y - 10, x + 26, y + 46), fill=c + (int(110 * on),))
        n += 1
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    n = 0
    for i, (x, y) in enumerate(pts):
        if i % 3: continue
        c = BULB_COLS[n % len(BULB_COLS)]
        d.rectangle((x - 6, y - 2, x + 6, y + 10), fill=(70, 80, 70, 255), outline=OUT, width=2)
        d.ellipse((x - 11, y + 8, x + 11, y + 36), fill=c + (255,), outline=OUT, width=3)
        d.ellipse((x - 5, y + 13, x, y + 20), fill=(255, 255, 255, 170))
        n += 1
    return im


def ease(t):
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3


def sign(t_song):
    cur = 0
    for i, l in enumerate(lines):
        if t_song >= l['start'] - 0.3:
            cur = i
    l = lines[cur]
    bw, bh = 980, 330
    box = Image.new('RGBA', (bw, bh + 110), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
    # ropes
    bd.line((150, 0, 150, 120), fill=(220, 190, 130, 255), width=10)
    bd.line((bw - 150, 0, bw - 150, 120), fill=(220, 190, 130, 255), width=10)
    # plank
    bd.rounded_rectangle((0, 100, bw - 1, 100 + bh), 28, fill=(150, 92, 50, 255), outline=OUT, width=8)
    for yy in (100 + bh // 3, 100 + 2 * bh // 3):
        bd.line((20, yy, bw - 20, yy), fill=(118, 70, 36, 255), width=4)
    for nx in (150, bw - 150):
        bd.ellipse((nx - 12, 108, nx + 12, 132), fill=(90, 90, 100, 255), outline=OUT, width=3)
    words = l['words']
    rows, row, wsum = [], [], 0
    for w in words:
        wl = bd.textlength(w['w'] + ' ', font=F_L)
        if wsum + wl > 880 and row:
            rows.append(row); row, wsum = [], 0
        row.append((w, wl)); wsum += wl
    rows.append(row)
    y0 = 100 + bh // 2 + 20 - (len(rows) - 1) * 44
    bulb = None
    wi = 0
    for r, rw in enumerate(rows):
        tot = sum(wl for _, wl in rw)
        x = bw / 2 - tot / 2
        for j, (w, wl) in enumerate(rw):
            sung = t_song >= w['start']
            yy = y0 + r * 88
            bd.text((x, yy), w['w'], font=F_L, fill=(255, 220, 70) if sung else (255, 244, 225), anchor='lm',
                    stroke_width=5, stroke_fill=OUT)
            if sung:
                bulb = (x + (bd.textlength(w['w'], font=F_L)) / 2, yy, wi, r)
            x += wl
            wi += 1
    return box, bulb, y0


for i in range(N):
    t = i / FPS
    ts = A0 + t
    bg = BASE.copy()
    bg.alpha_composite(light_string(t))
    d = ImageDraw.Draw(bg)
    if t < DUR - END:
        k = ease(t / 0.5)
        text_outlined(d, (W // 2, 330 - int(60 * (1 - k))), 'STRING THE LIGHTS!', F_H, (255, 214, 0), outline=OUT, ow=9)
        text_outlined(d, (W // 2, 435 - int(60 * (1 - k))), 'Sing along with Ratchet', font(F_LUCKY, 68), (255, 255, 255), outline=OUT, ow=8)
        sc = min(1, ease((t - 0.2) / 0.4))
        if sc > 0:
            bx, bulb, _ = sign(ts)
            if bulb:
                bdr = ImageDraw.Draw(bx)
                bxx, byy, wi, rr = bulb
                if rr > 0:  # second row: bulb hangs below the word so it never covers row 1
                    byy = byy + 120
                c = BULB_COLS[wi % len(BULB_COLS)]
                gl = Image.new('RGBA', bx.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
                gd.ellipse((bxx - 38, byy - 98, bxx + 38, byy - 22), fill=c + (150,))
                bx.alpha_composite(gl.filter(ImageFilter.GaussianBlur(12)))
                bdr = ImageDraw.Draw(bx)
                bdr.ellipse((bxx - 13, byy - 76, bxx + 13, byy - 44), fill=c + (255,), outline=OUT, width=3)
                bdr.rectangle((bxx - 7, byy - 88, bxx + 7, byy - 74), fill=(80, 90, 80, 255), outline=OUT, width=2)
            sw = max(1, int(bx.width * sc)); sh = max(1, int(bx.height * sc))
            bx = bx.resize((sw, sh), Image.LANCZOS)
            sway = 6 * math.sin(t * 2.2)
            bx = bx.rotate(sway * 0.4, resample=Image.BICUBIC, expand=True)
            bg.alpha_composite(bx, ((W - bx.width) // 2, 470 + (440 - bx.height) // 2))
        # Ratchet dances on the deck: pose every 2 beats, squash bounce each beat
        bt = (ts - PH) / BEAT
        pose = POSES[int(bt // 2) % 2]
        ph = bt % 1
        hop = 36 * math.sin(math.pi * min(1, ph / 0.6)) if ph < 0.6 else 0
        sq = 1 - 0.05 * max(0, 1 - ph / 0.2)
        pr = pose.resize((int(pose.width * (2 - sq)), int(pose.height * sq)), Image.LANCZOS)
        foot = 1610
        gd = ImageDraw.Draw(bg)
        sw2 = int(210 - hop * 1.5)
        sh_im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh_im)
        sd.ellipse((W // 2 - sw2, foot - 22, W // 2 + sw2, foot + 22), fill=(40, 20, 10, 90))
        bg.alpha_composite(sh_im.filter(ImageFilter.GaussianBlur(8)))
        bg.alpha_composite(pr, ((W - pr.width) // 2, foot - pr.height - int(hop)))
        d = ImageDraw.Draw(bg)
        text_outlined(d, (W // 2, 1855), 'Deck the Halls  |  The Boom Squad', F_S, (255, 255, 255), outline=OUT, ow=4)
    else:
        te = t - (DUR - END)
        k = ease(te / 0.5)
        lgx = lg.resize((max(1, int(lg.width * (0.6 + 0.4 * k))), max(1, int(lg.height * (0.6 + 0.4 * k)))), Image.LANCZOS)
        bg.alpha_composite(lgx, ((W - lgx.width) // 2, 420 - lgx.height // 2))
        text_outlined(d, (W // 2, 690), 'JESUS IS THE', font(F_LUCKY, 92), (255, 214, 0), outline=OUT, ow=8)
        text_outlined(d, (W // 2, 790), 'LIGHT OF THE WORLD!', font(F_LUCKY, 92), (255, 214, 0), outline=OUT, ow=8)
        text_outlined(d, (W // 2, 900), 'Christmas Classics, Vol. 1', F_L, (255, 255, 255), outline=OUT, ow=5)
        text_outlined(d, (W // 2, 990), 'Full episodes on YouTube', F_S, (255, 255, 255), outline=OUT, ow=4)
        text_outlined(d, (W // 2, 1050), 'youtube.com/@BoomSquadBuddies', F_S, (255, 230, 170), outline=OUT, ow=4)
        bt = (ts - PH) / BEAT
        pose = fit(POSES[int(bt // 2) % 2], h=440)
        bg.alpha_composite(pose, ((W - pose.width) // 2, 1610 - pose.height))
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
                'out/2027-01-05-singalong-ratchet.mp4'], check=True)
print('ok')
