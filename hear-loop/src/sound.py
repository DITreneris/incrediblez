#!/usr/bin/env python3
"""DID YOU HEAR?: the sound, cut to the same clock as the picture (timeline.py).

  music   a pizzicato waltz, 3/4 at 120 BPM, one bar per story beat:
          1 sly tiptoe, a rest where she falls   2 one low "bom" on the thump
          3 running eighths in the wheel         4 a rising scale, a note per pull up the hair
          5 the tiptoe again, ending on the leading note so the loop pulls back into bar 1
  voice   "psst-psst" noise consonants on her two mouth shapes, a squeak for "!", a "whoa" on the slip,
          an "ai!" when her hands slip on the hair, breath puffs when she pants
  foley   heel "brup" on the skid, "ting" as her hand grabs the band, a falling whistle, the thump,
          sneaker patter and the wheel's whirr, the hair's "dzing" as she catches it and its "brrng"
          when she lets go, and the piercing creaking at the turn of every swing above 1.5 degrees

Accents sit on the picture's frame, not on the grid. Written over three cycles with the middle kept;
a look-ahead limiter over all three; loudness measured after AAC (docs/rules-loops.md, section 8).

    python3 src/sound.py        # build/hear.wav and build/hear_x3.wav
"""
import os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL

SR = 48000; FPS = 30
L = TL.N / FPS
n = int(round(L * SR))
buf = np.zeros((3 * n, 2), np.float32)
rng = np.random.default_rng(23)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build")


def T(d): return np.arange(int(d * SR)) / SR
def env(t, a, tau): return np.minimum(1, t / max(a, 1e-6)) * np.exp(-t / tau)
def fr(c): return (c % TL.N) / FPS                              # frame -> loop time


def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x)).astype(np.float32)


def add(sig, t, pan=0.0, g=1.0):
    """A mono signal at loop time t in all three cycles, by sample; tails wrap."""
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


# ---------------------------------------------------------------- music: pizzicato strings
def hz(m): return 440.0 * 2 ** ((m - 69) / 12.0)


def pizz(m, d=0.42, bright=0.5):
    """a plucked string (Karplus-Strong), short and dry"""
    N_ = max(2, int(SR / hz(m))); x = rng.uniform(-1, 1, N_).astype(np.float32); o = np.zeros(int(SR * d), np.float32)
    a = 0.5 - 0.3 * bright
    for i in range(len(o)):
        j = i % N_; o[i] = x[j]; x[j] = ((1 - a) * x[j] + a * x[(j + 1) % N_]) * 0.994
    t = T(d)[:len(o)]
    o *= np.minimum(1, t / 0.002) * np.exp(-t / (d * 0.45))
    tail = np.linspace(1, 0, int(0.01 * SR)); o[-len(tail):] *= tail
    return bp(o, 45, 5200)


def thump(amp, f0=60, d=0.4):
    t = T(d); f = f0 + 60 * np.exp(-t * 30)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.003, d / 4.5)


D2, F2, A2, Cs3, D3, E3, F3, G3, A3, Bb3, Cs4, D4, F4, A4 = 38, 41, 45, 49, 50, 52, 53, 55, 57, 58, 61, 62, 65, 69
PULL_F = (138, 142, 148, 152, 165, 169, 175, 179)                # her pulls up the hair (timeline.PULLS)
MUSIC = [
    # bar 1: tiptoe; beat 3 is left empty - that is where her heel goes
    (0.0, D2, 0.9), (0.0, D3, 0.5), (0.5, (F3, A3), 0.45), (fr(20), D4, 0.55),
    # bar 2: one low "bom" on the thump, then almost nothing
    (fr(54), D2 - 12, 1.0), (fr(54), D2, 0.9), (2.5, A2, 0.5),
    # bar 3: running eighths with her feet, a breath in the air, the catch
    (2.75, D3, 0.6), (3.0, F3, 0.7), (3.25, A3, 0.6), (3.5, F3, 0.65), (3.75, D3, 0.6), (fr(124), A4, 0.7),
    # bar 4: a note per pull; the slip drops out of the scale; then on up
    *[(fr(f), m, 0.6 + 0.04 * i) for i, (f, m) in enumerate(zip(PULL_F, (D3, E3, F3, G3, A3, Bb3, Cs4, D4)))],
    (fr(161), Cs3, 0.7),
    # bar 5: lands, tiptoes back; A then C sharp leave the door open for the D on frame 0
    (fr(196), (D3, A3), 0.75), (7.0, A2, 0.7), (7.25, Cs3, 0.6),
]
for t0, m, g in MUSIC:
    for mm in (m if isinstance(m, tuple) else (m,)):
        low = mm < 40
        add(pizz(mm, 0.6 if low else 0.42, 0.3 if low else 0.6), t0, -0.1 if mm < 55 else 0.1, g * 0.8)
add(thump(1.0, 48, 0.5), fr(54), 0, 0.9)                          # the "bom" has a body

# ---------------------------------------------------------------- her voice
def psst(long=False):
    d = 0.11 if long else 0.055
    x = bp(noise(d), 3200, 9500) * env(T(d), 0.004, d / (2.2 if long else 3))
    if not long:                                                 # the "p": a tiny pop in front
        p = bp(noise(0.012), 900, 4000) * env(T(0.012), 0.0005, 0.003); x[:len(p)] += p * 0.8
    return x


for c in range(TL.N):                                            # one consonant per mouth shape (every 3 frames)
    u = (c - 214) % TL.N
    if (u < 20 and u % 3 == 0) or (15 <= c < 20 and (c - 15) % 3 == 0):
        add(psst(long=(u // 3) % 2 == 1), fr(c), 0.25, 0.5)


def squeak(f0, f1, d, vib=0.0):
    y, t = glide(f0, f1, d)
    y = y + 0.35 * np.sin(2 * np.pi * np.cumsum(2 * (f0 + (f1 - f0) * t / d)) / SR)
    return y * env(t, 0.006, d / 2.2) * (1 + vib * np.sin(2 * np.pi * 28 * t))


def breath(d, lo=500, hi=3200): return bp(noise(d), lo, hi) * np.sin(np.pi * T(d) / d) ** 1.5


add(squeak(1100, 2100, 0.13), fr(20), 0.2, 0.42)                 # "!"
add(squeak(1500, 1900, 0.07), fr(24), 0.2, 0.25)                 # "hup": the hop
add(squeak(1700, 650, 0.24, 0.25), fr(32), 0.15, 0.4)            # "whoa": the heel goes
add(squeak(1300, 2500, 0.10), fr(158), 0.0, 0.42)                # "ai!": hands slip on the hair
for i, c in enumerate(PULL_F): add(squeak(800 + 25 * i, 950 + 25 * i, 0.05), fr(c), 0.0, 0.16)   # effort
for c in (68, 74, 80, 206, 209):                                 # out of breath: in, out
    add(breath(0.10, 900, 4200), fr(c), 0.1, 0.22); add(breath(0.13, 400, 2400), fr(c + 3), 0.1, 0.28)

# ---------------------------------------------------------------- foley
def metal(amp, f0, tau=0.08, d=0.6):
    t = T(d); y = 0
    for m, a, k in ((1.0, 1.0, 1.0), (2.76, 0.55, 0.7), (5.4, 0.35, 0.45), (8.9, 0.2, 0.3)):
        y = y + a * np.sin(2 * np.pi * f0 * m * t + m) * env(t, 0.0005, tau * k)
    return amp * (y / 2.0 + rng.normal(0, 1, len(t)) * env(t, 0.0002, 0.002) * 0.5)


def tap(amp, hi=1800):
    return amp * (bp(noise(0.05), 180, hi) * env(T(0.05), 0.0005, 0.009) + thump(0.5, 120, 0.08)[:int(0.05 * SR)])


def brup():
    """rubber on metal: a rough, falling squeal"""
    y, t = glide(620, 260, 0.2, 0.7)
    return np.sign(y) * np.abs(y) ** 0.5 * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 46 * t))) * env(t, 0.004, 0.09)


def creak(amp):
    """the piercing: a dry little metal squeak"""
    d = 0.11; y, t = glide(rng.uniform(1500, 1900), rng.uniform(1900, 2400), d)
    g = (rng.uniform(0, 1, len(t)) < 260 / SR).astype(np.float32)
    g = np.convolve(g, np.exp(-np.arange(int(0.004 * SR)) / (0.001 * SR)), "same")
    return amp * bp(y * (0.3 + 1.6 * g), 1200, 6000) * np.sin(np.pi * t / d)


def whoosh(d, lo=300, hi=2500):
    x = noise(d); t = T(d)
    return bp(x, lo, hi) * np.sin(np.pi * t / d) ** 2


def string(f0, d, bend=0.0, trem=0.0):
    """a hair pulled tight and let ring: plucked, with a bend down and (released) a fast flutter"""
    N_ = int(SR / f0); x = rng.uniform(-1, 1, N_).astype(np.float32); o = np.zeros(int(SR * d), np.float32)
    for i in range(len(o)):
        j = i % N_; o[i] = x[j]; x[j] = (0.6 * x[j] + 0.4 * x[(j + 1) % N_]) * 0.997
    t = T(d)[:len(o)]
    if bend:                                                     # resample for the bend
        ph = np.cumsum(1 - bend * (1 - np.exp(-t / 0.06))); o = np.interp(ph, np.arange(len(o)), o).astype(np.float32)
    o *= np.minimum(1, t / 0.002) * np.exp(-t / (d * 0.35))
    if trem: o *= 0.55 + 0.45 * np.cos(2 * np.pi * trem * t)
    return bp(o, 150, 6000)


add(tap(0.6), fr(29), 0.2, 0.5); add(metal(0.3, 1500, 0.03, 0.2), fr(29), 0.2, 0.3)          # lands on her heel
add(brup(), fr(31), 0.2, 0.5)                                                                  # the skid
add(metal(1.0, 2350, 0.16, 0.9), fr(37), 0.15, 0.55); add(tap(0.4), fr(37), 0.15, 0.3)        # "ting": the grab
y, t = glide(2100, 700, 0.17); add(y * np.sin(np.pi * t / 0.17) ** 1.2, fr(49), 0.0, 0.16)   # falling whistle
add(thump(1.0, 62, 0.45), fr(54), 0.0, 0.8); add(metal(0.8, 410, 0.12, 0.8), fr(54), 0.0, 0.45)   # the thump
add(tap(0.5, 900), fr(54), 0.0, 0.5)
for c in (84, 90, 96, 104):                                                                    # sneakers in the wheel
    add(tap(0.5), fr(c), -0.05, 0.42); add(squeak(2600, 3000, 0.03), fr(c) + 0.01, -0.05, 0.07)
add(tap(0.4), fr(110), 0.1, 0.3); add(tap(0.6), fr(114), 0.1, 0.45)                            # crouch, push off
add(whoosh(0.33), fr(114), 0.0, 0.3)                                                           # through the air
add(string(520, 0.7, bend=0.05), fr(124), -0.05, 0.6)                                          # "dzing": the catch
for i, c in enumerate(PULL_F): add(string(700 + 60 * i, 0.12), fr(c), -0.05, 0.12)             # the hair takes each pull
add(string(390, 0.5, bend=0.08), fr(161), -0.05, 0.55)                                         # the slip's hard stop
add(whoosh(0.27, 400, 3000), fr(188), 0.1, 0.22)                                               # swings onto the top
add(tap(0.7), fr(196), 0.2, 0.55); add(metal(0.5, 1250, 0.05, 0.3), fr(196), 0.2, 0.35)        # "tak": lands on top
add(string(165, 0.75, bend=0.03, trem=7.5), fr(196) + 0.02, -0.1, 0.5)                         # "brrng": the hair let go
for c in (200, 204): add(tap(0.35), fr(c), 0.2, 0.3)                                           # two tired steps

# the wheel: a soft whirr with the spin's own speed, and a rivet ticking past
frs = np.arange(0, TL.N + 1, 0.25)
spin = np.array([TL.spin(c) for c in frs]); swing = np.array([TL.swing(c) for c in frs])
ts = np.arange(n) / SR * FPS
spd = np.interp(ts, frs, np.gradient(spin, frs))                 # degrees per frame
whirr = bp(rng.normal(0, 1, n).astype(np.float32), 350, 1400) * np.clip(spd / 22, 0, 1) ** 0.8
add_bed(whirr.astype(np.float32), -0.05, 0.2)
for k in range(1, 9):                                            # a rivet passes every 45 degrees
    i = int(np.argmax(spin >= 45 * k)); add(metal(0.25, 3100, 0.012, 0.08), frs[i] / FPS, -0.05, 0.2)

# the piercing creaks at the turn of every swing above 1.5 degrees
ext = [i for i in range(1, len(swing) - 1) if abs(swing[i]) > 1.5 and abs(swing[i]) >= abs(swing[i - 1]) and abs(swing[i]) > abs(swing[i + 1])]
for i in ext: add(creak(min(1.0, abs(swing[i]) / 4)), frs[i] / FPS, 0.3, 0.3)
print("creaks at frames:", [round(float(frs[i]), 1) for i in ext])

# ---------------------------------------------------------------- a small room over all three cycles, so tails wrap
ir_t = T(0.5); rev = np.zeros_like(buf)
for ch in range(2):
    ir = (rng.normal(0, 1, len(ir_t)) * np.exp(-ir_t / 0.10)).astype(np.float32); ir[:int(SR * 0.008)] = 0
    nf = 1 << int(np.ceil(np.log2(len(buf) + len(ir))))
    full = np.fft.irfft(np.fft.rfft(buf[:, ch], nf) * np.fft.rfft(ir, nf), nf)
    rev[:, ch] = full[:len(buf)]; rev[:len(full) - len(buf), ch] += full[len(buf):][:len(buf)]
rev /= max(np.abs(rev).max(), 1e-9)
mix = buf / np.abs(buf).max() * 0.8 + rev * 0.10


def save(name, a):
    with wave.open(name, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def load(name):
    with wave.open(name, "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768


os.makedirs(OUT, exist_ok=True)
GAIN = os.environ.get("GAIN", "15"); LIM = os.environ.get("LIM", "0.8")
save(OUT + "/raw3.wav", mix / np.abs(mix).max() * 0.5)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", OUT + "/raw3.wav", "-af",
                "highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled" % (GAIN, LIM),
                OUT + "/lim3.wav"], check=True)
x = load(OUT + "/lim3.wav")
print("cycles 2 and 3 equal: %.5f" % float(np.abs(x[n:2 * n] - x[2 * n:3 * n]).max()))
mid = x[n:2 * n].copy()
print("wrap step: %.4f" % float(np.abs(mid[0] - mid[-1]).max()))
save(OUT + "/hear.wav", mid); save(OUT + "/hear_x3.wav", np.concatenate([mid, mid, mid]))
