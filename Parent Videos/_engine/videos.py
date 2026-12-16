import sys
sys.path.insert(0, "/home/claude/bsb")
from render import *

MUS = "/home/claude/bsb/repo/music/album-power-power-up/"

# ===================== A: parent trailer (36 s) =====================
def trailer(img, t):
    rays(img, t)
    sparkles(img, t)
    # S1 0-4.5: hook on frame 0, heroes rise from frame 0
    if t < 4.6:
        a = vis(t, -1, 4.5, fout=0.4)
        text_block(img, "Parents: a superhero cartoon that helps your kids learn Scripture", 250, 112, alpha=a, maxw=960)
        n = len(LINEUP)
        for i, h in enumerate(LINEUP):
            p = ease((t + 0.35 - 0.06 * abs(i - 3)) / 0.9)
            cx = 540 + (i - 3) * 150
            by = 1900 + (1 - p) * 650 + (1 - a) * 600
            paste_sprite(img, h, 600, cx, by)
    # S2 4.5-11.5: meet the heroes, one each second
    heroes = ["blastcaptain", "baboom", "buster", "bebot", "scout", "gavel", "ratchet"]
    if 4.5 <= t < 11.6:
        a = vis(t, 4.5, 11.5)
        text_block(img, "Meet The Boom Squad", 220, 104, color=YEL, alpha=a)
        k = min(6, int((t - 4.5) / 1.0))
        tk = 4.5 + k * 1.0
        h = heroes[k]
        p = ease((t - tk) / 0.35)
        q = 1.0 if k == 6 else ease((tk + 1.0 - t) / 0.2)
        alpha = min(p, q, a)
        x = 540 + (1 - p) * 300
        paste_sprite(img, h, 900, x, 1640, alpha=alpha)
        text_block(img, NAMES[h], 1680, 92, alpha=alpha)
    # S3 11.5-19: verse
    if 11.5 <= t < 19.1:
        a = vis(t, 11.5, 19.0)
        text_block(img, "Every story ends with a Bible verse", 200, 92, alpha=a)
        p = fade_in(t, 12.1)
        card(img, (70, 520, 1010, 1130), alpha=min(p, a))
        text_block(img, "\"A friend loves at all times, and a brother is born for adversity.\"", 580, 80, fpath=FB, wght=700, color=NAVY, stroke=0, shadow=False, maxw=840, alpha=min(p, a))
        text_block(img, "Proverbs 17:17 (ESV)", 1020, 56, fpath=FB, wght=800, color=BLUE, stroke=0, shadow=False, alpha=min(p, a))
        s = ease((t - 12.4) / 0.6)
        paste_sprite(img, "scout", 640, 330, 1880 + (1 - s) * 500 + (1 - a) * 500)
        paste_sprite(img, "baboom", 650, 760, 1880 + (1 - ease((t - 12.6) / 0.6)) * 500 + (1 - a) * 500)
    # S4 19-26: lessons
    if 19.0 <= t < 26.1:
        a = vis(t, 19.0, 26.0)
        text_block(img, "Hero lessons kids remember", 200, 96, color=YEL, alpha=a)
        items = ["Be brave", "Tell the truth", "Forgive", "Serve others"]
        for j, it in enumerate(items):
            p = min(fade_in(t, 19.6 + j * 1.2), a)
            if p <= 0: continue
            y = 480 + j * 200
            card(img, (120, y, 960, y + 165), fill=(255, 255, 255, 240), alpha=p, outline=BLUE)
            text_block(img, it, y + 42, 88, color=NAVY, stroke=0, shadow=False, alpha=p, dy=(1 - p) * 20)
        paste_sprite(img, "gavel", 520, 260, 1890 + (1 - min(a, fade_in(t, 19.2, 0.6))) * 600)
        paste_sprite(img, "bebot", 520, 820, 1890 + (1 - min(a, fade_in(t, 19.4, 0.6))) * 600)
    # S5 26-30.5
    if 26.0 <= t < 30.6:
        a = vis(t, 26.0, 30.5)
        text_block(img, "Short stories.", 400, 120, alpha=a)
        text_block(img, "Big talks at bedtime.", 560, 120, color=YEL, alpha=min(a, fade_in(t, 26.8)))
        paste_sprite(img, "blastcaptain", 700, 540, 1880 + (1 - min(a, fade_in(t, 26.2, 0.6))) * 700)
    if t >= 30.5:
        end_card(img, t, 30.5)

# ===================== B: why we made it (41 s) =====================
def why(img, t):
    rays(img, t, strength=14)
    sparkles(img, t, seed=7)
    if t < 4.6:
        a = vis(t, -1, 4.5)
        text_block(img, "Why I made The Boom Squad", 260, 112, alpha=a)
        text_block(img, "Aaron Glover, creator of The Boom Squad", 560, 56, fpath=FB, wght=700, color=YEL, stroke=5, alpha=min(a, fade_in(t, 0.5)))
        x = 540 + (1 - ease((t + 0.3) / 0.9)) * 700
        paste_sprite(img, "blastcaptain", 760, x, 1880 + (1 - a) * 600)
    lines = [
        (4.5, 11.0, "Kids need heroes they can relate to,", "heroes who show what faith looks like.", ["baboom", "buster"]),
        (11.0, 17.5, "I want them inspired to live heroically", "in big things and in small things.", ["scout", "gavel"]),
        (17.5, 24.0, "And most of all,", "I want them to hear the gospel of Jesus Christ.", ["ratchet", "bebot"]),
    ]
    for t0, t1, l1, l2, hs in lines:
        if t0 <= t < t1 + 0.1:
            a = vis(t, t0, t1)
            text_block(img, l1, 330, 92, alpha=a, dy=(1 - a) * 30)
            text_block(img, l2, 620, 92, color=YEL, alpha=min(a, fade_in(t, t0 + 1.0)), dy=(1 - fade_in(t, t0 + 1.0)) * 30)
            for k, h in enumerate(hs):
                p = min(a, fade_in(t, t0 + 0.2 + 0.2 * k, 0.6))
                paste_sprite(img, h, 760, 300 + k * 480, 1880 + (1 - p) * 700)
    if 24.0 <= t < 31.1:
        a = vis(t, 24.0, 31.0)
        text_block(img, "Our mission:", 260, 96, color=YEL, alpha=a)
        p = min(a, fade_in(t, 24.6))
        card(img, (80, 430, 1000, 960), fill=(255, 255, 255, 240), alpha=p)
        text_block(img, "To disciple and inspire children to live faith-filled and heroic lives.", 500, 84, color=NAVY, stroke=0, shadow=False, maxw=820, alpha=p)
        lineup(img, t, 24.3, kid_h=380)
    if 31.0 <= t < 35.6:
        a = vis(t, 31.0, 35.5)
        text_block(img, "Faith. Character. Love.", 380, 108, color=YEL, alpha=a)
        text_block(img, "Become the hero God created you to be!", 640, 96, alpha=min(a, fade_in(t, 31.9)))
        paste_sprite(img, "blastcaptain", 720, 540, 1880 + (1 - min(a, fade_in(t, 31.2, 0.6))) * 700)
    if t >= 35.5:
        end_card(img, t, 35.5)

# ===================== C: family devotion (46 s) =====================
def devo(img, t):
    rays(img, t, color=(255, 230, 180), strength=12, cy=900)
    sparkles(img, t, seed=11)
    if t < 4.6:
        a = vis(t, -1, 4.5)
        text_block(img, "Try this 1-minute family devotion tonight", 240, 100, alpha=a)
        for k, h in enumerate(["baboom", "scout", "bebot"]):
            p = ease((t + 0.35 - 0.1 * k) / 0.9)
            paste_sprite(img, h, 680, 250 + k * 290, 1880 + (1 - p) * 700 + (1 - a) * 600)
    if 4.5 <= t < 10.1:
        a = vis(t, 4.5, 10.0)
        text_block(img, "In one Boom Squad story, Scout gets trapped in a snow globe.", 240, 86, alpha=a)
        text_block(img, "Baboom and BeBot refuse to leave her behind.", 700, 80, color=YEL, alpha=min(a, fade_in(t, 6.0)))
        for k, h in enumerate(["baboom", "scout", "bebot"]):
            paste_sprite(img, h, 680, 250 + k * 290, 1880 + (1 - a) * 600)
    if 10.0 <= t < 19.1:
        a = vis(t, 10.0, 19.0)
        text_block(img, "POWER: Read it together", 200, 92, color=YEL, alpha=a)
        p = min(a, fade_in(t, 10.5))
        card(img, (80, 470, 1000, 1050), alpha=p)
        text_block(img, "\"A friend loves at all times, and a brother is born for adversity.\"", 540, 74, fpath=FB, wght=700, color=NAVY, stroke=0, shadow=False, maxw=820, alpha=p)
        text_block(img, "Proverbs 17:17 (ESV)", 940, 54, fpath=FB, wght=800, color=BLUE, stroke=0, shadow=False, alpha=p)
        paste_sprite(img, "scout", 760, 540, 1890 + (1 - min(a, fade_in(t, 10.8, 0.6))) * 700)
    qs = [(19.0, 27.0, "PONDER: Question 1", "Who is a friend who stuck with you when things were hard?", "baboom"),
          (27.0, 35.0, "PONDER: Question 2", "How can you be a friend who loves at all times this week?", "bebot")]
    for t0, t1, head, q, h in qs:
        if t0 <= t < t1 + 0.1:
            a = vis(t, t0, t1)
            text_block(img, head, 200, 92, color=YEL, alpha=a)
            p = min(a, fade_in(t, t0 + 0.5))
            card(img, (80, 430, 1000, 1000), alpha=p, outline=BLUE)
            text_block(img, q, 520, 86, color=NAVY, stroke=0, shadow=False, maxw=820, alpha=p)
            paste_sprite(img, h, 780, 540, 1890 + (1 - min(a, fade_in(t, t0 + 0.3, 0.6))) * 700)
    if 35.0 <= t < 39.6:
        a = vis(t, 35.0, 39.5)
        text_block(img, "PRAY", 220, 120, color=YEL, alpha=a)
        text_block(img, "Thank God for your friends, and ask Him to help you be a loyal friend too.", 470, 86, alpha=min(a, fade_in(t, 35.6)))
        lineup(img, t, 35.1, kid_h=380)
    if t >= 39.5:
        end_card(img, t, 39.5)

if __name__ == "__main__":
    which = sys.argv[1]
    if which == "a":
        print(render("BoomSquad-Parents-01-Trailer", 36.0, trailer, MUS + "02-Hero-Bounce.mp3", theme="blue", audio_start=12.0))
    if which == "b":
        print(render("BoomSquad-Parents-02-Why-We-Made-It", 41.0, why, MUS + "08-Campfire-Heroes.mp3", theme="night", audio_start=24.0))
    if which == "c":
        print(render("BoomSquad-Parents-03-Family-Devotion", 45.5, devo, MUS + "08-Campfire-Heroes.mp3", theme="warm", audio_start=70.0))
