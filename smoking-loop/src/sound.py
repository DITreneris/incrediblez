#!/usr/bin/env python3
"""LAST ONE: the sound, cut to the same clock as the picture (timeline.py). Pick B: close sound and a
lazy upright bass.

  - the drag: a dry suction hiss shaped by the bellows' own speed, the ember crackling harder as it
    flares, the leather creaking as the folds open, the rod whispering through its bearing
  - the brain: a wet squeeze and a short "pff" with each puff out of the cavity
  - the cough: mechanical - the bellows wheeze, a "khh" of air, the brass rattling on its pins
  - the caught glance: the bass chokes on the cough and leaves silence; only the ember ticks
  - the exhale: a broad push of air that slows
  - withdrawal: three shallow creaks, and the crank's ratchet clicking as it winds itself back
  - the snap: the ratchet lets go - a hard brass clack and a short spring - and the bass is back
  - the bass: a jazz waltz walk, 3/4 at 120 BPM, Fm | Fm | Bbm | C7 | C7, leading into the join

Written over three cycles with the middle kept; events placed by sample (round(t*SR) + k*n);
loudness from a look-ahead limiter over all three cycles, measured after AAC (rules-loops §8).

    python3 src/sound.py        # build/last_one.wav and build/last_one_x3.wav
"""
import os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL

SR = 48000
L = TL.N / TL.FPS
n = int(round(L * SR))
buf = np.zeros((3 * n, 2), np.float32)
rng = np.random.default_rng(17)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build")


def T(d): return np.arange(int(d * SR)) / SR
def env(t, a, tau): return np.minimum(1, t / max(a, 1e-6)) * np.exp(-t / tau)
def lt(u): return (u - TL.U0) % L                               # machine time -> loop time


def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x)).astype(np.float32)


def add(sig, t, pan=0.0, g=1.0):
    """A mono signal at loop time t in all three cycles, by sample; the third cycle's tail wraps."""
    sig = np.asarray(sig, np.float32) * g
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    i0 = int(round(t * SR))
    for k in range(3):
        i = i0 + k * n
        idx = (np.arange(len(sig)) + i) % (3 * n)
        buf[idx, 0] += sig * l; buf[idx, 1] += sig * r


def add_bed(sig, pan=0.0, g=1.0):
    """A whole-cycle signal (length n), the same in every cycle."""
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    for k in range(3):
        buf[k * n:(k + 1) * n, 0] += sig * l * g; buf[k * n:(k + 1) * n, 1] += sig * r * g


def curve(key):
    """A state value sampled at every audio sample of one cycle (periodic)."""
    fr = np.arange(0, TL.N, 0.25)
    v = np.array([TL.state(c)[key] for c in fr], np.float64)
    return np.interp(np.arange(n) / SR * TL.FPS, fr, v, period=TL.N).astype(np.float32)


lift = curve("lift"); ember = curve("ember")
speed = np.gradient(lift) * SR                                  # bellows per second
inn = np.clip(speed, 0, None); out = np.clip(-speed, 0, None)


def noise_bed(lo, hi, seed):
    x = np.random.default_rng(seed).normal(0, 1, n).astype(np.float32)
    return bp(x, lo, hi) / 0.3


# ---- the drag: suction, crackle, creak, bearing
hiss = noise_bed(1800, 7500, 1) * np.clip(inn / 1.2, 0, 1) ** 0.8
add_bed(hiss, 0.35, 0.10)
cr = np.zeros(n, np.float32)                                     # crackle: pops whose density follows the ember and the draw
pops = rng.uniform(0, 1, n) < (ember * (0.3 + 1.4 * np.clip(inn, 0, 1.5)) * 70 / SR + 4 / SR)
for i in np.where(pops)[0]:
    tt = T(0.012); s = rng.normal(0, 1, len(tt)) * env(tt, 0.0002, 0.0018) * rng.uniform(0.3, 1.0)
    j = min(len(s), n - i); cr[i:i + j] += s[:j]
add_bed(bp(cr, 1200, 9000), 0.45, 0.22)
leather = noise_bed(140, 900, 2)
grain = (np.random.default_rng(5).uniform(0, 1, n) < 180 / SR).astype(np.float32)
grain = np.convolve(grain, np.exp(-np.arange(int(0.012 * SR)) / (0.003 * SR)), "same")
creak = bp(leather * (0.4 + 2.5 * grain), 160, 1100) * np.clip(np.abs(speed) / 1.5, 0, 1) ** 0.7
add_bed(creak, -0.25, 0.16)
add_bed(noise_bed(3500, 9000, 6) * np.clip(np.abs(speed) / 2, 0, 1) * 0.5, -0.05, 0.05)   # rod in its bearing


# ---- brass sounds
def clack(amp, f0=900):
    t = T(0.5); y = 0
    for m, a, tau in ((1.0, 1.0, 0.08), (2.41, 0.6, 0.06), (3.93, 0.45, 0.04), (6.1, 0.3, 0.025)):
        y = y + a * np.sin(2 * np.pi * f0 * m * t + m) * env(t, 0.0005, tau)
    return amp * (y / 2.0 + rng.normal(0, 1, len(t)) * env(t, 0.0002, 0.003) * 0.8)


def ratchet(amp): return clack(amp, 2300) * 0.6


def spring(amp):
    t = T(0.35); f = 180 + 120 * np.exp(-t * 20)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.002, 0.09) * (1 + 0.6 * np.sin(2 * np.pi * 34 * t))


def thump(amp, f0=60):
    t = T(0.4); f = f0 + 60 * np.exp(-t * 30)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.003, 0.09)


# the crank winds back: a ratchet click every 12 degrees
uu = np.linspace(TL.COCK[0], TL.COCK[1], 4000)
ang = np.array([TL.crank_angle(u) for u in uu])
for k in range(1, int(ang.max() // 12) + 1):
    i = np.argmax(ang >= 12 * k)
    add(ratchet(0.5 + 0.4 * k / 12), lt(uu[i]), -0.4, 0.5)
# ... and lets go
snap_u = TL.COCK[1] + 0.06
add(clack(1.0, 760), lt(snap_u), -0.4, 0.9); add(spring(0.8), lt(snap_u) + 0.01, -0.3, 0.5)
add(thump(0.8, 70), lt(snap_u) + 0.02, 0, 0.6)


# ---- the brain: squeeze + pff
def squelch(amp):
    t = T(0.18); f = 420 * np.exp(-t * 14) + 110
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.004, 0.05) * (1 + 0.5 * rng.normal(0, 1, len(t)) * 0.3)


def pff(amp, dur=0.35):
    t = T(dur); x = rng.normal(0, 1, len(t)).astype(np.float32)
    return amp * bp(x, 500, 4200) * env(t, 0.006, dur / 4)


for p, _ in TL.PULSES:
    add(squelch(0.7), lt(p), 0.0, 0.5); add(pff(0.9), lt(p) + 0.03, -0.2, 0.32)

# ---- the cough, mechanical: wheeze, khh, brass rattle
c0 = lt(TL.COUGH)
t = T(0.45); wz = bp(rng.normal(0, 1, len(t)).astype(np.float32), 300, 2600)
wz *= env(t, 0.004, 0.08) * (1 + 0.8 * np.sin(2 * np.pi * 11 * t))
add(wz, c0, 0.0, 0.9); add(pff(1.0, 0.25), c0 + 0.005, 0.1, 0.55); add(thump(0.6, 80), c0, 0, 0.5)
for k in range(4): add(clack(0.35 * (0.7 ** k), 1250), c0 + 0.03 + 0.045 * k, -0.15, 0.35)

# ---- the exhale: a broad push that slows
ex = noise_bed(250, 5000, 8) * np.clip(out / 2.0, 0, 1) ** 0.7
add_bed(bp(ex, 200, 5500), 0.3, 0.22)


# ---- the bass: an upright, plucked (Karplus-Strong) with a finger thump
def hz(m): return 440.0 * 2 ** ((m - 69) / 12.0)


def upright(m, d):
    N_ = int(SR / hz(m)); x = rng.uniform(-1, 1, N_).astype(np.float32); o = np.zeros(int(SR * d), np.float32)
    for i in range(len(o)):
        o[i] = x[i % N_]; x[i % N_] = (0.32 * x[i % N_] + 0.68 * x[(i + 1) % N_]) * 0.9985
    t = T(d)[:len(o)]
    o *= np.minimum(1, t / 0.003) * np.exp(-t / (d * 0.9))
    th = thump(0.25, hz(m)); j = min(len(th), len(o)); o[:j] += th[:j]
    return bp(o, 35, 2200)


WALK = [41, 44, 48,  49, 48, 44,  34, 37, 41,  36, 40, 43,  46, 43, 40]   # Fm | Fm | Bbm | C7 | C7 (E -> F at the join)
cut_t, back_t = c0, lt(TL.EXHALE[0]) + 0.15                     # chokes on the cough, back after the glance
for k, m in enumerate(WALK):
    tk = k * 0.5 + (0.04 if k % 3 == 1 else 0.0)               # lazy: the 2 sits a hair behind
    if cut_t - 0.02 < tk < back_t: continue
    d = 0.62
    if tk < cut_t < tk + d: d = cut_t - tk + 0.01                # choked
    s = upright(m, d)
    tail = np.linspace(1, 0, min(len(s), int(0.012 * SR)))
    s[-len(tail):] *= tail
    add(s, tk, -0.05, 0.85 if k % 3 == 0 else 0.7)

# ---- a small room over the whole three-cycle buffer, so the tails wrap
ir_t = T(0.6); rev = np.zeros_like(buf)
for ch in range(2):
    ir = (rng.normal(0, 1, len(ir_t)) * np.exp(-ir_t / 0.12)).astype(np.float32); ir[:int(SR * 0.009)] = 0
    nf = 1 << int(np.ceil(np.log2(len(buf) + len(ir))))
    full = np.fft.irfft(np.fft.rfft(buf[:, ch], nf) * np.fft.rfft(ir, nf), nf)
    rev[:, ch] = full[:len(buf)]; rev[:len(full) - len(buf), ch] += full[len(buf):][:len(buf)]   # wrap
rev /= max(np.abs(rev).max(), 1e-9)
mix = buf / np.abs(buf).max() * 0.8 + rev * 0.12


def save(name, a):
    with wave.open(name, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def load(name):
    with wave.open(name, "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768


os.makedirs(OUT, exist_ok=True)
GAIN = os.environ.get("GAIN", "10"); LIM = os.environ.get("LIM", "0.62")
save(OUT + "/raw3.wav", mix / np.abs(mix).max() * 0.5)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", OUT + "/raw3.wav", "-af",
                "highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled" % (GAIN, LIM),
                OUT + "/lim3.wav"], check=True)
x = load(OUT + "/lim3.wav")
print("cycles 2 and 3 equal: %.5f" % float(np.abs(x[n:2 * n] - x[2 * n:3 * n]).max()))
mid = x[n:2 * n].copy()
print("wrap step: %.4f" % float(np.abs(mid[0] - mid[-1]).max()))
save(OUT + "/last_one.wav", mid); save(OUT + "/last_one_x3.wav", np.concatenate([mid, mid, mid]))
