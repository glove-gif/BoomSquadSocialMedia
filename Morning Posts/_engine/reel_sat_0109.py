# Sat Jan 9 2027: "Saturday cartoon time" reel, BeBot talking (ElevenLabs BeBot v2 voice, 5 lines with speech bubbles)
# NEW layout (first non-Christmas Saturday): sunny breakfast kitchen - butter-yellow wall with white polka dots and
# soft sun rays, mint subway-tile backsplash, white counter on teal cabinets, cereal bowl + juice, big tablet on a
# shelf playing the "episodes" screen. Music: hero-bounce-instrumental (instrumental list), ducked under the voice.
# Poses: dance-bebot-bsb frame 0 (fists) and 3 (thumbs up) only; frames 1 and 2 skipped (open hands, finger count risk).
# No 10:00 AM episode on Jan 9, so it points to the Full Episodes playlist.
from lib import *
import subprocess, os, shutil, sys, json
sys.path.insert(0, '/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools')
from speech_bubble import Bubble, draw_bubble, grade

W, H, FPS = 1080, 1920, 30
LEAD, GAP = 0.6, 0.9
# voice segments (src start, src end, text) from ElevenLabs word timings
SEGS = [(0.0, 4.30, "Beep boop! Good morning, heroes! It's Saturday cartoon time!"),
        (4.30, 7.60, "Grab your cereal and your comfiest blanket. Beep!"),
        (7.60, 11.00, "Full Boom Squad episodes are waiting for you on YouTube!"),
        (11.00, 14.18, "Look for the Full Episodes playlist at Boom Squad Buddies."),
        (14.18, 16.52, "[laughs] Press play! Boop!"),
        (16.52, 20.61, "Have a happy Saturday, heroes! God loves you! Beep boop!")]
starts = []
t0 = LEAD
for (a, b, _) in SEGS:
    starts.append(t0); t0 += (b - a) + GAP
DUR = round(t0 - GAP + 1.4, 2)
N = int(FPS * DUR)
BEAT, PHASE = 60 / 114.84, 0.01
fr = 'frames_sat0109'
shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
INK = (20, 20, 40)

PH = 760
poses = [fit(Image.open(f'sp/bb{i}.png').convert('RGBA'), h=PH) for i in (0, 3)]
MOUTH = [(0.78, 0.47), (0.88, 0.48)]  # tail target = just outside the face edge at mouth height (tail never crosses the face)
lg = logo(270)
rnd = random.Random(9)
sparks = [(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 6.28)) for _ in range(16)]


def ease(t):
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3


def pop(t):
    t = max(0, min(1, t))
    return 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2 if t > 0 else 0


# ---------- static kitchen ----------
COUNTER = 1330
base = Image.new('RGBA', (W, H), (255, 224, 120, 255))
bd = ImageDraw.Draw(base, 'RGBA')
for y in range(COUNTER):
    k = y / COUNTER
    bd.line((0, y, W, y), fill=(255, int(236 - 30 * k), int(150 - 50 * k), 255))
# soft sun rays from the top-left corner (full triangles, fade by alpha, no hard ends inside frame)
rays = Image.new('RGBA', (W, H), (0, 0, 0, 0))
rdw = ImageDraw.Draw(rays)
for a in range(-5, 95, 12):
    a1, a2 = math.radians(a), math.radians(a + 6)
    rdw.polygon([(-60, -60), (-60 + 3000 * math.cos(a1), -60 + 3000 * math.sin(a1)),
                 (-60 + 3000 * math.cos(a2), -60 + 3000 * math.sin(a2))], fill=(255, 255, 255, 46))
rays = rays.filter(ImageFilter.GaussianBlur(6))
base.alpha_composite(rays)
for y in range(40, COUNTER - 300, 110):  # polka dots
    for x in range(40 + (55 if (y // 110) % 2 else 0), W, 110):
        bd.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 255, 255, 150))
# mint subway-tile backsplash
BS = COUNTER - 300
bd.rectangle((0, BS, W, COUNTER), fill=(170, 232, 214, 255))
for j, y in enumerate(range(BS, COUNTER, 50)):
    bd.line((0, y, W, y), fill=(120, 196, 178, 255), width=3)
    off = 50 if j % 2 else 0
    for x in range(off, W, 100):
        bd.line((x, y, x, y + 50), fill=(120, 196, 178, 255), width=3)
bd.line((0, BS, W, BS), fill=INK, width=5)
# counter + teal cabinets + floor
bd.rectangle((0, COUNTER, W, COUNTER + 50), fill=(250, 250, 255, 255), outline=INK, width=6)
bd.rectangle((0, COUNTER + 50, W, 1700), fill=(36, 160, 170, 255), outline=INK, width=6)
for x in range(0, W, 270):
    bd.rounded_rectangle((x + 18, COUNTER + 80, x + 252, 1670), 14, outline=(20, 110, 120, 255), width=5)
    bd.rounded_rectangle((x + 120, COUNTER + 110, x + 150, COUNTER + 126), 6, fill=(255, 214, 0, 255), outline=INK, width=3)
for y in range(1700, H, 80):  # checker floor
    for x in range(0, W, 80):
        on = ((x // 80) + (y // 80)) % 2
        bd.rectangle((x, y, x + 80, y + 80), fill=(255, 255, 255, 255) if on else (255, 120, 120, 255))
bd.line((0, 1700, W, 1700), fill=INK, width=5)
# shelf for the tablet
bd.rounded_rectangle((150, 940, 1000, 975), 10, fill=(176, 104, 52, 255), outline=INK, width=6)
# cereal bowl + juice glass on the counter (right)
CX = 900
bd.ellipse((CX - 110, COUNTER - 70, CX + 110, COUNTER - 20), fill=(255, 220, 120, 255), outline=INK, width=4)
for k in range(9):
    ox = CX - 85 + k * 21; oy = COUNTER - 60 + (k % 3) * 8
    bd.ellipse((ox - 10, oy - 10, ox + 10, oy + 10), fill=(255, 170, 60, 255), outline=INK, width=3)
    bd.ellipse((ox - 3, oy - 3, ox + 3, oy + 3), fill=(255, 220, 120, 255))
bd.chord((CX - 115, COUNTER - 120, CX + 115, COUNTER + 30), 0, 180, fill=(230, 60, 80, 255), outline=INK, width=6)
bd.line((CX + 60, COUNTER - 140, CX + 30, COUNTER - 55), fill=(200, 200, 210, 255), width=12)
bd.line((CX + 60, COUNTER - 140, CX + 30, COUNTER - 55), fill=INK, width=3)
GX = 720
bd.polygon([(GX - 45, COUNTER - 170), (GX + 45, COUNTER - 170), (GX + 36, COUNTER), (GX - 36, COUNTER)], fill=(230, 240, 255, 255))
bd.polygon([(GX - 41, COUNTER - 130), (GX + 41, COUNTER - 130), (GX + 35, COUNTER - 4), (GX - 35, COUNTER - 4)], fill=(255, 160, 40, 255))
bd.line([(GX - 45, COUNTER - 170), (GX - 36, COUNTER), (GX + 36, COUNTER), (GX + 45, COUNTER - 170)], fill=INK, width=5)
bd.line((GX - 45, COUNTER - 170, GX + 45, COUNTER - 170), fill=INK, width=4)

LOGO_XY = (W - lg.width - 40, 1450)

SCREENS = ['SATURDAY\nCARTOON TIME!', 'BOWL + BLANKET\n= READY!', 'FULL\nEPISODES', 'WATCH ON\nYOUTUBE', 'WATCH ON\nYOUTUBE', 'HAPPY\nSATURDAY!']
SUBS = ['Boom Squad mornings', 'Cozy up, heroes', 'on YouTube', 'Full Episodes playlist\nyoutube.com/@BoomSquadBuddies', 'Full Episodes playlist\nyoutube.com/@BoomSquadBuddies', 'God loves you!']


def tablet(t, idx, lt):
    tb = Image.new('RGBA', (820, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(tb)
    d.rounded_rectangle((0, 0, 819, 539), 48, fill=(246, 246, 252, 255), outline=INK, width=8)
    scr = Image.new('RGBA', (720, 450))
    s = ImageDraw.Draw(scr, 'RGBA')
    for y in range(450):
        k = y / 450
        s.line((0, y, 720, y), fill=(int(255 - 20 * k), int(110 + 30 * k), int(140 + 60 * k), 255))
    for i2 in range(0, 720 + 450, 60):  # moving diagonal stripes
        x = i2 - (t * 40) % 60
        s.polygon([(x, 0), (x + 28, 0), (x + 28 - 450, 450), (x - 450, 450)], fill=(255, 255, 255, 28))
    for (x, y, ph) in sparks:
        a = int(150 + 100 * math.sin(t * 4 + ph))
        s.polygon(star_pts(x * 720, y * 450, 13, 5), fill=(255, 245, 160, a))
    sc = pop(lt / 0.5) if lt < 0.5 else 1
    txt = Image.new('RGBA', (720, 450), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)
    text_outlined(td, (360, 170), SCREENS[idx], font(F_LUCKY, 92 if idx != 1 else 80), (255, 230, 0), outline=INK, ow=7, spacing=4)
    text_outlined(td, (360, 370), SUBS[idx], font(F_FRED7, 38), (255, 255, 255), outline=INK, ow=5, spacing=4)
    if sc < 1:
        tw = max(1, int(720 * sc)); th = max(1, int(450 * sc))
        t2 = txt.resize((tw, th), Image.LANCZOS)
        txt = Image.new('RGBA', (720, 450), (0, 0, 0, 0)); txt.alpha_composite(t2, ((720 - tw) // 2, (450 - th) // 2))
    scr.alpha_composite(txt)
    tb.alpha_composite(scr, (50, 45))
    d.rounded_rectangle((50, 45, 770, 495), 14, outline=INK, width=5)
    d.ellipse((400, 510, 420, 530), fill=(60, 60, 80, 255))
    return tb


def play_badge():
    b = Image.new('RGBA', (170, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.ellipse((5, 5, 165, 165), fill=(230, 40, 50, 255), outline=INK, width=7)
    d.polygon([(66, 46), (66, 124), (128, 85)], fill=(255, 255, 255, 255))
    d.line([(66, 46), (66, 124), (128, 85), (66, 46)], fill=INK, width=5)
    return b


pb = play_badge()
TB_XY = (170, 385)
geos = []
PREVIEW = os.environ.get("PREVIEW")
for i in ([int(x) for x in PREVIEW.split(",")] if PREVIEW else range(N)):
    t = i / FPS
    bg = base.copy()
    idx = 0
    for k, st in enumerate(starts):
        if t >= st - 0.05: idx = k
    lt = t - (starts[idx] - 0.05) if t >= starts[0] else t
    # header ribbon
    hk = pop(t / 0.45) if t < 0.45 else 1
    rib = Image.new('RGBA', (960, 140), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rib)
    rd.polygon([(0, 28), (55, 70), (0, 112), (105, 112), (105, 28)], fill=(36, 160, 170, 255), outline=INK)
    rd.polygon([(960, 28), (905, 70), (960, 112), (855, 112), (855, 28)], fill=(36, 160, 170, 255), outline=INK)
    rd.rounded_rectangle((65, 8, 895, 132), 26, fill=(60, 120, 230, 255), outline=INK, width=7)
    text_outlined(rd, (480, 72), 'GOOD MORNING, HEROES!', font(F_LUCKY, 64), (255, 255, 255), outline=INK, ow=6)
    if hk < 1:
        rib = rib.resize((max(1, int(960 * hk)), max(1, int(140 * hk))), Image.LANCZOS)
    bg.alpha_composite(rib, ((W - rib.width) // 2, 232 + (140 - rib.height) // 2))
    tb = tablet(t, idx, lt if idx != 4 else 9)
    bg.alpha_composite(tb, (TB_XY[0], TB_XY[1] + int(4 * math.sin(t * 2.4))))
    if idx in (3, 4):
        pk = pop((t - starts[3] - 0.35) / 0.5)
        if pk > 0:
            s = pk * (1 + 0.05 * math.sin(t * 8))
            b = pb.resize((max(1, int(170 * s)), max(1, int(170 * s))), Image.LANCZOS)
            bg.alpha_composite(b, (TB_XY[0] + 770 - b.width // 2, TB_XY[1] + 60 - b.height // 2))
    bg.alpha_composite(lg, LOGO_XY)
    # BeBot: pose swaps every 2 beats, squash on each beat, slides in from the left
    beat_i = int(max(0, t - PHASE) / BEAT)
    bph = (max(0, t - PHASE) % BEAT) / BEAT
    pi = (beat_i // 2) % 2
    pose = poses[pi]
    sq = 1 - 0.035 * math.exp(-bph * 6)
    pw, ph = int(pose.width * (2 - sq)), int(pose.height * sq)
    p2 = pose.convert('RGBa').resize((pw, ph), Image.LANCZOS).convert('RGBA')
    k = ease((t - 0.15) / 0.6)
    bx = int(-pw + (pw + 50) * k)
    by = 1850 - ph - int(16 * math.sin(bph * math.pi))
    if k > 0:
        paste_shadowed(bg, p2, (bx, by), offset=(8, 10), blur=10, alpha=90)
    mouth = (bx + int(MOUTH[pi][0] * pw), by + int(MOUTH[pi][1] * ph))
    head = (bx, by, bx + int(pw * 0.84), by + int(ph * 0.52))
    # speech bubble for the current line
    if t >= starts[0] - 0.05 and t < DUR - 0.9:
        bt = t - (starts[idx] - 0.05)
        b = Bubble(SEGS[idx][2].replace('[laughs] ', 'Ha ha! '), mouth=mouth, prefer=(700, 1150), font=F_FRED7, font_size=44,
                   head=head, gap=14, avoid=[(TB_XY[0], TB_XY[1], TB_XY[0] + 820, TB_XY[1] + 560),
                                     (LOGO_XY[0], LOGO_XY[1], LOGO_XY[0] + lg.width, LOGO_XY[1] + lg.height)])
        g = draw_bubble(bg, b, t=bt)
        if abs(bt - 1.0) < 0.02:
            geos.append((idx, grade(g), g['warnings']))
    if t < 0.25 or t > DUR - 0.5:
        a = t / 0.25 if t < 0.25 else (DUR - t) / 0.5
        bg.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (1 - max(0, min(1, a)))))))
    bg.convert('RGB').save(f'{fr}/{i:04d}.png')

print('bubble grades', geos)
if PREVIEW: raise SystemExit
# ---------- audio: voice segments with gaps, instrumental ducked under ----------
filt = []
for j, (a, b, _) in enumerate(SEGS):
    filt.append(f'[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,adelay={int(starts[j]*1000)}|{int(starts[j]*1000)}[v{j}]')
filt.append(''.join(f'[v{j}]' for j in range(len(SEGS))) + f'amix=inputs={len(SEGS)}:normalize=0[vo]')
filt.append(f'[2:a]atrim=20:{20+DUR},asetpts=PTS-STARTPTS,volume=0.22,afade=t=in:d=0.4,afade=t=out:st={DUR-1.4}:d=1.4[mu]')
filt.append('[vo][mu]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-2:LRA=11,volume=1.2dB,alimiter=limit=0.79:level=false[a]')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{fr}/%04d.png',
                '-i', 'sp/bebot_vo.mp3', '-i', '/home/claude/boomsquadsocialmedia/music/instrumentals/hero-bounce-instrumental.mp3',
                '-filter_complex', ';'.join(filt), '-map', '0:v', '-map', '[a]', '-t', str(DUR),
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-movflags', '+faststart',
                'out/2027-01-09-saturday-cartoon-bebot.mp4'], check=True)
print('ok', DUR)
