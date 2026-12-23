"""Vertical 1080x1920 Power Power Up song reel (uses prender theme + vreel engine).
python3 pvreel.py render KEY out.mp4 | python3 pvreel.py snap KEY t1,t2 outdir"""
import sys, os, math
import prender as P
import render as R
import vreel as V
from PIL import Image

V.REELS["02"] = dict(t0=21.7, t1=54.4, song_end=50.9,
   hook=["HAND-MOTIONS CHALLENGE!", "DO THE MOVES WITH US!"], hook_y=420,
   scenes=[(0, "halftone"), (34.4, "rays"), (43.6, "sky")],
   cues=[(25.22, 27.15, "CLAP YOUR HANDS!"), (27.34, 29.4, "STOMP YOUR FEET!"), (29.6, 33.6, "BOUNCE TO THE BEAT!"),
         (34.64, 38.2, "FISTS UP! POWER UP!"), (38.36, 42.3, "HAND ON YOUR HEART!"), (42.4, 43.62, "STOMP! STOMP! STOMP!"),
         (43.72, 46.66, "JUMP UP HIGH!"), (46.74, 50.8, "HANDS UP HIGH!")],
   singers=[(21.8, 24.6, ["blastcaptain"]), (25.3, 33.6, ["buster", "scout"]), (34.7, 42.3, ["gavel", "ratchet"]),
            (42.4, 50.8, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])

V.REELS["05"] = dict(t0=77.0, t1=105.6, song_end=101.6,
   hook=["HEROES TAKE TURNS!", "SING THE NEXT LINE"], hook_y=360,
   scenes=[(0, "city"), (90.1, "rays"), (93.8, "halftone")],
   singers=[(77.4, 80.2, ["blastcaptain"]), (80.3, 83.5, ["buster"]), (83.6, 87.0, ["scout", "gavel"]),
            (87.3, 90.1, ["ratchet"]), (90.2, 93.6, ["gavel", "scout"]),
            (93.8, 101.5, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])

V.REELS["04"] = dict(t0=26.8, t1=54.6, song_end=50.6,
   hook=["SING-ALONG TIME!", "SING THE CHORUS WITH US!"], hook_y=360,
   scenes=[(0, "sky"), (31.6, "rays"), (43.1, "halftone")],
   singers=[(27.2, 35.9, ["scout", "buster"]), (36.2, 42.8, ["gavel", "ratchet"]),
            (43.2, 50.5, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])

V.REELS["07"] = dict(t0=78.2, t1=104.0, song_end=100.6, countdown=True,
   hook=["KARAOKE TIME!", "SING HERO SPARK!"],
   scenes=[(0, "sky"), (86.9, "rays"), (95.3, "halftone")],
   singers=[(81.0, 86.8, ["scout"]), (87.1, 89.6, ["blastcaptain"]), (89.9, 94.9, ["gavel", "buster"]),
            (95.4, 100.5, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])

V.REELS["06"] = dict(t0=36.4, t1=70.3, song_end=66.3,
   hook=["HAND-MOTIONS CHALLENGE!", "DO THE ROBOT WITH US!"], hook_y=420,
   scenes=[(0, "halftone"), (46.3, "rays"), (57.6, "sky")],
   cues=[(39.78, 42.6, "ROBOT ARMS!"), (43.04, 45.92, "ARMS UP! HOP, HOP!"), (46.36, 49.26, "KEEP ON DANCING!"),
         (49.36, 52.9, "GET READY... DROP LOW!"), (53.4, 56.1, "WIGGLE, THEN JUMP!"), (57.66, 59.5, "DROP DOWN LOW!"),
         (59.78, 63.04, "ROBOT ARMS!"), (63.06, 66.28, "POWER DROP!")],
   singers=[(36.5, 39.6, ["blastcaptain"]), (39.8, 46.0, ["buster", "scout"]), (46.3, 52.9, ["gavel", "ratchet"]),
            (53.3, 66.2, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])

V.REELS["08"] = dict(t0=34.9, t1=56.8, song_end=53.2, guess=["CAMPFIRE", "HEROES!"],
   hook=["GUESS THE SONG!", "LISTEN CLOSE..."],
   scenes=[(0, "camp"), (39.3, "rays"), (50.6, "halftone")],
   singers=[(39.4, 45.7, ["scout", "buster"]), (45.8, 50.6, ["gavel", "ratchet"]),
            (50.7, 53.1, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])

V.REELS["03"] = dict(t0=32.4, t1=61.4, song_end=57.4,
   hook=["SING-ALONG TIME!", "SING THE CHORUS WITH US!"], hook_y=360,
   scenes=[(0, "city"), (37.6, "rays"), (47.6, "halftone")],
   singers=[(32.5, 37.5, ["blastcaptain"]), (37.7, 47.3, ["scout", "buster"]),
            (47.7, 57.3, ["ratchet", "scout", "blastcaptain", "gavel", "buster"])])

_orig = V.Reel.song_frame
def song_frame(self, st):
    im = _orig(self, st)
    R.paste_c(im, P.logo(250), 175, 250)
    return im

def end_card(self, e):
    W, H = R.W, R.H
    im = P.scene_frame("rays", e + 300)
    R.paste_c(im, R.scaled(P.cover(520), max(0.02, R.ease_back(e / 0.5))), W / 2, 600)
    rows = [("STREAM IT EVERYWHERE", 84, R.GOLD, 990), ("POWER POWER UP!", 66, R.WHITE, 1090), ("JOIN THE SQUAD!", 96, R.WHITE, 1200)]
    for i, (txt, s, col, y) in enumerate(rows):
        img = R.text_img(txt, s, col)
        if img.width > 960: img = R.scaled(img, 960 / img.width)
        R.paste_c(im, R.scaled(img, max(0.02, R.ease_back((e - 0.2 - i * 0.15) / 0.45))), W / 2, y)
    order = ["ratchet", "scout", "blastcaptain", "gavel", "buster"]
    for k, (n, x) in enumerate(zip(order, [150, 340, 540, 740, 930])):
        p = R.ease_back((e - 0.6 - k * 0.12) / 0.45)
        if p <= 0: continue
        sp = R.dance_sprite(n, 300, self.c["song_end"] + e, k) if R.BEATS else R.sprite(n, 300)
        R.paste_c(im, sp, x, 1640 - sp.height / 2 + 24 + (1 - p) * 400)
    tail = self.total - (self.c["song_end"] - self.c["t0"])
    if e > tail - 0.4:
        im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * min(1, (e - (tail - 0.4)) / 0.4)))))
    return im

V.Reel.song_frame = song_frame
V.Reel.end_card = end_card

if __name__ == "__main__":
    if sys.argv[1] == "snap":
        rl = V.Reel(sys.argv[2]); od = sys.argv[4]; os.makedirs(od, exist_ok=True)
        for t in [float(x) for x in sys.argv[3].split(",")]:
            rl.frame(t).convert("RGB").save(f"{od}/v{sys.argv[2]}_{t:06.2f}.jpg", quality=85)
    else:
        V.render(sys.argv[2], sys.argv[3])
