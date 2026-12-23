# Sat Jan 2 2027: "Saturday cartoon time" reel, Blast Captain (dance-blastcaptain-bsb-0..3, poses swap every 2 beats)
# Theme: cozy Christmas living room morning - plum wallpaper with gold stripes, wood floor, snowy window,
# fireplace with stockings, wall TV with a play button. Audio: Jingle Bells (album, lyrics OK) opening verse from 8.0 s.
# No 10:00 AM episode on Jan 2, so it points to the Full Episodes playlist.
from lib import *
import subprocess, os, shutil

W, H, FPS, DUR = 1080, 1920, 30, 15.6
N = int(FPS * DUR)
AUD0 = 8.0
BEAT, PHASE = 0.37, 0.31          # measured from the song (162 bpm), seconds from AUD0
fr = 'frames_sat3'
shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
INK = (20, 20, 40)

poses = []
for i in range(4):
    sp = clean_sprite(f'sp/bc{i}p.png', strip_border=True)
    poses.append(sp)
PH = 880
poses = [fit(p, h=PH) for p in poses]
lg = logo(400)
rnd = random.Random(11)
flakes = [(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(2, 6), rnd.uniform(25, 70)) for _ in range(45)]
sparks = [(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 6.28)) for _ in range(18)]


def ease(t):
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3


def pop(t):
    t = max(0, min(1, t))
    return 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2 if t > 0 else 0


# ---------- static room ----------
FLOOR = 1500
base = Image.new('RGBA', (W, H), (92, 34, 78, 255))
bd = ImageDraw.Draw(base)
for x in range(0, W, 90):  # wallpaper stripes
    bd.rectangle((x, 0, x + 40, FLOOR), fill=(104, 42, 90, 255))
    bd.line((x + 20, 0, x + 20, FLOOR), fill=(214, 168, 72, 120), width=3)
for y in range(0, FLOOR, 120):  # little gold dots
    for x in range(65, W, 90):
        bd.ellipse((x - 5, y + 55, x + 5, y + 65), fill=(232, 190, 90, 255))
bd.rectangle((0, FLOOR - 40, W, FLOOR), fill=(250, 238, 214, 255), outline=INK, width=5)  # baseboard
for y in range(FLOOR, H, 70):  # wood planks
    bd.rectangle((0, y, W, y + 70), fill=(176, 104, 52, 255) if (y // 70) % 2 else (162, 94, 46, 255))
    bd.line((0, y, W, y), fill=(110, 60, 30, 255), width=3)
    off = 160 * ((y // 70) % 3)
    for x in range(off, W, 480):
        bd.line((x, y, x, y + 70), fill=(110, 60, 30, 255), width=3)
# rug
bd.ellipse((60, 1640, 1020, 1880), fill=(30, 120, 90, 255), outline=INK, width=6)
bd.ellipse((130, 1675, 950, 1845), outline=(240, 200, 90, 255), width=8)

# window (left top): morning sky, snowy roofs
WX0, WY0, WX1, WY1 = 70, 860, 430, 1300
win = Image.new('RGBA', (WX1 - WX0, WY1 - WY0))
wd = ImageDraw.Draw(win)
for y in range(win.height):
    k = y / win.height
    wd.line((0, y, win.width, y), fill=(int(140 + 100 * k), int(200 + 40 * k), 255, 255))
wd.ellipse((210, 40, 300, 130), fill=(255, 236, 150, 255))
wd.polygon([(0, 330), (120, 250), (240, 330)], fill=(120, 80, 160, 255))
wd.polygon([(170, 360), (290, 270), (400, 360)], fill=(80, 110, 170, 255))
wd.rectangle((0, 330, win.width, win.height), fill=(240, 248, 255, 255))
wd.polygon([(0, 330), (120, 250), (240, 330), (225, 340), (120, 268), (15, 340)], fill=(255, 255, 255, 255))


def window_layer(t):
    w = win.copy()
    d = ImageDraw.Draw(w, 'RGBA')
    for (x, y, r, sp) in flakes:
        yy = (y * w.height + t * sp) % w.height
        xx = x * w.width + 8 * math.sin(t * 1.3 + y * 9)
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 255, 255, 230))
    fw = Image.new('RGBA', (w.width + 60, w.height + 60), (0, 0, 0, 0))
    f = ImageDraw.Draw(fw)
    f.rectangle((0, 0, fw.width - 1, fw.height - 1), fill=(250, 238, 214, 255), outline=INK, width=6)
    fw.alpha_composite(w, (30, 30))
    f.rectangle((30, 30, 30 + w.width, 30 + w.height), outline=INK, width=5)
    f.rectangle((fw.width // 2 - 9, 30, fw.width // 2 + 9, 30 + w.height), fill=(250, 238, 214, 255), outline=INK, width=4)
    f.rectangle((30, fw.height // 2 - 9, 30 + w.width, fw.height // 2 + 9), fill=(250, 238, 214, 255), outline=INK, width=4)
    # wreath of holly on the sill
    f.rounded_rectangle((-6 + 0, fw.height - 26, fw.width + 6, fw.height + 6), 8, fill=(250, 238, 214, 255), outline=INK, width=5)
    return fw


# fireplace (right)
FX0, FY0 = 640, 1040
fp = Image.new('RGBA', (400, 470), (0, 0, 0, 0))
fd = ImageDraw.Draw(fp)
fd.rectangle((0, 40, 399, 469), fill=(196, 74, 60, 255), outline=INK, width=6)
for y in range(70, 470, 40):
    o = 0 if (y // 40) % 2 else 40
    for x in range(-40 + o, 400, 80):
        fd.rectangle((x + 4, y, x + 76, y + 36), outline=(150, 50, 44, 255), width=3)
fd.rounded_rectangle((-0, 0, 399, 60), 10, fill=(250, 238, 214, 255), outline=INK, width=6)
fd.rounded_rectangle((90, 200, 310, 469), 100, fill=(40, 22, 30, 255), outline=INK, width=6)
fd.rectangle((92, 400, 308, 469), fill=(40, 22, 30, 255))
fd.line((90, 469, 310, 469), fill=INK, width=6)


def fire_layer(t):
    f = Image.new('RGBA', (220, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(f)
    d.rounded_rectangle((20, 160, 200, 190), 12, fill=(120, 70, 36, 255), outline=INK, width=4)
    for j, (cx, col, hh) in enumerate([(70, (255, 120, 40), 120), (150, (255, 120, 40), 110), (110, (255, 170, 40), 150),
                                       (110, (255, 228, 110), 90)]):
        h2 = hh * (1 + 0.12 * math.sin(t * 9 + j * 1.7))
        wv = 8 * math.sin(t * 7 + j)
        d.polygon([(cx - 38, 165), (cx + wv, 165 - h2), (cx + 38, 165)], fill=col + (255,))
    return f


def stocking(col):
    s = Image.new('RGBA', (110, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    d.polygon([(25, 30), (75, 30), (75, 115), (100, 135), (90, 165), (40, 160), (25, 130)], fill=col, outline=INK)
    d.line([(25, 30), (75, 30), (75, 115), (100, 135), (90, 165), (40, 160), (25, 130), (25, 30)], fill=INK, width=5)
    d.rounded_rectangle((15, 5, 85, 40), 10, fill=(255, 255, 255, 255), outline=INK, width=5)
    return s


stockings = [stocking((60, 140, 220, 255)), stocking((60, 170, 80, 255)), stocking((240, 200, 40, 255))]


def tv_layer(t, title, sub, lt):
    tv = Image.new('RGBA', (900, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(tv)
    d.rounded_rectangle((0, 0, 899, 539), 40, fill=(34, 34, 48, 255), outline=INK, width=8)
    scr = Image.new('RGBA', (820, 460))
    s = ImageDraw.Draw(scr)
    for y in range(460):
        k = y / 460
        s.line((0, y, 820, y), fill=(int(40 + 30 * k), int(150 + 50 * k), int(230 - 30 * k), 255))
    # rays
    cx, cy = 410, 230
    for a in range(0, 360, 20):
        ang = math.radians(a + t * 25)
        s.polygon([(cx, cy), (cx + 900 * math.cos(ang), cy + 900 * math.sin(ang)),
                   (cx + 900 * math.cos(ang + 0.17), cy + 900 * math.sin(ang + 0.17))], fill=(255, 255, 255, 34))
    for (x, y, ph) in sparks:
        a = int(160 + 90 * math.sin(t * 4 + ph))
        sx, sy = x * 820, y * 460
        s.polygon(star_pts(sx, sy, 14, 6), fill=(255, 240, 150, a))
    sc = pop(lt / 0.5) if lt < 0.5 else 1
    txt = Image.new('RGBA', (820, 460), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)
    text_outlined(td, (410, 175), title, font(F_LUCKY, 96), (255, 214, 0), outline=INK, ow=7, spacing=4)
    text_outlined(td, (410, 375), sub, font(F_FRED7, 42), (255, 255, 255), outline=INK, ow=5, spacing=4)
    if sc < 1:
        tw = max(1, int(820 * sc)); th = max(1, int(460 * sc))
        txt2 = txt.resize((tw, th), Image.LANCZOS)
        txt = Image.new('RGBA', (820, 460), (0, 0, 0, 0)); txt.alpha_composite(txt2, ((820 - tw) // 2, (460 - th) // 2))
    scr.alpha_composite(txt)
    tv.alpha_composite(scr, (40, 40))
    d.rounded_rectangle((40, 40, 860, 500), 18, outline=INK, width=5)
    d.ellipse((430, 510, 470, 530), fill=(255, 80, 80, 255) if int(t * 2) % 2 else (140, 40, 40, 255))
    return tv


def play_badge(t):
    b = Image.new('RGBA', (190, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.ellipse((5, 5, 185, 185), fill=(230, 40, 50, 255), outline=INK, width=7)
    d.polygon([(72, 52), (72, 138), (142, 95)], fill=(255, 255, 255, 255), outline=INK)
    d.line([(72, 52), (72, 138), (142, 95), (72, 52)], fill=INK, width=5)
    return b


pb = play_badge(0)
SCENES = [(0, 5.0, 'SATURDAY\nCARTOON TIME!', 'Cozy up with the Squad', 'GOOD MORNING, HEROES!'),
          (5.0, 10.4, 'FULL EPISODES\nARE WAITING!', 'Snowy-day adventures\nfor the whole family', 'GRAB A BLANKET!'),
          (10.4, 15.6, 'WATCH ON\nYOUTUBE', 'Full Episodes playlist\nyoutube.com/@BoomSquadBuddies', 'PRESS PLAY!')]

PREVIEW = os.environ.get("PREVIEW")
for i in ([int(x) for x in PREVIEW.split(",")] if PREVIEW else range(N)):
    t = i / FPS
    bg = base.copy()
    d = ImageDraw.Draw(bg, 'RGBA')
    bg.alpha_composite(window_layer(t), (WX0 - 30, WY0 - 30))
    bg.alpha_composite(fp, (FX0, FY0))
    bg.alpha_composite(fire_layer(t), (FX0 + 90, FY0 + 270))
    for j, s in enumerate(stockings):
        sw = 4 * math.sin(t * 2 + j)
        r = s.rotate(sw, resample=Image.BICUBIC, center=(50, 10))
        bg.alpha_composite(r, (FX0 + 20 + j * 125, FY0 + 40))
    # garland over the fireplace mantel
    for k in range(9):
        x = FX0 + 10 + k * 47
        y = FY0 + 6 + int(10 * math.sin(k * 0.8))
        d.ellipse((x - 20, y - 14, x + 20, y + 14), fill=(40, 130, 70, 255), outline=INK, width=3)
        if k % 2 == 0:
            on = (k + int(t * 4)) % 4 == 0
            d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(255, 230, 90) if on else (230, 50, 60), outline=INK, width=2)
    for (s0, s1, title, sub, top) in SCENES:
        if s0 <= t < s1:
            break
    lt = t - s0
    # top banner ribbon
    tk = pop(lt / 0.45) if lt < 0.45 else 1
    rib = Image.new('RGBA', (980, 150), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rib)
    rd.polygon([(0, 30), (60, 75), (0, 120), (110, 120), (110, 30)], fill=(30, 120, 90, 255), outline=INK)
    rd.polygon([(980, 30), (920, 75), (980, 120), (870, 120), (870, 30)], fill=(30, 120, 90, 255), outline=INK)
    rd.rounded_rectangle((70, 10, 910, 140), 24, fill=(214, 40, 56, 255), outline=INK, width=7)
    f = font(F_LUCKY, 76 if len(top) < 18 else 64)
    text_outlined(rd, (490, 80), top, f, (255, 255, 255), outline=INK, ow=6)
    if tk < 1:
        rw = max(1, int(980 * tk)); rh = max(1, int(150 * tk))
        rib = rib.resize((rw, rh), Image.LANCZOS)
    bg.alpha_composite(rib, ((W - rib.width) // 2, 70 + (150 - rib.height) // 2))
    tv = tv_layer(t, title, sub, lt)
    bg.alpha_composite(tv, ((W - tv.width) // 2, 250 + int(4 * math.sin(t * 3))))
    # Blast Captain: pose swaps every 2 beats, small squash on each beat
    at = t
    beat_i = int(max(0, at - PHASE) / BEAT)
    bphase = (max(0, at - PHASE) % BEAT) / BEAT
    pose = poses[[0, 1, 3, 2][(beat_i // 2) % 4]]
    k = ease((t - 0.4) / 0.7)
    sq = 1 - 0.035 * math.exp(-bphase * 6)
    pw, ph = int(pose.width * (2 - sq)), int(pose.height * sq)
    p2 = pose.convert('RGBa').resize((pw, ph), Image.LANCZOS).convert('RGBA')
    bx = int(-pw + (pw + 30) * k)
    by = 1800 - ph - int(14 * math.sin(bphase * math.pi))
    if k > 0:
        paste_shadowed(bg, p2, (bx, by), offset=(8, 10), blur=10, alpha=90)
    # play badge pulses in the last scene, bottom right
    if t >= 10.4:
        pk = pop((t - 10.6) / 0.5)
        if pk > 0:
            s = pk * (1 + 0.06 * math.sin(t * 8))
            b = pb.resize((max(1, int(190 * s)), max(1, int(190 * s))), Image.LANCZOS)
            bg.alpha_composite(b, (845 - b.width // 2, 1650 - b.height // 2))
    bg.alpha_composite(lg, (W - lg.width - 40, 860))
    if t < 0.25 or t > DUR - 0.5:
        a = t / 0.25 if t < 0.25 else (DUR - t) / 0.5
        bg.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (1 - max(0, min(1, a)))))))
    bg.convert('RGB').save(f'{fr}/{i:04d}.png')

if PREVIEW: raise SystemExit
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{fr}/%04d.png',
                '-ss', str(AUD0), '-t', str(DUR), '-i', '/home/claude/boomsquadsocialmedia/music/christmas-classics-vol-1/05-Jingle-Bells.mp3',
                '-filter_complex', f'[1:a]afade=t=in:d=0.3,afade=t=out:st={DUR-1.4}:d=1.4,loudnorm=I=-14:TP=-1.5:LRA=11[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-shortest', '-movflags', '+faststart',
                'out/2027-01-02-saturday-cartoon-blastcaptain.mp4'], check=True)
print('ok')
