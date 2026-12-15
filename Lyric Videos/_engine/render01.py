#!/usr/bin/env python3
import sys, json, math, subprocess
import numpy as np
sys.path.insert(0, "/tmp/claude-0/lv")
from engine import *

LY = json.load(open(REPO + "/music/album-power-power-up/lyrics/01-Power-Power-Up.json"))
BEATS = np.load("/tmp/claude-0/tr/beats01.npy")
SONG_END = 190.03

PAL = [  # (start, name, pal, style)
    (0.0, 'intro', ((40, 110, 230), (16, 30, 110), (90, 170, 255)), 'rays'),
    (12.4, 'inter', ((0, 170, 200), (10, 60, 120), (120, 230, 255)), 'dots'),
    (23.4, 'v1', ((70, 170, 255), (20, 70, 190), (170, 220, 255)), 'dots'),
    (44.6, 'c1', ((255, 170, 30), (230, 70, 20), (255, 230, 90)), 'rays'),
    (69.8, 'v2', ((150, 60, 220), (50, 15, 110), (230, 110, 255)), 'dots'),
    (90.8, 'roll', ((40, 200, 90), (10, 100, 70), (160, 255, 120)), 'rays'),
    (104.6, 'brk', ((0, 190, 180), (10, 70, 110), (120, 255, 230)), 'rays'),
    (117.2, 'c2', ((255, 90, 170), (150, 20, 110), (255, 190, 90)), 'rays'),
    (143.2, 'c3', ((60, 200, 255), (20, 60, 200), (255, 230, 90)), 'rays'),
    (167.0, 'out', ((40, 110, 230), (16, 30, 110), (255, 214, 31)), 'rays'),
]

D = lambda c, n=4: [f"dance-{c}-bsb-{i}.png" for i in range(n)]
DANCE = dict(blastcaptain=D('blastcaptain'), baboom=D('baboom'), buster=D('buster'), gavel=D('gavel'),
             ratchet=D('ratchet'), scout=D('scout'), bebot=["dance-bebot-bsb-0.png", "dance-bebot-bsb-2.png"])
WEAP = dict(buster=["sp-buster-bsb-1.png"], baboom=["sp-baboom-bsb-1.png"], scout=["dance-scout-bsb-2.png"],
            gavel=["sp-gavel-bsb-1.png"], ratchet=["sp-ratchet-bsb-2.png"])
AIR = lambda c: [f"air-{c}-bsb-0.png"]

# sprite events: (t_in, t_out, char, frames, slot, mode) mode: dance|fly|still
EV = [
    (1.0, 12.3, 'blastcaptain', DANCE['blastcaptain'], 'L', 'dance'),
    (1.4, 12.3, 'bebot', DANCE['bebot'], 'R', 'dance'),
    (23.5, 36.9, 'buster', DANCE['buster'], 'L', 'dance'),
    (27.2, 36.9, 'scout', DANCE['scout'], 'R', 'dance'),
    (37.0, 44.5, 'baboom', DANCE['baboom'], 'L', 'dance'),
    (37.4, 44.5, 'gavel', DANCE['gavel'], 'R', 'dance'),
    (44.7, 54.9, 'blastcaptain', DANCE['blastcaptain'], 'L', 'dance'),
    (44.8, 54.9, 'bebot', DANCE['bebot'], 'R', 'dance'),
    (54.95, 57.3, 'blastcaptain', AIR('blastcaptain'), 'L', 'fly'),
    (55.05, 57.3, 'buster', AIR('buster'), 'R', 'fly'),
    (57.35, 69.6, 'blastcaptain', DANCE['blastcaptain'], 'L', 'dance'),
    (57.45, 69.6, 'bebot', DANCE['bebot'], 'R', 'dance'),
    (71.35, 77.6, 'vylex', ["taunt-vylex-bsb-1.png"], 'R', 'still'),
    (73.25, 77.6, 'nobots', ["base-nobots-bsb-0.png"], 'L', 'still'),
    (77.95, 90.7, 'blastcaptain', DANCE['blastcaptain'], 'L', 'dance'),
    (79.65, 90.7, 'bebot', DANCE['bebot'], 'R', 'dance'),
    (117.6, 127.1, 'baboom', DANCE['baboom'], 'L', 'dance'),
    (117.8, 127.1, 'gavel', DANCE['gavel'], 'R', 'dance'),
    (127.2, 129.7, 'scout', AIR('scout'), 'L', 'fly'),
    (127.3, 129.7, 'ratchet', AIR('ratchet'), 'R', 'fly'),
    (129.8, 142.9, 'baboom', DANCE['baboom'], 'L', 'dance'),
    (129.9, 142.9, 'gavel', DANCE['gavel'], 'R', 'dance'),
    (143.5, 153.2, 'scout', DANCE['scout'], 'L', 'dance'),
    (143.7, 153.2, 'ratchet', DANCE['ratchet'], 'R', 'dance'),
    (153.25, 155.6, 'blastcaptain', AIR('blastcaptain'), 'L', 'fly'),
    (153.35, 155.6, 'bebot', ["air-bebot-bsb-0.png"], 'R', 'fly'),
    (155.7, 166.8, 'scout', DANCE['scout'], 'L', 'dance'),
    (155.8, 166.8, 'ratchet', DANCE['ratchet'], 'R', 'dance'),
]
ORDER7 = ['blastcaptain', 'buster', 'baboom', 'scout', 'gavel', 'ratchet', 'bebot']
LINEUPS = [  # (t_in, t_out, [(slot_index, char, t_char_in, frames_before, switch_t)])
    (12.6, 23.3, [(i, c, 12.6 + i * 0.12, DANCE[c], None) for i, c in enumerate(ORDER7)]),
    (91.3, 116.9, [(1, 'buster', 91.38, WEAP['buster'], 97.9), (2, 'baboom', 92.82, WEAP['baboom'], 97.9),
                   (3, 'scout', 94.58, WEAP['scout'], 97.9), (4, 'gavel', 95.5, WEAP['gavel'], 97.9),
                   (5, 'ratchet', 96.3, WEAP['ratchet'], 97.9), (0, 'blastcaptain', 97.9, DANCE['blastcaptain'], None),
                   (6, 'bebot', 98.0, DANCE['bebot'], None)]),
    (167.2, 190.2, [(i, c, 167.2 + i * 0.12, DANCE[c], None) for i, c in enumerate(ORDER7)]),
]
BANNERS = [  # (t_in, t_out, text, size_key)
    (13.35, 23.2, "SING ALONG WITH THE BOOM SQUAD!", 'ban'),
    (105.45, 116.9, "DANCE BREAK!", 'big'),
]

LAYOUT = {
    'wide': dict(W=1920, H=1080, ly_cy=400, ly_size=118, ly_maxw=1460, next_gap=150,
                 L=(250, 1065, 470), R=(1670, 1065, 470), row=(170, 1750, 1068, 360),
                 logo=(140, 70, 200), ban_cy=300, ban=96, big=190, ban_maxw=1500),
    'tall': dict(W=1080, H=1920, ly_cy=700, ly_size=96, ly_maxw=940, next_gap=128,
                 L=(270, 1600, 470), R=(810, 1600, 470), row=(128, 952, 1600, 330),
                 logo=(540, 255, 300), ban_cy=470, ban=84, big=150, ban_maxw=940),
}

def section_at(t):
    cur = PAL[0]
    for p in PAL:
        if t >= p[0]: cur = p
    return cur

def draw_bg(cv, t, pulse):
    s = section_at(t)
    img = cv.background(s[2], t, s[3], pulse)
    # crossfade from previous section
    idx = PAL.index(s)
    if idx > 0 and t - s[0] < 0.35:
        p = PAL[idx - 1]
        prev = cv.background(p[2], t, p[3], pulse)
        a = (t - s[0]) / 0.35
        img = Image.blend(prev, img, a)
        img = Image.blend(img, Image.new("RGBA", img.size, (255, 255, 255, 255)), 0.45 * math.sin(math.pi * a))
    return img

def sprite_frame(frames, bi):
    return frames[(bi // 2) % len(frames)]

def draw_sprite(fr, L, c, frames, slotpos, t, t_in, t_out, mode, pulse, bi, base_h):
    if t < t_in or t >= t_out: return
    h = int(base_h * HSCALE.get(c, 0.86))
    fn = sprite_frame(frames, bi)
    im = sprite(fn, h)
    pin = ease_back((t - t_in) / 0.32)
    pout = min(1.0, (t_out - t) / 0.22)
    sc = max(0.01, pin * pout)
    cx, by = slotpos
    if mode == 'dance':
        by -= h * 0.035 * pulse
        sx = 1 + 0.03 * pulse; sy = 1 - 0.03 * pulse
    elif mode == 'fly':
        by -= h * (0.22 + 0.05 * math.sin(t * 6)); sx = sy = 1
    else:
        by -= h * 0.015 * math.sin(t * 3); sx = sy = 1
    if sc != 1 or sx != 1:
        im = im.resize((max(1, int(im.width * sc * sx)), max(1, int(im.height * sc * sy))), Image.BILINEAR)
    paste_bottom(fr, im, cx, by)

def end_card(cv, LYT, t, mode):
    W, H = LYT['W'], LYT['H']
    pulse, bi, _ = beat_info(t, BEATS) if t < SONG_END else (0, int(t * 2.4), 0)
    fr = cv.background(((40, 110, 230), (16, 30, 110), (255, 214, 31)), t, 'rays', 0)
    e = t - END_T0
    # album-art style card
    cs = 560 if mode == 'wide' else 600
    card = album_card(cs)
    pin = ease_back(e / 0.45)
    c2 = card.resize((max(1, int(cs * pin)), max(1, int(cs * pin))), Image.BILINEAR)
    if mode == 'wide':
        paste_c(fr, c2, 520, 560)
        tx = 1330; y0 = 250
        items = [("STREAM", 92, WHITE, 0.15), ("POWER POWER UP", 104, YEL, 0.3), ("EVERYWHERE!", 104, WHITE, 0.45),
                 ("SPOTIFY  |  APPLE MUSIC  |  AMAZON MUSIC", 40, WHITE, 0.6), ("JOIN THE SQUAD!", 92, YEL, 0.85),
                 ("theboomsquad.com/start", 50, WHITE, 1.0)]
        ys = [250, 370, 490, 600, 740, 850]
        for (s, sz, col, d), y in zip(items, ys):
            p = ease_back((e - d) / 0.3)
            if p <= 0.01: continue
            im = text_img(s, sz, col, fname="LuckiestGuy.ttf" if sz > 45 else "Fredoka700.ttf")
            im = im.resize((max(1, int(im.width * p)), max(1, int(im.height * p))), Image.BILINEAR)
            paste_c(fr, im, tx, y)
    else:
        paste_c(fr, c2, 540, 760)
        items = [("STREAM POWER POWER UP", 72, YEL, 0.15), ("EVERYWHERE!", 96, WHITE, 0.3),
                 ("SPOTIFY | APPLE MUSIC | AMAZON", 40, WHITE, 0.45), ("JOIN THE SQUAD!", 88, YEL, 0.7),
                 ("theboomsquad.com/start", 46, WHITE, 0.85)]
        ys = [250, 360, 1120, 1250, 1350]
        for (s, sz, col, d), y in zip(items, ys):
            p = ease_back((e - d) / 0.3)
            if p <= 0.01: continue
            im = text_img(s, sz, col, fname="LuckiestGuy.ttf" if sz > 45 else "Fredoka700.ttf")
            im = im.resize((max(1, int(im.width * p)), max(1, int(im.height * p))), Image.BILINEAR)
            paste_c(fr, im, 540, y)
    return fr

@functools.lru_cache(None)
def album_card(cs):
    # bright square "album art style" card (original design, Boom Squad assets only)
    sub = Canvas(cs, cs)
    im = sub.background(((255, 170, 30), (230, 60, 20), (255, 230, 90)), 1.3, 'rays', 0)
    d = ImageDraw.Draw(im)
    lg = logo(int(cs * 0.62)); paste_c(im, lg, cs / 2, cs * 0.2)
    bc = sprite("dance-blastcaptain-bsb-0.png", int(cs * 0.50)); paste_bottom(im, bc, cs * 0.5, cs * 0.97)
    bb = sprite("dance-bebot-bsb-0.png", int(cs * 0.36)); paste_bottom(im, bb, cs * 0.8, cs * 0.97)
    sc = sprite("dance-scout-bsb-0.png", int(cs * 0.40)); paste_bottom(im, sc, cs * 0.2, cs * 0.97)
    t1 = text_img("POWER POWER UP", int(cs * 0.11), YEL); paste_c(im, t1, cs / 2, cs * 0.44)
    # rounded border
    m = Image.new("L", (cs, cs), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cs - 1, cs - 1), radius=cs // 14, fill=255)
    out = Image.new("RGBA", (cs + 24, cs + 24), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, cs + 23, cs + 23), radius=cs // 13, fill=(255, 255, 255, 255))
    im.putalpha(m); out.alpha_composite(im, (12, 12))
    return out

def render_frame(cv, LYT, mode, t, lyr, hook=None, hook_until=0, ft=None):
    if t >= END_T0:
        return end_card(cv, LYT, t, mode)
    W, H = LYT['W'], LYT['H']
    pulse, bi, _ = beat_info(t, BEATS)
    fr = draw_bg(cv, t, pulse)
    # title card
    if t < 8.75:
        e = t
        p = ease_back(e / 0.5); po = min(1, (8.75 - t) / 0.3)
        lw = 900 if mode == 'wide' else 820
        lg = logo(lw)
        s = max(0.01, p * po * (1 + 0.03 * pulse))
        im = lg.resize((int(lg.width * s), int(lg.height * s)), Image.BILINEAR)
        paste_c(fr, im, W / 2, 330 if mode == 'wide' else 560)
        p2 = ease_back((e - 0.6) / 0.4) * po
        if p2 > 0.01:
            ti = text_img("POWER POWER UP!", 128 if mode == 'wide' else 118, YEL)
            s = p2 * (1 + 0.05 * pulse)
            ti = ti.resize((int(ti.width * s), int(ti.height * s)), Image.BILINEAR)
            paste_c(fr, ti, W / 2, 690 if mode == 'wide' else 940)
        p3 = ease_back((e - 1.1) / 0.4) * po
        if p3 > 0.01:
            ti = text_img("LYRIC VIDEO  |  SING ALONG!", 56, WHITE, fname="Fredoka700.ttf")
            ti = ti.resize((max(1, int(ti.width * p3)), max(1, int(ti.height * p3))), Image.BILINEAR)
            paste_c(fr, ti, W / 2, 810 if mode == 'wide' else 1060)
    else:
        lg = logo(LYT['logo'][2]); paste_c(fr, lg, LYT['logo'][0], LYT['logo'][1], alpha=0.95)
    # banners
    for a, b, txt, key in BANNERS:
        if a <= t < b:
            p = ease_back((t - a) / 0.4) * min(1, (b - t) / 0.25)
            size = LYT[key]
            words = txt.split()
            rows = wrap_words(words, size, LYT['ban_maxw'])
            for ri, row in enumerate(rows):
                s = " ".join(words[k] for k in row)
                im = text_img(s, size, YEL if key == 'big' else WHITE)
                sc = max(0.01, p * (1 + (0.07 if key == 'big' else 0.02) * pulse))
                im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
                paste_c(fr, im, W / 2, LYT['ban_cy'] + (ri - (len(rows) - 1) / 2) * size * 1.1)
    # lineups
    x0, x1, rb, rh = LYT['row']
    for a, b, members in LINEUPS:
        if not (a <= t < b): continue
        n = 7
        for slot, c, tin, frames, sw in members:
            if mode == 'tall' and a == 91.3:
                tin = max(tin, 97.9 + slot * 0.06)
            cx = x0 + (x1 - x0) * slot / (n - 1)
            fr_list = frames if (sw is None or t < sw) else DANCE[c]
            md = 'dance' if fr_list is DANCE.get(c) else 'still'
            draw_sprite(fr, LYT, c, fr_list, (cx, rb), t, tin, b, md, pulse, bi + slot, rh)
    if mode == 'tall':
        SPOT = [(91.3, 92.8, 'buster'), (92.8, 94.55, 'baboom'), (94.55, 95.48, 'scout'), (95.48, 96.28, 'gavel'), (96.28, 97.85, 'ratchet')]
        for a, b, c in SPOT:
            draw_sprite(fr, LYT, c, WEAP[c], (W / 2, 1610), t, a, b, 'still', pulse, bi, 600)
    for a, b, c, frames, slot, md in EV:
        cx, by, bh = LYT[slot]
        draw_sprite(fr, LYT, c, frames, (cx, by), t, a, b, md, pulse, bi, bh)
    # lyrics
    lyr.draw(fr, t, pulse)
    if hook and ft is not None and ft < hook_until:
        p = min(1, (hook_until - ft) / 0.25)
        im = text_img(hook, 92, YEL)
        im = im.resize((max(1, int(im.width * p)), max(1, int(im.height * p))), Image.BILINEAR)
        paste_c(fr, im, W / 2, 430)
    return fr

END_T0 = SONG_END

def main():
    mode = sys.argv[1]          # wide | tall
    t0 = float(sys.argv[2]); t1 = float(sys.argv[3])   # song time window
    end_len = float(sys.argv[4])  # end card seconds after t1
    f_from = int(sys.argv[5]); f_to = int(sys.argv[6]); out = sys.argv[7]
    hook = sys.argv[8] if len(sys.argv) > 8 else None
    global END_T0
    END_T0 = t1
    LYT = LAYOUT[mode]
    cv = Canvas(LYT['W'], LYT['H'])
    lyr = LyricRenderer([l for l in json.loads(json.dumps(LY['lines'])) if l['start'] >= t0 - 0.05], LYT['ly_size'], LYT['ly_maxw'], LYT['ly_cy'], LYT['next_gap'])
    lyr.frame_w = LYT['W']
    total = int(round((t1 - t0 + end_len) * FPS))
    f_to = min(f_to, total)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LYT['W']}x{LYT['H']}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", out],
                          stdin=subprocess.PIPE)
    for f in range(f_from, f_to):
        ft = f / FPS
        t = t0 + ft
        fr = render_frame(cv, LYT, mode, t, lyr, hook=hook, hook_until=2.6, ft=ft)
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    main()
