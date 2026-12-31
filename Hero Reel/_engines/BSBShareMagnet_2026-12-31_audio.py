import numpy as np, subprocess, json
# Audio for the 2026-12-31 BSB "Gimme Magnet" reel: music-level.mp3 (instrumental) @57.469 s + 7 character voices + SFX.
SR = 48000; DUR = 20.0; N = int(SR * DUR); S0 = 57.469
beats = [b - S0 for b in json.load(open("/tmp/r/beats_level.json"))["beats"] if b >= S0 - 0.01]
B = lambda k: beats[k]


def load(path, start=0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path] + (["-t", str(dur)] if dur else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


mus = load("/home/claude/boomsquadsocialmedia/music/instrumentals/music-level.mp3", S0, DUR)
music = np.zeros((N, 2), np.float32); music[:min(N, len(mus))] = mus[:N] * 0.40
f = int(0.5 * SR); music[N - f:] *= np.linspace(1, 0.3, f)[:, None]
# voices (sped 1.15x, leading silence trimmed), music ducked ~6 dB under each
VO = [("buster1", 0.70), ("baboom1", 4.70), ("bebot1", 8.15), ("buster2", 11.30), ("baboom2", 13.20),
      ("bebot2", 15.50), ("buster3", 18.25)]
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
rng = np.random.default_rng(31)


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


def hum(d, f=110, g=0.05):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t)) * g * np.minimum(1, t * 8) * np.minimum(1, (d - t) * 8)).astype(np.float32)


def fizzle(d=0.6):
    n = int(d * SR); x = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR * 4)
    return (x * 0.35 + sweep(600, 120, d, 0.4)[:n]).astype(np.float32)


add(hum(2.9), 0.0, 1.0); add(hum(3.4, 98), 4.5, 0.8); add(hum(3.1, 104), 7.95, 0.6); add(hum(3.6, 110), 11.1, 0.5)
add(whoosh(0.5), 0.0, 0.5)                                   # Buster leaping
add(sweep(200, 1400, 0.45, 0.45), B(1) - 0.05, 0.6); add(thump(0.4, 60), B(1), 0.45); add(whoosh(0.6), B(1), 0.7)  # SHWOOMP
for tc in (2.95, B(7), 7.95, 11.1, 18.0):
    add(whoosh(0.3), tc - 0.12, 0.4)                         # toy-block wipes
for kk in (8, 10, 12):
    add(thump(0.25, 120), B(kk), 0.6)                        # heave / ho
for i, s in enumerate((B(20), B(21), B(22))):
    add(ding(1320 + 220 * i), s + 0.45, 0.9)                 # share dings
add(fizzle(0.6), B(23) - 0.1, 0.8); add(thump(0.5, 50), B(23) + 0.3, 0.55)   # fizzle + CLUNK
out.astype(np.float32).tofile("/tmp/r/mix.f32")
print("ok", np.abs(out).max())
