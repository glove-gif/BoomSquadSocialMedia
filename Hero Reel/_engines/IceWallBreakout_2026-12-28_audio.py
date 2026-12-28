import numpy as np, subprocess
SR = 48000; DUR = 20.0; N = int(SR * DUR); B = 0.4194
def load(path, start=0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path] + (["-t", str(dur)] if dur else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
mus = load("/home/claude/boomsquadsocialmedia/music/album-power-power-up/01-Power-Power-Up.mp3", 70.087, DUR)
out = np.zeros((N, 2), np.float32); out[:len(mus)] += mus[:N] * 0.40
f = int(0.35 * SR); out[N - f:] *= np.linspace(1, 0.3, f)[:, None]
rng = np.random.default_rng(1228)
def add(sig, t, g=1.0):
    i = int(t * SR); s = sig[:max(0, N - i)]; out[i:i + len(s)] += s[:, None] * g * 0.22
def thump(d=0.35, f0=70):
    t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * f0 * t * (1 - 0.4 * t)) * np.exp(-t * 12) + rng.normal(0, 1, len(t)) * np.exp(-t * 40) * 0.5).astype(np.float32)
def whoosh(d=0.4):
    n = int(d * SR); x = rng.normal(0, 1, n); k = np.convolve(x, np.ones(30) / 30, 'same'); env = np.sin(np.linspace(0, np.pi, n)) ** 2; return (k * env * 0.9).astype(np.float32)
def ding(fq=1760, d=0.6):
    t = np.arange(int(d * SR)) / SR; return ((np.sin(2 * np.pi * fq * t) + 0.5 * np.sin(2 * np.pi * fq * 1.5 * t)) * np.exp(-t * 6) * 0.35).astype(np.float32)
def clang(d=0.7, base=420):
    t = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * base * r * t) * a for r, a in ((1, 1), (2.76, 0.6), (5.4, 0.4), (8.9, 0.25)))
    return ((s * np.exp(-t * 7) * 0.3) + thump(d, 60)[:len(t)] * 0.6).astype(np.float32)
def boing(d=0.5):
    t = np.arange(int(d * SR)) / SR; fq = 180 + 260 * np.exp(-t * 6) * (1 + 0.3 * np.sin(2 * np.pi * 14 * t))
    return (np.sin(2 * np.pi * np.cumsum(fq) / SR) * np.exp(-t * 5) * 0.45).astype(np.float32)
def shatter(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR
    x = rng.normal(0, 1, n); hp = x - np.convolve(x, np.ones(8) / 8, 'same')
    s = hp * np.exp(-t * 5) * 0.8
    for _ in range(26):
        st = rng.uniform(0, 0.8); fq = rng.uniform(2500, 6000); i0 = int(st * SR)
        tt = np.arange(n - i0) / SR; s[i0:] += np.sin(2 * np.pi * fq * tt) * np.exp(-tt * 25) * 0.18
    return (s + np.pad(thump(0.5, 50), (0, n - int(0.5 * SR))) * 0.9).astype(np.float32)
add(whoosh(0.7), 0.0, 0.7); add(clang(), 2 * B, 1.0)
for tw in (5 * B, 12 * B, 22 * B, 32 * B, 18.0):
    add(whoosh(0.35), tw - 0.05, 0.4)
add(ding(2400, 0.4), 13.5 * B, 0.7); add(thump(0.25, 110), 13.5 * B, 0.6)
add(boing(), 15.5 * B, 0.9)
add(clang(0.5, 380), 17.5 * B, 0.8)
add(thump(0.3, 90), 18.5 * B, 0.7)
add(whoosh(0.8), 25 * B, 0.6)
add(shatter(), 27 * B, 1.2)
add(ding(1568, 0.6), 32 * B + 0.1, 0.5)
add(ding(2093, 1.0), 15.9, 0.45); add(ding(1760, 0.8), 18.0, 0.4)
out.astype(np.float32).tofile("/tmp/r/mix.f32")
