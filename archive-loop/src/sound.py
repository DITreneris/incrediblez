#!/usr/bin/env python3
"""MEMORY ARCHIVE: the sound, cut to the same clock as the picture (timeline.py).

  music   a harpsichord minuet in D minor, 3/4 at 120 BPM, one bar per story beat:
          1 a falling line with the white book          2 rest on the flare, two notes as the new book comes in
          3 the new book lands, the first shove          4 the stall: one held A, then nothing while he stares
          5 the run and the hit, climbing to C sharp so the loop pulls back into the D of bar 1
  foley   the book on the brass chute (tok, a rising scrape, the whoomph of the fire), the new book knocking on the
          crown and rattling down the pipe, the funnel's books, a gulp down its neck, the spout's clack and the landing,
          the wheel and rod, the stall's dead stop, the teetering book's knocks, the ratchet as he jerks back,
          his grunt, the hit and the clatter down the row; a fire bed that roars up on the flare
Accents sit on the picture's frame, not on the grid. Written over three cycles with the middle kept;
a look-ahead limiter over all three; loudness measured after AAC (docs/rules-loops.md, section 8).

    python3 src/sound.py        # build/archive.wav and build/archive_x3.wav
"""
import os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL

SR = 48000; FPS = 30
L = TL.N / FPS
n = int(round(L * SR))
buf = np.zeros((3 * n, 2), np.float32)
rng = np.random.default_rng(29)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build")


def T(d): return np.arange(int(d * SR)) / SR
def env(t, a, tau): return np.minimum(1, t / max(a, 1e-6)) * np.exp(-t / tau)
def fr(c): return (c % TL.N) / FPS


def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x)).astype(np.float32)


def add(sig, t, pan=0.0, g=1.0):
    """a mono signal at loop time t in all three cycles, by sample; tails wrap"""
    sig = np.asarray(sig, np.float32) * g
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    i0 = int(round(t * SR))
    for k in range(3):
        idx = (np.arange(len(sig)) + i0 + k * n) % (3 * n)
        np.add.at(buf[:, 0], idx, sig * l); np.add.at(buf[:, 1], idx, sig * r)


def add_bed(sig, pan=0.0, g=1.0):
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    for k in range(3):
        buf[k * n:(k + 1) * n, 0] += sig * l * g; buf[k * n:(k + 1) * n, 1] += sig * r * g


def noise(d): return rng.normal(0, 1, int(d * SR)).astype(np.float32)
def glide(f0, f1, d, curve=1.0):
    t = T(d); f = f0 + (f1 - f0) * (t / d) ** curve
    return np.sin(2 * np.pi * np.cumsum(f) / SR), t


# ---------------------------------------------------------------- music: a harpsichord
def hz(m): return 440.0 * 2 ** ((m - 69) / 12.0)


def _ks(f, d, a, keep=0.996):
    N_ = max(2, int(SR / f)); x = rng.uniform(-1, 1, N_).astype(np.float32); o = np.zeros(int(SR * d), np.float32)
    for i in range(len(o)):
        j = i % N_; o[i] = x[j]; x[j] = ((1 - a) * x[j] + a * x[(j + 1) % N_]) * keep
    return o


def harpsi(m, d=1.1):
    """a quill-plucked string: bright, with the 4' octave above, and the jack's click"""
    o = _ks(hz(m), d, 0.12, 0.9975) + 0.35 * _ks(hz(m + 12), d, 0.1, 0.997)
    t = T(d)[:len(o)]
    o *= np.minimum(1, t / 0.001) * np.exp(-t / (d * 0.5))
    k = bp(noise(0.008), 2500, 9000) * env(T(0.008), 0.0002, 0.002); o[:len(k)] += 0.6 * k
    o[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    return bp(o, 60, 9000)


D2, A2, Bb2, C3, D3, F3, A3, Bb3, D4, E4, F4, G4, A4, Bb4, C5, Cs5, D5 = 38, 45, 46, 48, 50, 53, 57, 58, 62, 64, 65, 67, 69, 70, 72, 73, 74
B = 1.5                                                           # a bar, in seconds; a beat is 0.5
MUSIC = [
    # bar 1: the white book goes; the line falls with it
    (0.0, D3, 0.9), (0.0, D5, 0.7), (0.5, (F3, A3), 0.4), (0.5, A4, 0.6), (1.0, (F3, A3), 0.4), (1.0, F4, 0.6), (1.25, E4, 0.45),
    # bar 2: the flare takes beat 1; two notes as the new book comes down the pipe
    (B, D2, 0.9), (B + 0.5, (F3, A3), 0.35), (fr(50), G4, 0.5), (B + 1.0, (F3, A3), 0.35), (fr(62), A4, 0.55),
    # bar 3: it lands; the first shove
    (2 * B, Bb2, 0.85), (2 * B, F4, 0.5), (fr(110), D5, 0.6), (2 * B + 1.0, (D3, F3), 0.35), (fr(120), C5, 0.5), (fr(130), Bb4, 0.5),
    # bar 4: the stall: one A, held, then nothing while he stares
    (3 * B, A2, 0.85), (3 * B, A4, 0.6),
    # bar 5: the run and the hit, up to the leading note
    (4 * B, A2, 0.8), (4 * B, E4, 0.5), (fr(194), G4, 0.55), (fr(212), (A3, Cs5), 0.75), (4 * B + 1.25, E4, 0.4),
]
for t0, m, g in MUSIC:
    for mm in (m if isinstance(m, tuple) else (m,)):
        add(harpsi(mm, 1.4 if mm < 48 else 1.0), t0, -0.15 if mm < 60 else 0.15, g * 0.55)


# ---------------------------------------------------------------- foley
def metal(amp, f0, tau=0.08, d=0.6):
    t = T(d); y = 0
    for m, a, k in ((1.0, 1.0, 1.0), (2.76, 0.55, 0.7), (5.4, 0.35, 0.45), (8.9, 0.2, 0.3)):
        y = y + a * np.sin(2 * np.pi * f0 * m * t + m) * env(t, 0.0005, tau * k)
    return amp * (y / 2.0 + rng.normal(0, 1, len(t)) * env(t, 0.0002, 0.002) * 0.5)


def thump(amp, f0=60, d=0.4):
    t = T(d); f = f0 + 60 * np.exp(-t * 30)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.003, d / 4.5)


def tok(amp, f0=420, d=0.12):
    """a heavy book on wood: a hollow knock"""
    t = T(d)
    y = np.sin(2 * np.pi * f0 * t) * env(t, 0.0005, 0.025) + 0.5 * np.sin(2 * np.pi * f0 * 2.3 * t) * env(t, 0.0005, 0.012)
    return amp * (y + bp(noise(d), 300, 3000) * env(t, 0.0003, 0.006) * 0.8)


def scrape(d, lo, hi, rise=1.0):
    """friction: noise through a band that brightens as it goes"""
    x = noise(d); t = T(d)
    a = bp(x, lo, hi) * (0.4 + 0.6 * (t / d) ** rise) * np.sin(np.pi * np.minimum(t / d * 1.05, 1)) ** 0.6
    g = (rng.uniform(0, 1, len(t)) < 120 / SR).astype(np.float32)                 # the grain of the surface
    return a * (0.7 + 1.2 * np.convolve(g, np.exp(-np.arange(200) / 40), "same"))


def creak(d, f0, f1):
    y, t = glide(f0, f1, d)
    g = (rng.uniform(0, 1, len(t)) < 180 / SR).astype(np.float32)
    g = np.convolve(g, np.exp(-np.arange(int(0.005 * SR)) / (0.0015 * SR)), "same")
    return bp(y * (0.2 + 1.8 * g), 250, 3500) * np.sin(np.pi * t / d)


def ratchet(d, rate):
    o = np.zeros(int(d * SR), np.float32)
    for k in range(int(d * rate)):
        c = tok(0.5, 1900 + rng.uniform(-100, 100), 0.03); i = int(k / rate * SR); o[i:i + len(c)] += c[:len(o) - i]
    return o


def whoomph(d=1.2):
    t = T(d)
    return bp(noise(d), 60, 900) * env(t, 0.03, 0.35)


def grunt():
    """his effort: a short, closed-mouth push"""
    d = 0.32; t = T(d); f = 110 + 25 * np.sin(np.pi * t / d)
    v = np.sin(2 * np.pi * np.cumsum(f) / SR); v = np.sign(v) * np.abs(v) ** 0.6
    return bp(v + 0.4 * noise(d), 150, 1800) * np.sin(np.pi * t / d) ** 1.4


# the white book goes
add(creak(0.2, 300, 220), fr(0), 0.3, 0.25)                                       # tipping on the shelf's corner
add(tok(0.9, 380), fr(11), 0.35, 0.6); add(metal(0.5, 900, 0.06, 0.3), fr(11), 0.35, 0.3)   # onto the brass
add(scrape(33 / FPS, 1200, 5500, 1.6), fr(11), 0.3, 0.22)                           # down the trough, faster and faster
add(whoomph(), fr(46), 0.2, 0.9); add(thump(1.0, 42, 0.7), fr(47), 0.2, 0.7)        # into the fire
for k in range(14): add(tok(0.25, rng.uniform(1500, 3200), 0.02), fr(47 + rng.uniform(0, 30)), 0.2 + rng.uniform(-0.2, 0.2), 0.3)   # sparks

# the new book: knocks on the crown, rattles down the pipe, lands in the funnel, gulps down the neck, out of the spout
y, t = glide(1900, 900, 0.4); add(y * np.sin(np.pi * t / 0.4) ** 1.5, fr(32), 0.25, 0.05)     # falling
add(tok(0.9, 300, 0.15), fr(45), 0.25, 0.5)                                       # through the crown
for i, c in enumerate((48, 51, 54, 57)): add(metal(0.6, 700 - 70 * i, 0.05, 0.25), fr(c), 0.25 - 0.06 * i, 0.3)
add(thump(0.8, 70, 0.3), fr(62), 0.0, 0.5); add(tok(0.5, 520), fr(62), 0.0, 0.35)
add(scrape(0.25, 2000, 7000, 0.5), fr(63), 0.0, 0.12)                             # the books in the funnel rustle
for c, f0 in ((72, 180), (80, 140)):                                              # a gulp down the neck
    yy, tt = glide(f0, f0 * 0.55, 0.22); add(bp(yy, 60, 900) * env(tt, 0.01, 0.08), fr(c), 0.0, 0.45)
add(metal(0.8, 1100, 0.05, 0.3), fr(88), -0.05, 0.4)                              # the spout's clack
add(scrape(22 / FPS, 400, 2500, 0.5), fr(88), -0.05, 0.15)                        # sliding out
add(tok(1.0, 360), fr(110), -0.05, 0.6)                                           # lands
for c, a in ((113, 0.4), (116, 0.2)): add(tok(a, 420), fr(c), -0.05, 0.5)

# the wheel and the rod
add(creak(1.2, 260, 200), fr(8), -0.15, 0.18); add(thump(0.5, 80, 0.2), fr(96), -0.15, 0.3)   # carried home, comes to rest
add(creak(0.7, 230, 290), fr(121), -0.15, 0.22); add(scrape(0.7, 500, 3000, 0.7), fr(121), 0.0, 0.16)   # the first shove
add(thump(0.9, 75, 0.3), fr(142), 0.0, 0.55); add(tok(0.7, 330), fr(142), 0.0, 0.5)   # the dead stop
for c in (164, 174, 183): add(tok(0.6, 400), fr(c), 0.35, 0.45)                   # the white book rocks back down
add(ratchet(0.2, 45), fr(150), -0.15, 0.4)                                        # he jerks the ram back
add(ratchet(0.3, 30), fr(184), -0.15, 0.3)                                        # draws it back further
add(grunt(), fr(195), -0.2, 0.5)
add(creak(0.5, 240, 330), fr(196), -0.15, 0.25)
add(thump(1.0, 62, 0.45), fr(212), 0.05, 0.8); add(tok(1.0, 300, 0.15), fr(212), 0.05, 0.7)   # the hit
for j in range(1, 6): add(tok(0.5 - 0.05 * j, 380 + 25 * j), fr(212 + 1.4 * j), 0.05 + 0.06 * j, 0.45)   # down the row

# the fire: a crackle bed that roars up on the flare
frs = np.arange(0, TL.N + 1, 0.25); fl = np.array([TL.flare(c) for c in frs])
ts = np.arange(n) / SR * FPS
lvl = np.interp(ts, frs, fl)
roar = bp(rng.normal(0, 1, n).astype(np.float32), 50, 500) * (0.25 + 1.2 * lvl)
crk = (rng.uniform(0, 1, n) < (8 + 40 * lvl) / SR).astype(np.float32) * rng.uniform(0.3, 1, n).astype(np.float32)
crk = bp(np.convolve(crk, np.exp(-np.arange(120) / 25), "same").astype(np.float32), 900, 7000)
add_bed((roar * 0.5 + crk * 1.4).astype(np.float32), 0.25, 0.25)

# ---------------------------------------------------------------- a stone room over all three cycles, so tails wrap
ir_t = T(0.9); rev = np.zeros_like(buf)
for ch in range(2):
    ir = (rng.normal(0, 1, len(ir_t)) * np.exp(-ir_t / 0.22)).astype(np.float32); ir[:int(SR * 0.012)] = 0
    nf = 1 << int(np.ceil(np.log2(len(buf) + len(ir))))
    full = np.fft.irfft(np.fft.rfft(buf[:, ch], nf) * np.fft.rfft(ir, nf), nf)
    rev[:, ch] = full[:len(buf)]; rev[:len(full) - len(buf), ch] += full[len(buf):][:len(buf)]
rev /= max(np.abs(rev).max(), 1e-9)
mix = buf / np.abs(buf).max() * 0.8 + rev * 0.14


def save(name, a):
    with wave.open(name, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def load(name):
    with wave.open(name, "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768


os.makedirs(OUT, exist_ok=True)
GAIN = os.environ.get("GAIN", "10"); LIM = os.environ.get("LIM", "0.8")
save(OUT + "/raw3.wav", mix / np.abs(mix).max() * 0.5)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", OUT + "/raw3.wav", "-af",
                "highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled" % (GAIN, LIM),
                OUT + "/lim3.wav"], check=True)
x = load(OUT + "/lim3.wav")
print("cycles 2 and 3 equal: %.5f" % float(np.abs(x[n:2 * n] - x[2 * n:3 * n]).max()))
mid = x[n:2 * n].copy()
print("wrap step: %.4f" % float(np.abs(mid[0] - mid[-1]).max()))
save(OUT + "/archive.wav", mid); save(OUT + "/archive_x3.wav", np.concatenate([mid, mid, mid]))
