"""Vertical 1080x1920 song reel for Christmas Classics (character duet angle).
python3 vreel.py KEY song_t0 song_t1 out.mp4  (uses REELS[KEY] config below)"""
import sys, os, math, json, random, subprocess, functools
import render as R
from PIL import Image, ImageDraw

R.W, R.H = 1080, 1920
W, H, FPS = R.W, R.H, R.FPS
_r = random.Random(7)
R.SNOW = [(_r.random() * W, _r.random() * H, _r.uniform(2, 6.5), _r.uniform(30, 90), _r.random() * 6.28) for _ in range(170)]
_s = random.Random(11)
R.STARS_BG = [(_s.random() * W, _s.random() * H * 0.7, _s.uniform(1.2, 3.2), _s.random() * 6.28) for i in range(140)]
R.scene_base.cache_clear(); R.wire_layer.cache_clear()

REELS = {
 "01": dict(t0=61.6, t1=95.0, song_end=91.5,
   hook=["HEROES TAKE TURNS!", "SING THE NEXT LINE"],
   scenes=[(0, "lights"), (73.4, "star"), (79.4, "lights")],
   singers=[(62.2, 65.1, ["buster", "scout"]), (65.1, 68.2, ["gavel"]), (68.2, 71.0, ["scout"]),
            (71.0, 73.5, ["ratchet"]), (73.5, 79.4, ["blastcaptain"]),
            (79.4, 91.6, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])]),
}
REELS["03"] = dict(t0=80.6, t1=110.6, song_end=106.6, countdown=True,
   hook=["KARAOKE TIME!", "SING THE CHORUS"],
   scenes=[(0, "lights"), (95.1, "star")],
   singers=[(84.1, 95.0, ["scout", "gavel"]), (95.1, 106.5, ["blastcaptain", "ratchet"])])
REELS["04"] = dict(t0=40.6, t1=73.6, song_end=69.3, guess=["HARK! THE HERALD", "ANGELS SING"],
   hook=["GUESS THE SONG!", "LISTEN CLOSE..."],
   scenes=[(0, "star"), (54.8, "lights"), (64.4, "star")],
   singers=[(45.0, 54.6, ["buster", "scout"]), (54.8, 64.0, ["gavel", "ratchet"]),
            (64.6, 69.3, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])
REELS["05"] = dict(t0=50.6, t1=75.6, song_end=71.6,
   hook=["HAND-MOTIONS CHALLENGE!", "DO THE MOVES WITH US!"], hook_y=420,
   scenes=[(0, "snow"), (53.6, "lights"), (65.4, "snow")],
   cues=[(53.7, 56.4, "SHAKE YOUR BELLS!"), (56.4, 57.85, "SURF YOUR BOARD!"), (57.85, 59.7, "ARMS UP HIGH!"),
         (59.7, 62.5, "RING THEM LOUD!"), (62.5, 65.4, "POINT UP HIGH!"), (65.5, 68.1, "SHAKE YOUR BELLS!"),
         (68.1, 69.6, "SURF YOUR BOARD!"), (69.6, 71.5, "ARMS UP HIGH!")],
   singers=[(50.7, 53.5, ["blastcaptain"]), (53.9, 59.7, ["buster", "gavel"]), (59.8, 65.4, ["scout", "ratchet"]),
            (65.6, 71.5, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])
REELS["06"] = dict(t0=78.6, t1=108.8, song_end=104.8,
   hook=["LEARN THE WORDS!", "GLORIA IN EXCELSIS DEO"],
   scenes=[(0, "snow"), (85.0, "tree"), (91.6, "star")],
   cues=[(85.3, 91.6, "GLORY TO GOD!", "LEARN THE WORDS:"),
         (91.9, 95.2, "GLORY!", "GLORIA MEANS:"),
         (95.3, 98.3, "TO GOD IN THE HIGHEST!", "IN EXCELSIS DEO MEANS:"),
         (98.5, 101.7, "SING GLORIA!", "YOUR TURN:"),
         (101.85, 104.6, "SING IT LOUD!", "YOUR TURN:")],
   singers=[(79.0, 85.1, ["blastcaptain"]), (85.3, 91.6, ["gavel", "scout"]), (91.9, 98.3, ["buster", "ratchet"]),
            (98.5, 104.6, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])
REELS["08"] = dict(t0=51.0, t1=86.0, song_end=82.7,
   hook=["SING-ALONG TIME!", "SING IT SOFT WITH THE SQUAD"],
   scenes=[(0, "snow"), (76.2, "star")],
   singers=[(51.5, 63.5, ["scout", "ratchet"]), (63.9, 75.6, ["gavel", "buster"]),
            (76.3, 82.7, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])
REELS["02"] = dict(t0=21.9, t1=51.2, song_end=46.95,
   hook=["HEROES TAKE TURNS!", "GO TELL IT WITH US!"],
   scenes=[(0, "star"), (36.6, "lights")],
   singers=[(22.55, 24.85, ["scout"]), (24.85, 27.35, ["gavel"]), (27.35, 29.36, ["ratchet"]), (29.36, 32.1, ["buster"]),
            (32.1, 36.85, ["blastcaptain"]),
            (36.9, 46.95, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])
REELS["07"] = dict(t0=37.6, t1=72.2, song_end=68.2,
   hook=["LEARN THE WORDS!", "WHAT DOES ADORE MEAN?"],
   scenes=[(0, "star"), (55.8, "lights")],
   cues=[(41.3, 44.0, "BIG, HAPPY JOY!", "EXULTATION MEANS:"),
         (44.5, 49.6, "EVERYONE IN HEAVEN!", "CITIZENS OF HEAVEN MEANS:"),
         (56.0, 61.9, "LOVE AND WORSHIP JESUS!", "ADORE HIM MEANS:"),
         (62.1, 65.5, "SING IT WITH US!", "YOUR TURN:"),
         (65.9, 68.0, "SING IT LOUD!", "YOUR TURN:")],
   singers=[(37.7, 41.1, ["blastcaptain"]), (41.3, 49.6, ["gavel", "scout"]), (50.6, 55.9, ["buster", "ratchet"]),
            (56.0, 68.1, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])
NAMES = {"buster": "BUSTER", "scout": "SCOUT", "gavel": "GAVEL", "ratchet": "RATCHET", "blastcaptain": "BLAST CAPTAIN"}
FEET = 1470

def tag(name):
    t = R.text_img(NAMES[name], 40, R.WHITE, stroke=5)
    p = Image.new("RGBA", (t.width + 34, t.height + 6), (0, 0, 0, 0))
    ImageDraw.Draw(p).rounded_rectangle((3, 10, p.width - 3, p.height - 10), radius=24, fill=(200, 20, 40, 235), outline=(255, 255, 255, 255), width=4)
    p.alpha_composite(t, (17, 3)); return p

class Reel:
    def __init__(self, key):
        self.c = REELS[key]; self.key = key
        L = json.load(open(os.path.join(R.BASE, "ly", key + ".json")))["lines"]
        L = [l for l in L if l["start"] >= self.c["t0"] + 0.3 and l["end"] <= self.c["song_end"] + 0.3]
        self.ly = R.Lyrics(L, size=100, maxw=900, cy=720); self.ly.prev_max = 880
        self.total = self.c["t1"] - self.c["t0"]
        R.set_beats(key)

    def scene_at(self, st):
        cur, ts = self.c["scenes"][0][1], 0; prev = None
        for i, (a, s) in enumerate(self.c["scenes"]):
            if st >= a: prev = cur if i else None; cur, ts = s, a
        return cur, ts, prev

    def frame(self, t):
        st = self.c["t0"] + t
        if st > self.c["song_end"]:
            e = st - self.c["song_end"]
            im = self.end_card(e)
            if e < 0.4: im = Image.blend(self.song_frame(self.c["song_end"]), im, e / 0.4)
            return im
        return self.song_frame(st)

    def song_frame(self, st):
        cur, ts, prev = self.scene_at(st)
        im = R.scene_frame(cur, st)
        if prev and st - ts < 0.6:
            im = Image.blend(R.scene_frame(prev, st), im, R.ease((st - ts) / 0.6))
        R.paste_c(im, R.cover(120, radius=14, border=4), W - 120, 250)
        t = st - self.c["t0"]
        if self.c.get("countdown") and t < 2.9:
            hd = R.text_img(self.c["hook"][0], 96, R.GOLD)
            if hd.width > 940: hd = R.scaled(hd, 940 / hd.width)
            ha = max(0, 1 - (t - 2.6) / 0.25) if t > 2.6 else 1.0
            R.paste_c(im, R.scaled(hd, max(0.02, R.ease_back(t / 0.4))), W / 2, 330, alpha=ha)
            sb = R.text_img(self.c["hook"][1], 62, R.WHITE)
            R.paste_c(im, R.scaled(sb, max(0.02, R.ease_back((t - 0.12) / 0.4))), W / 2, 440, alpha=ha)
            k = int(t // 0.75); lt = t - k * 0.75
            txt = ["3", "2", "1", "SING!"][min(k, 3)]
            num = R.text_img(txt, 330 if k < 3 else 210, R.WHITE if k < 3 else R.GOLD, stroke=26)
            sc = max(0.02, R.ease_back(lt / 0.3)) * (1 - 0.15 * min(1, lt / 0.75))
            R.paste_c(im, R.scaled(num, sc), W / 2, 1000, alpha=(max(0, 1 - (t - 2.6) / 0.25) if k == 3 else (1.0 if lt < 0.6 else max(0, 1 - (lt - 0.6) / 0.15))))
        elif self.c.get("guess") and t < 3.9:
            ha = max(0, 1 - (t - 3.6) / 0.25) if t > 3.6 else 1.0
            if t < 2.4:
                hd = R.text_img(self.c["hook"][0], 100, R.GOLD)
                if hd.width > 960: hd = R.scaled(hd, 960 / hd.width)
                R.paste_c(im, R.scaled(hd, max(0.02, R.ease_back(t / 0.4))), W / 2, 380)
                sb = R.text_img(self.c["hook"][1], 64, R.WHITE)
                R.paste_c(im, R.scaled(sb, max(0.02, R.ease_back((t - 0.15) / 0.4))), W / 2, 500)
                q = R.text_img("?", 420, R.WHITE, stroke=30)
                pul = 1 + 0.08 * math.sin(t * 2 * math.pi * 2)
                R.paste_c(im, R.scaled(q, max(0.02, R.ease_back((t - 0.2) / 0.4)) * pul), W / 2, 950, alpha=max(0, 1 - (t - 2.2) / 0.2) if t > 2.2 else 1)
            else:
                e = t - 2.4
                it = R.text_img("IT'S...", 80, R.WHITE)
                R.paste_c(im, R.scaled(it, max(0.02, R.ease_back(e / 0.3))), W / 2, 520, alpha=ha)
                for i, ln in enumerate(self.c["guess"]):
                    g = R.text_img(ln, 110, R.GOLD if i else R.WHITE, stroke=12)
                    if g.width > 980: g = R.scaled(g, 980 / g.width)
                    R.paste_c(im, R.scaled(g, max(0.02, R.ease_back((e - 0.15 - i * 0.12) / 0.4))), W / 2, 700 + i * 130, alpha=ha)
        elif t < 3.0 and not self.c.get("countdown") and not self.c.get("guess"):  # hook banner
            a = min(1, max(0, (3.0 - t) / 0.35))
            for i, (txt, sz, col) in enumerate([(self.c["hook"][0], 92, R.GOLD), (self.c["hook"][1], 64, R.WHITE)]):
                img = R.text_img(txt, sz, col)
                if img.width > 940: img = R.scaled(img, 940 / img.width)
                R.paste_c(im, R.scaled(img, max(0.02, R.ease_back((t - i * 0.12) / 0.4))), W / 2, self.c.get("hook_y", 330) + i * 100, alpha=a)
        self.cue(im, st)
        self.singers(im, st)
        self.ly.draw(im, st)
        return im

    def cue(self, im, st):
        for cu in self.c.get("cues", []):
            a, b, txt = cu[:3]
            label = cu[3] if len(cu) > 3 else "DO THIS MOVE:"
            if st < a or st > b: continue
            t = R.text_img(txt, 70, R.WHITE, stroke=7)
            if t.width > 900: t = R.scaled(t, 900 / t.width)
            lb = R.text_img(label, 40, R.GOLD, stroke=5)
            pw, ph = max(t.width, lb.width) + 60, t.height + lb.height + 20
            p = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            ImageDraw.Draw(p).rounded_rectangle((4, 4, pw - 4, ph - 4), radius=40, fill=(20, 140, 60, 235), outline=(255, 255, 255, 255), width=6)
            p.alpha_composite(lb, ((pw - lb.width) // 2, 6)); p.alpha_composite(t, ((pw - t.width) // 2, lb.height - 4))
            pin = R.ease_back((st - a) / 0.3); pul = 1.0
            out = min(1, max(0, (b - st) / 0.15))
            R.paste_c(im, R.scaled(p, max(0.02, pin * pul)), W / 2, 450, alpha=out)

    def singers(self, im, st):
        for (a, b, names) in self.c["singers"]:
            if st < a - 0.05 or st > b + 0.4: continue
            n = len(names)
            h = 540 if n == 1 else (470 if n == 2 else 300)
            xs = [W / 2 - 40] if n == 1 else ([290, 730] if n == 2 else [160 + i * 175 for i in range(n)])
            for i, (nm, x) in enumerate(zip(names, xs)):
                pin = R.ease_back((st - a - i * 0.1) / 0.45); pout = R.ease(min(1, max(0, (st - b) / 0.35)))
                if pin <= 0: continue
                sp = R.dance_sprite(nm, h, st, i) if R.BEATS else R.sprite(nm, h)
                bob = abs(math.sin((st - a) * 2 * math.pi * 0.9 + i)) * 12 if not R.BEATS else 0
                y = FEET - sp.height / 2 + 24 - bob + (1 - pin) * 500 + pout * 600
                R.paste_c(im, sp, x, y)
                if n <= 2:
                    tg = tag(nm)
                    R.paste_c(im, tg, x, FEET + 50 + (1 - pin) * 500 + pout * 600, alpha=max(0, 1 - pout))

    def end_card(self, e):
        im = R.scene_frame("lights", e + 300)
        R.paste_c(im, R.scaled(R.cover(520), max(0.02, R.ease_back(e / 0.5))), W / 2, 600)
        rows = [("STREAM IT EVERYWHERE", 84, R.GOLD), ("CHRISTMAS CLASSICS, VOL. 1", 60, R.WHITE), ("JOIN THE SQUAD!", 96, R.WHITE)]
        for i, (txt, s, col) in enumerate(rows):
            img = R.text_img(txt, s, col)
            if img.width > 960: img = R.scaled(img, 960 / img.width)
            R.paste_c(im, R.scaled(img, max(0.02, R.ease_back((e - 0.2 - i * 0.15) / 0.45))), W / 2, [990, 1090, 1200][i])
        if e > self.total - (self.c["song_end"] - self.c["t0"]) - 0.4:
            k = (e - (self.total - (self.c["song_end"] - self.c["t0"]) - 0.4)) / 0.4
            im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * min(1, k)))))
        return im

_RL = None
def _init(key):
    global _RL; _RL = Reel(key)
def _fb(k): return _RL.frame(k / FPS).convert("RGB").tobytes()

def render(key, out):
    rl = Reel(key); n = int(round(rl.total * FPS)); tmp = out + ".v.mp4"
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    from multiprocessing import Pool
    with Pool(4, initializer=_init, initargs=(key,)) as pool:
        for k, buf in enumerate(pool.imap(_fb, range(n), chunksize=8)):
            p.stdin.write(buf)
            if k % 300 == 0: print(k, n, flush=True)
    p.stdin.close(); p.wait()
    src = R.MUSIC + R.SONGS[key]["file"]; d = rl.total
    pre = f"atrim={rl.c['t0']}:{rl.c['t1']},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st={d-1.6}:d=1.6"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", src, "-af", pre + ",loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-i", src, "-filter_complex", f"[1:a]{pre},{ln},aresample=48000[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{d:.3f}", "-movflags", "+faststart", out], check=True)
    os.remove(tmp)

if __name__ == "__main__":
    if sys.argv[1] == "snap":
        rl = Reel(sys.argv[2]); od = sys.argv[4]; os.makedirs(od, exist_ok=True)
        for t in [float(x) for x in sys.argv[3].split(",")]:
            rl.frame(t).convert("RGB").save(f"{od}/v{sys.argv[2]}_{t:06.2f}.jpg", quality=85)
    else:
        render(sys.argv[2], sys.argv[3])
