import numpy as np, subprocess, json
# Audio for the 2027-01-02 BSB "Show-Off Spotlight" reel: aaron-boss-fight.mp3 (instrumental) @15.023 s
# + 8 character voices (ElevenLabs eleven_v4, sped 1.12x) + synthesized SFX.
SR = 48000; DUR = 20.0; N = int(SR * DUR); S0 = 15.023
beats = [b - S0 for b in json.load(open("/tmp/r/beats_boss.json"))["beats"] if b >= S0 - 0.01]
B = lambda k: beats[k]


def load(path, start=0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path] + (["-t", str(dur)] if dur else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


mus = load("/home/claude/boomsquadsocialmedia/music/instrumentals/aaron-boss-fight.mp3", S0, DUR)
music = np.zeros((N, 2), np.float32); music[:min(N, len(mus))] = mus[:N] * 0.36
f = int(0.5 * SR); music[N - f:] *= np.linspace(1, 0.3, f)[:, None]
VO = [("baboom1", 0.10), ("buster1", 1.76), ("gavel1", 6.55), ("baboom2", 9.35), ("buster2", 11.95),
      ("baboom3", 13.35), ("gavel2", 15.85), ("baboom4", 18.15)]
vox = np.zeros((N, 2), np.float32); duck = np.ones(N, np.float32)
for name, t in VO:
    v = load(f"/tmp/r/vo/{name}_f.wav")
    i = int(t * SR); n = min(len(v), N - i)
    vox[i:i + n] += v[:n] * 1.35
    a, b = max(0, i - int(0.12 * SR)), min(N, i + n + int(0.15 * SR))
    duck[a:b] = 0.5
k = np.ones(int(0.08 * SR)) / int(0.08 * SR)
duck = np.convolve(duck, k, "same").astype(np.float32)
out = music * duck[:, None] + vox
rng = np.random.default_rng(7)


def add(sig, t, g=1.0):
    i = int(t * SR); s = sig[:max(0, N - i)]; out[i:i + len(s)] += s[:, None] * g


def thump(d=0.35, f0=70):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 - 0.4 * t)) * np.exp(-t * 12) + rng.normal(0, 1, len(t)) * np.exp(-t * 40) * 0.5).astype(np.float32)


def whoosh(d=0.4):
    n = int(d * SR); x = rng.normal(0, 1, n); kk = np.convolve(x, np.ones(30) / 30, 'same')
    return (kk * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.9).astype(np.float32)


def skree(d=0.55, g=0.22):
    """squealy guitar feedback: detuned saws with vibrato, fast decay (kept gentle)."""
    t = np.arange(int(d * SR)) / SR
    f = 1900 + 300 * np.sin(2 * np.pi * 9 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.5 * np.sin(ph * 1.5) + 0.3 * np.sin(ph * 2.01))
    return (np.tanh(x * 1.5) * np.exp(-t * 4) * g).astype(np.float32)


def crash(d=0.9, g=0.35):
    n = int(d * SR); x = rng.normal(0, 1, n)
    hp = x - np.convolve(x, np.ones(8) / 8, 'same')
    return (hp * np.exp(-np.arange(n) / SR * 5) * g).astype(np.float32)


def glass(d=0.6):
    t = np.arange(int(d * SR)) / SR
    y = sum(np.sin(2 * np.pi * fq * t) * np.exp(-t * (6 + i)) for i, fq in enumerate([2400, 3150, 3900, 4700]))
    return (y * 0.08 + crash(d, 0.25)[:len(t)]).astype(np.float32)


def ding(f=1320, d=0.6):
    t = np.arange(int(d * SR)) / SR
    return ((np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 6) * 0.25).astype(np.float32)


add(skree(0.5, 0.12), 0.0, 1.0)                                # solo already screaming at frame 0
add(skree(0.7, 0.22), B(2) - 0.02, 1.0); add(thump(0.45, 55), B(2), 0.6); add(crash(0.9), B(2), 0.8)   # SKREEE blast
for kk in (14, 16, 18):
    add(skree(0.35, 0.10), B(kk), 1.0)                         # sour solo notes
for tc in (B(9), B(13), B(27), B(34), 18.0):
    add(whoosh(0.35), tc - 0.15, 0.45)                         # speaker-ring wipes
add(whoosh(0.5), B(13) + 0.05, 0.5); add(thump(0.3, 90), B(13) + 0.5, 0.5)   # Gavel flies in + lands
add(whoosh(0.5), B(25) - 0.5, 0.5)                             # Gavel leaps
add(thump(0.5, 60), B(25), 0.7); add(glass(0.7), B(25), 1.0)   # SMASH
add(thump(0.35, 70), B(25) + 0.35, 0.5)                        # lands
for kk in (29, 31):
    add(thump(0.35, 65), B(kk), 0.6); add(ding(990, 0.5), B(kk) + 0.05, 0.8)   # harmony BOOM blasts
add(ding(1320, 0.7), B(34), 0.7)                               # verse card
add(ding(1760, 0.6), 18.0, 0.6)                                # end card
out.astype(np.float32).tofile("/tmp/r/mix.f32")
print("ok", np.abs(out).max())
