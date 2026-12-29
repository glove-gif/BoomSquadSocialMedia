import numpy as np, subprocess, json
SR = 48000; DUR = 20.0; N = int(SR * DUR); S0 = 37.57
beats = [b - S0 for b in json.load(open("/home/claude/boomsquadsocialmedia/Lyric Videos/_engine/ppu/beats/03.json"))["beats"] if b >= S0 - 0.01]
B = lambda k: beats[k]


def load(path, start=0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path] + (["-t", str(dur)] if dur else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


mus = load("/home/claude/boomsquadsocialmedia/music/album-power-power-up/03-Squad-Groove.mp3", S0, DUR)
music = np.zeros((N, 2), np.float32); music[:min(N, len(mus))] = mus[:N] * 0.42
f = int(0.4 * SR); music[N - f:] *= np.linspace(1, 0.3, f)[:, None]
# voices (character lines) with the music ducked ~6 dB under each
VO = [("gavel", B(8) + 0.15), ("ratchet", 7.35), ("scout", B(16) + 0.38)]
vox = np.zeros((N, 2), np.float32); duck = np.ones(N, np.float32)
for name, t in VO:
    v = load(f"/tmp/r/vo/{name}.mp3")
    i = int(t * SR); n = min(len(v), N - i)
    vox[i:i + n] += v[:n] * 1.35
    a, b = max(0, i - int(0.12 * SR)), min(N, i + n + int(0.15 * SR))
    duck[a:b] = 0.5
k = np.ones(int(0.08 * SR)) / int(0.08 * SR)
duck = np.convolve(duck, k, "same").astype(np.float32)
out = music * duck[:, None] + vox
rng = np.random.default_rng(29)


def add(sig, t, g=1.0):
    i = int(t * SR); s = sig[:max(0, N - i)]; out[i:i + len(s)] += s[:, None] * g


def thump(d=0.35, f0=70):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 - 0.4 * t)) * np.exp(-t * 12) + rng.normal(0, 1, len(t)) * np.exp(-t * 40) * 0.5).astype(np.float32)


def whoosh(d=0.4):
    n = int(d * SR); x = rng.normal(0, 1, n); kk = np.convolve(x, np.ones(30) / 30, 'same')
    return (kk * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.9).astype(np.float32)


def poof(d=0.6):
    n = int(d * SR); x = rng.normal(0, 1, n); kk = np.convolve(x, np.ones(12) / 12, 'same')
    return (kk * np.exp(-np.arange(n) / SR * 7) * 1.6).astype(np.float32)


def sweep(f0, f1, d=0.35, g=0.3):
    t = np.arange(int(d * SR)) / SR; ph = 2 * np.pi * np.cumsum(np.linspace(f0, f1, len(t))) / SR
    return (np.sin(ph) * np.exp(-t * 3) * g).astype(np.float32)


def ding(f=1320, d=0.6):
    t = np.arange(int(d * SR)) / SR
    return ((np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 6) * 0.25).astype(np.float32)


add(whoosh(0.5), 0.0, 0.5)                      # Ratchet dashing
add(poof(), B(1), 1.0); add(thump(0.45, 55), B(1), 1.0)   # KA-POOF
add(sweep(900, 300, 0.4, 0.3), B(1) + 0.55, 0.6)          # oops
add(whoosh(0.3), B(4) - 0.1, 0.4); add(whoosh(0.3), B(8) - 0.1, 0.4)
add(sweep(300, 700, 0.3, 0.25), 6.6, 0.6)                 # truth time
add(whoosh(0.4), 11.0, 0.5)                               # No-Bot zooms
for i, kk in enumerate((20, 21, 22)):
    add(thump(0.25, 140 + 30 * i), B(kk), 0.7)            # pat pack plop
add(ding(), B(23), 1.0); add(ding(1760), B(23) + 0.08, 0.8)   # ta-da
add(whoosh(0.35), 18.0 - 0.1, 0.4)
out.astype(np.float32).tofile("/tmp/r/mix.f32")
print("ok", np.abs(out).max())
