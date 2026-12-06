#!/usr/bin/env python3
"""COFFEE FIX.: the sound, cut to the same clock as the picture (timeline.py).

  music   a clockwork waltz on a celesta (a music box), 3/4 at 120 BPM: sleepy while the coffee goes in; from the first
          hammer stroke every strike is also a note, climbing a D major arpeggio as the strikes go from beats to
          thirty-seconds; the bell at 12 ends it on the chord; dead silence at the crash; two notes bring it back into
          the D of frame 0
  foley   the pour and the last drop, the arm's whirr, three gulps, the coffee gurgling up the glass tube, the valve's
          click, the eye's click, the smiths' slurp, anvil clangs with sparks, the clock ticking faster and faster,
          the striker and the bell, the smoking head's hiss, the drop on the gear, two snores, and under it all the
          machine's big gear ticking
Written over three cycles with the middle kept; a look-ahead limiter over all three; loudness measured after AAC.

    python3 src/sound.py        # build/coffee.wav and build/coffee_x3.wav
"""
import os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL

SR = 48000; FPS = 30
L = TL.N / FPS
n = int(round(L * SR))
buf = np.zeros((3 * n, 2), np.float32)
rng = np.random.default_rng(31)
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



# ---------------------------------------------------------------- music: a celesta (music box)
def hz(m): return 440.0 * 2 ** ((m - 69) / 12.0)


def celesta(m, d=1.2, bright=1.0):
    """struck steel bars: a pure fundamental, a quick metallic overtone, a soft hammer"""
    t = T(d); f = hz(m)
    y = np.sin(2 * np.pi * f * t) * env(t, 0.002, d * 0.35) + 0.35 * bright * np.sin(2 * np.pi * f * 4.0 * t) * env(t, 0.001, 0.05)
    y += 0.12 * np.sin(2 * np.pi * f * 2 * t) * env(t, 0.002, d * 0.2)
    y[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    return y.astype(np.float32)


D3, A3, D4, Fs4, A4, B4, Cs5, D5, E5, Fs5, G5, A5, B5, D6 = 50, 57, 62, 66, 69, 71, 73, 74, 76, 78, 79, 81, 83, 86
# sleepy: the coffee goes in
for t0, m, g in ((0.0, D5, 0.8), (0.0, D3, 0.5), (0.5, A4, 0.5), (1.0, Fs4, 0.5), (1.5, G5 - 12, 0.5), (1.5, A3, 0.4),
                 (2.0, Fs4, 0.45), (2.5, E5 - 12, 0.45), (3.0, A4, 0.5), (3.0, D3, 0.4), (3.5, B4 - 12, 0.0)):
    if g: add(celesta(m, 1.4), t0, 0.1, g * 0.5)
# the overclock: each hammer stroke is a note, up the arpeggio; the bass keeps the waltz
ARP = [D5, Fs5, A5, D6, A5, Fs5]
for i, s in enumerate(TL.STRIKES[:-1]):
    add(celesta(ARP[i % len(ARP)] + 12 * (i // 12), 0.5, 1.3), fr(s), 0.2 * (1 if i % 2 else -1), 0.38 + 0.2 * i / len(TL.STRIKES))
for b in np.arange(64, 165, 15):
    add(celesta(D3 if int((b - 64) / 15) % 3 == 0 else A3, 0.8, 0.5), fr(b), -0.15, 0.4)
for m in (D4, Fs4, A4, D5): add(celesta(m, 2.0) * np.clip((11 / 30 + 0.06 - T(2.0)) / 0.06, 0, 1), fr(165), 0.0, 0.45)
# back in: two notes into the D of frame 0
add(celesta(A4, 1.0), fr(206), 0.1, 0.35); add(celesta(Cs5, 1.0), fr(216), 0.1, 0.4)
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



def tick(amp, f0=2600):
    return tok(amp, f0, 0.03)


def gurgle(d, f0, f1):
    """liquid: bubbles rising in pitch"""
    o = np.zeros(int(d * SR), np.float32); k = 0.0
    while k < d - 0.05:
        f = f0 + (f1 - f0) * k / d + rng.uniform(-60, 60); bt = T(0.04)
        b = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.6 * bt / 0.04)) / SR) * env(bt, 0.002, 0.012)
        i = int(k * SR); o[i:i + len(b)] += b[:len(o) - i]; k += rng.uniform(0.025, 0.07)
    return o


def snore(d=1.1):
    t = T(d); f = 70 + 15 * np.sin(np.pi * t / d)
    v = np.sin(2 * np.pi * np.cumsum(f) / SR); v = np.sign(v) * np.abs(v) ** 0.4
    return bp(v * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * t)) + 0.5 * noise(d), 80, 1400) * np.sin(np.pi * t / d) ** 1.5


# the pour: from the spout into the goblet, the last drop
add(bp(noise(0.75), 900, 5000) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * T(0.75))) * env(T(0.75), 0.03, 0.5), fr(221), -0.3, 0.35)
add(gurgle(0.7, 500, 900), fr(0), -0.25, 0.25)
add(tok(0.4, 1500, 0.06), fr(27), -0.25, 0.4)
add(creak(0.5, 300, 240), fr(22), -0.35, 0.15)                                    # the pot tips back
y_, t_ = glide(180, 260, 0.35); add(bp(y_, 100, 2000) * np.sin(np.pi * t_ / 0.35) * 0.3, fr(16), -0.2, 0.25)   # the arm's whirr
for c0 in (27, 35, 43):                                                           # three gulps
    y_, t_ = glide(220, 110, 0.18); add(bp(y_, 60, 900) * env(t_, 0.01, 0.07), fr(c0), 0.0, 0.6)
add(gurgle(0.8, 350, 1100), fr(34), 0.15, 0.3)                                    # up the glass tube
add(metal(0.6, 1800, 0.03, 0.15), fr(43), 0.1, 0.35)                              # the valve
add(tick(0.6, 3200), fr(50), 0.05, 0.4); add(metal(0.7, 2400, 0.05, 0.25), fr(64), 0.05, 0.35)   # the eye: click, then ping
add(bp(noise(0.25), 1500, 6000) * env(T(0.25), 0.02, 0.08), fr(58), 0.1, 0.25)   # the smiths slurp
# the frenzy: anvil strikes, clock ticks that run away, the head hissing
for i, s in enumerate(TL.STRIKES[:-1]):
    add(metal(0.9, 900 + 25 * (i % 3), 0.06, 0.35), fr(s), 0.15 * (1 if i % 2 else -1), 0.45)
    for k in range(4): add(tok(0.15, rng.uniform(3000, 6000), 0.015), fr(s + rng.uniform(0, 4)), 0.2, 0.25)
last = 0.0
for c0 in np.arange(64, 165, 0.25):
    h = TL.hand(c0)
    if h - last >= 30: add(tick(0.35, 2400), fr(c0), 0.25, 0.3); last = h
add(bp(noise(1.6), 2000, 8000) * np.minimum(1, T(1.6) / 0.6), fr(128), 0.3, 0.06)
add(creak(0.2, 500, 700), fr(158), 0.2, 0.2)                                      # the striker lifts
bt = T(3.0); bell = sum(a_ * np.sin(2 * np.pi * 620 * m_ * bt) * np.exp(-bt / (1.6 / m_)) for m_, a_ in ((1, 1), (2.0, 0.5), (2.76, 0.4), (5.4, 0.2)))
cut = np.clip((11 / 30 + 0.06 - bt) / 0.06, 0, 1)                         # the crash cuts it dead
add(bell * cut * 0.5, fr(165), 0.2, 0.7)
for m in ():
    pass
# the crash, then sleep; the machine never stops ticking
add(thump(0.6, 70, 0.3), fr(176), 0.0, 0.5)
add(snore(), fr(184), 0.0, 0.3); add(snore(1.0), fr(208) - 0.3, 0.0, 0.22)
add(tok(0.5, 1400, 0.05), fr(80), -0.3, 0.35)                                     # the drop on the gear
for c0 in np.arange(0, TL.N, 5): add(tick(0.25, 1800), fr(c0), -0.4, 0.18)
# ---------------------------------------------------------------- a small room over all three cycles, so tails wrap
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
GAIN = os.environ.get("GAIN", "8"); LIM = os.environ.get("LIM", "0.8")
save(OUT + "/raw3.wav", mix / np.abs(mix).max() * 0.5)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", OUT + "/raw3.wav", "-af",
                "highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled" % (GAIN, LIM),
                OUT + "/lim3.wav"], check=True)
x = load(OUT + "/lim3.wav")
print("cycles 2 and 3 equal: %.5f" % float(np.abs(x[n:2 * n] - x[2 * n:3 * n]).max()))
mid = x[n:2 * n].copy()
print("wrap step: %.4f" % float(np.abs(mid[0] - mid[-1]).max()))
save(OUT + "/coffee.wav", mid); save(OUT + "/coffee_x3.wav", np.concatenate([mid, mid, mid]))
