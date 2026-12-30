import numpy as np, subprocess
# Boom Squad hero reel 2026-12-30 "Kind Words vs. the Mean Megaphone": music + 7 voice lines + synth SFX
SR = 48000; DUR = 20.0; N = int(SR * DUR); S0 = 79.343; B = 0.418
bt = lambda k: k * B


def load(path, start=0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path] + (["-t", str(dur)] if dur else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


mus = load("/home/claude/boomsquadsocialmedia/music/instrumentals/squad-power-up-instrumental.mp3", S0, DUR)
music = np.zeros((N, 2), np.float32); music[:min(N, len(mus))] = mus[:N] * 0.40
f = int(0.4 * SR); music[N - f:] *= np.linspace(1, 0.35, f)[:, None]
VO = [("f1", 0.00), ("f3", 4.95), ("f4", 8.50), ("f5", 11.10), ("f6", 12.97), ("f7", 15.15), ("f8", 18.40)]
vox = np.zeros((N, 2), np.float32); duck = np.ones(N, np.float32)
for name, t in VO:
    v = load(f"/tmp/r/vo/{name}.wav")
    i = int(t * SR); n = min(len(v), N - i)
    vox[i:i + n] += v[:n] * 1.4
    a, b = max(0, i - int(0.1 * SR)), min(N, i + n + int(0.12 * SR))
    duck[a:b] = 0.5          # ~ -6 dB under every line
k = np.ones(int(0.08 * SR)) / int(0.08 * SR)
duck = np.convolve(duck, k, "same").astype(np.float32)
out = music * duck[:, None] + vox
rng = np.random.default_rng(1230)


def add(sig, t, g=1.0):
    i = int(t * SR); s = sig[:max(0, N - i)]; out[i:i + len(s)] += s[:, None] * g


def thump(d=0.35, f0=70):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 - 0.4 * t)) * np.exp(-t * 12) + rng.normal(0, 1, len(t)) * np.exp(-t * 40) * 0.5).astype(np.float32)


def whoosh(d=0.4):
    n = int(d * SR); x = rng.normal(0, 1, n); kk = np.convolve(x, np.ones(30) / 30, 'same')
    return (kk * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.9).astype(np.float32)


def sweep(f0, f1, d=0.35, g=0.3):
    t = np.arange(int(d * SR)) / SR; ph = 2 * np.pi * np.cumsum(np.linspace(f0, f1, len(t))) / SR
    return (np.sin(ph) * np.exp(-t * 3) * g).astype(np.float32)


def ding(f=1320, d=0.6):
    t = np.arange(int(d * SR)) / SR
    return ((np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 6) * 0.25).astype(np.float32)


def wah(d=0.5):   # grumpy megaphone blast
    t = np.arange(int(d * SR)) / SR
    return (np.sign(np.sin(2 * np.pi * (140 - 40 * t) * t)) * np.exp(-t * 5) * 0.12).astype(np.float32)


add(whoosh(0.5), 0.0, 0.5); add(wah(0.6), 0.05, 0.6)            # Scout dashing, megaphone blaring
add(thump(0.45, 60), bt(2), 1.0); add(ding(900, 0.4), bt(2), 0.6)   # BWOMP on the shield
add(thump(0.25, 120), bt(4), 0.6); add(thump(0.25, 130), bt(5.5), 0.6)
add(wah(0.7), 2.75, 0.8); add(whoosh(0.3), 4.55, 0.4)
add(whoosh(0.35), 4.75, 0.5); add(thump(0.4, 75), bt(12), 1.0)        # Buster's POW
for i, t in enumerate((bt(12) + 0.1, bt(12) + 0.18, bt(12) + 0.26)):
    add(sweep(500 + 120 * i, 250, 0.25, 0.25), t, 0.6)                 # split into three
add(whoosh(0.3), 8.40, 0.4)
for t in (9.95, 11.25, 13.05):
    add(sweep(400, 1100, 0.4, 0.25), t, 0.6); add(ding(1568, 0.5), t + 0.75, 0.7)   # kind word flies in
add(thump(0.6, 50), bt(35), 1.2); add(ding(1320), bt(35) + 0.05, 0.9); add(ding(1760), bt(35) + 0.13, 0.8)
add(sweep(900, 250, 0.5, 0.25), bt(35) + 0.35, 0.5)                    # Vylex's "curses"
add(whoosh(0.3), 15.5, 0.4); add(ding(2093, 0.6), 16.3, 0.5)
add(whoosh(0.35), 18.25, 0.4)
out.astype(np.float32).tofile("/tmp/r/mix.f32")
print("ok", np.abs(out).max())
