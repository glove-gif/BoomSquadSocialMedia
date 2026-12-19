# Sat Dec 26 2026: "Saturday cartoon time" reel, Scout (dance-scout-bsb-0, sticker border stripped)
# Theme: snowy night "movie night" - deep blue, film-strip edges, popcorn bucket, marquee sign. Audio: Go Tell It on the Mountain chorus.
from lib import *
import subprocess, os, shutil

W, H, FPS, DUR = 1080, 1920, 30, 13.0
N = int(FPS * DUR)
fr = 'frames_sat2'
shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
INK = (20, 20, 40)
_sc = clean_sprite('sp/scout_dance.png', strip_border=True)
_a = np.array(_sc)
_w = ((_a[..., 3] > 40) & (_a[..., :3].min(2) > 200)).astype(np.uint8)
_n, _lab, _st, _c = cv2.connectedComponentsWithStats(_w, 4)
for _i in range(1, _n):  # enclosed white sticker-fill gap between arm and hair (shoe whites are low in the sprite)
    if _st[_i, 4] > 3000 and _c[_i][1] < 500:
        _m = cv2.dilate((_lab == _i).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (_a[..., :3].min(2) > 150)
        _a[..., 3][_m] = 0
scout = fit(Image.fromarray(_a), h=760)
lg = logo(460)
rnd = random.Random(7)
flakes = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 9), rnd.uniform(40, 110)) for _ in range(90)]


def ease(t):
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3


def pop(t):
    t = max(0, min(1, t))
    return 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2 if t > 0 else 0


base = Image.new('RGBA', (W, H))
bd = ImageDraw.Draw(base)
for y in range(H):
    k = y / H
    bd.line((0, y, W, y), fill=(int(14 + 30 * k), int(30 + 40 * k), int(90 + 70 * k), 255))
# snowy ground
bd.ellipse((-300, 1640, W + 300, 2300), fill=(235, 245, 255, 255))


def filmstrip(t):
    st = Image.new('RGBA', (90, H + 200), (25, 25, 30, 255))
    d = ImageDraw.Draw(st)
    for y in range(0, H + 200, 70):
        d.rounded_rectangle((25, y + 15, 65, y + 50), 8, fill=(240, 240, 250, 255))
    off = int(t * 120) % 70
    return st.crop((0, off, 90, off + H))


def marquee(text, sub, t, scale):
    m = Image.new('RGBA', (880, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((0, 0, 879, 519), 50, fill=(200, 30, 50, 255), outline=INK, width=10)
    d.rounded_rectangle((40, 40, 839, 479), 34, fill=(255, 248, 225, 255), outline=INK, width=6)
    # chasing bulbs
    pts = [(x, 20) for x in range(60, 840, 52)] + [(x, 500) for x in range(60, 840, 52)] + \
          [(20, y) for y in range(70, 460, 52)] + [(860, y) for y in range(70, 460, 52)]
    for i, (x, y) in enumerate(pts):
        on = (i + int(t * 8)) % 3 == 0
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(255, 230, 90) if on else (255, 250, 220), outline=INK, width=2)
    f = font(F_LUCKY, 92)
    d.multiline_text((440, 210), text, font=f, fill=(20, 60, 160), anchor='mm', align='center', spacing=6,
                     stroke_width=3, stroke_fill=INK)
    d.multiline_text((440, 395), sub, font=font(F_FRED7, 46), fill=(200, 30, 50), anchor='mm', align='center', spacing=4)
    if scale < 1:
        m = m.resize((max(1, int(880 * scale)), max(1, int(520 * scale))), Image.LANCZOS)
    return m


def popcorn():
    p = Image.new('RGBA', (300, 380), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    for (x, y, r) in [(80, 90, 48), (150, 70, 55), (220, 92, 48), (110, 40, 40), (190, 40, 40), (150, 120, 45)]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 225), outline=INK, width=5)
    d.polygon([(30, 130), (270, 130), (240, 370), (60, 370)], fill=(255, 255, 255), outline=INK)
    for i in range(4):
        x0 = 45 + i * 60
        d.polygon([(x0, 130), (x0 + 30, 130), (x0 + 22, 370), (x0 + 4, 370)], fill=(220, 35, 50))
    d.line([(30, 130), (60, 370), (240, 370), (270, 130), (30, 130)], fill=INK, width=7)
    return p


pc = popcorn()
SCENES = [(0, 4.3, 'SATURDAY\nCARTOON TIME!', 'Grab your popcorn!', 'MOVIE MORNING!'),
          (4.3, 9.0, 'FULL EPISODES\nARE WAITING!', 'Christmas adventures with the Squad', 'CUDDLE UP!'),
          (9.0, 13.0, 'WATCH ON\nYOUTUBE', 'Full Episodes playlist at\nyoutube.com/@BoomSquadBuddies', 'SEE YOU THERE!')]

for i in range(N):
    t = i / FPS
    bg = base.copy()
    d = ImageDraw.Draw(bg, 'RGBA')
    for (x, y, r, sp) in flakes:
        yy = (y + t * sp) % H
        xx = x + 12 * math.sin(t + y)
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 255, 255, 190))
    bg.alpha_composite(filmstrip(t), (0, 0))
    bg.alpha_composite(filmstrip(t + 0.3).transpose(Image.FLIP_TOP_BOTTOM), (W - 90, 0))
    for (s0, s1, title, sub, top) in SCENES:
        if s0 <= t < s1:
            break
    lt = t - s0
    text_outlined(d, (W // 2, 190), top, font(F_LUCKY, 112), (255, 214, 0), outline=INK, ow=9)
    m = marquee(title, sub, t, pop(lt / 0.55) if lt < 0.55 else 1)
    my = 330 + int(6 * math.sin(t * 5))
    bg.alpha_composite(m, ((W - m.width) // 2, my + (520 - m.height) // 2))
    # Scout dances in from left
    k = ease((t - 0.5) / 0.7)
    sx = int(-scout.width + (scout.width + 110) * k)
    sy = H - scout.height - 140 + int(-18 * abs(math.sin(t * math.pi * 2.0)))
    if k > 0:
        paste_shadowed(bg, scout, (sx, sy), offset=(8, 10), blur=10, alpha=90)
    # popcorn bucket bounces on the right
    pk = ease((t - 1.0) / 0.6)
    if pk > 0:
        py = H - pc.height - 150 + int(-10 * abs(math.sin(t * math.pi * 2.0 + 1)))
        paste_shadowed(bg, pc, (W - pc.width - 140, py + int((1 - pk) * 500)), offset=(6, 8), blur=8, alpha=90)
    bg.alpha_composite(lg, ((W - lg.width) // 2, 900))
    if t < 0.25 or t > DUR - 0.4:
        a = t / 0.25 if t < 0.25 else (DUR - t) / 0.4
        bg.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (1 - max(0, min(1, a)))))))
    bg.convert('RGB').save(f'{fr}/{i:04d}.png')

subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{fr}/%04d.png',
                '-ss', '36.6', '-t', str(DUR), '-i', '/home/claude/boomsquadsocialmedia/music/christmas-classics-vol-1/02-Go-Tell-It-on-the-Mountain.mp3',
                '-filter_complex', f'[1:a]afade=t=in:d=0.3,afade=t=out:st={DUR-1.2}:d=1.2,volume=0.9[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', 'out/2026-12-26-saturday-cartoon-scout.mp4'], check=True)
print('ok')
