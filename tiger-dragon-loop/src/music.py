#!/usr/bin/env python3
"""The loop's sound: 6.0 s, four bars of 4/4 at 160 BPM (one bar = 1.5 s = 45 frames at 30 fps),
so every hit lands on a bar line the picture already accents.

Written over three cycles with the middle one kept, so the gong and reverb tails cross the seam
(docs/rules-loops.md S2). The noise beds are tiled from one 6 s buffer, not generated for the whole
length, or the middle slice would not match its own ends. Prints the sample step at the wrap.

    python3 src/music.py [--out build]
"""
import argparse
import os
import wave

import numpy as np

SR = 48000
DUR = 6.0
BAR = 1.5
L = int(DUR * SR)
rng = np.random.default_rng(17)
DRIVE = float(os.environ.get('DRIVE', 1.2))
HIT = float(os.environ.get('HIT', 0.80))      # the struck sounds
BED = float(os.environ.get('BED', 1.00))      # the sustained drone


def env(t, a, tau):
    return np.minimum(1, t / max(a, 1e-6)) * np.exp(-t / tau)


def T(d):
    return np.arange(int(d * SR)) / SR


def gong(f, amp, dur=5.0):
    """Inharmonic partials, long tail - it will wrap over the seam."""
    t = T(dur)
    parts = [(1.0, 1.00, 3.2), (1.52, 0.55, 2.3), (2.14, 0.40, 1.7),
             (2.76, 0.28, 1.2), (3.41, 0.20, 0.9), (4.52, 0.14, 0.6)]
    s = sum(a * np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6)) * env(t, 0.004, tau)
            for r, a, tau in parts)
    shim = rng.normal(0, 1, len(t)) * env(t, 0.002, 0.12) * 0.25
    return amp * (s + shim)


def taiko(amp, f0=118.0, dur=1.1):
    """A struck drum: the pitch drops, the skin rings, the stick clicks."""
    t = T(dur)
    f = f0 * np.exp(-t * 7.5) + 46
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.001, 0.19)
    skin = np.sin(2 * np.pi * 196 * t) * env(t, 0.001, 0.05) * 0.28
    stick = rng.normal(0, 1, len(t)) * env(t, 0.0005, 0.012) * 0.5
    return amp * (body + skin + stick)


def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x)
    p = 0.0
    for k in range(len(x)):
        p = (1 - a) * x[k] + a * p
        y[k] = p
    return y


def bed():
    """One 6 s buffer, tiled: the drone and the shimmer. Every frequency and every LFO fits a
    whole number of times into 6 s, so the tile has no join of its own."""
    t = np.arange(L) / SR
    swell = 0.5 + 0.5 * np.sin(2 * np.pi * t / DUR - np.pi / 2)          # one swell per loop
    pulse = 0.5 + 0.5 * np.sin(2 * np.pi * 4 * t / DUR - np.pi / 2)      # one per bar
    drone = (np.sin(2 * np.pi * 55.0 * t) * 0.50 +                       # A1
             np.sin(2 * np.pi * 82.5 * t) * 0.30 +                       # E2
             np.sin(2 * np.pi * 110.0 * t) * 0.16 * swell +              # A2, comes and goes
             np.sin(2 * np.pi * 164.0 * t) * 0.05 * pulse)
    drone *= 0.30 + 0.22 * swell
    n = rng.normal(0, 1, L)
    shim = lp(n, 5200) - lp(n, 2100)                                     # a metal hiss
    pan = 0.5 + 0.5 * np.sin(2 * np.pi * t / DUR)                        # travels with the glint
    return drone, shim / (np.abs(shim).max() + 1e-9) * 0.085 * (0.35 + 0.65 * swell), pan


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    ev = []                                                              # (time in the cycle, samples)
    ev.append((0.0, gong(58.0, 0.62)))                                   # the bell that opens the turn
    ev.append((0.0, taiko(0.85)))
    for b, g in ((1, 0.40), (2, 0.62), (3, 0.40)):                       # strong, soft, medium, soft
        ev.append((b * BAR, taiko(g)))
    for b in range(4):                                                   # off-beat, half a bar later
        ev.append((b * BAR + BAR / 2, taiko(0.17, f0=150.0, dur=0.5)))
    ev.append((2 * BAR, gong(87.0, 0.26, 3.0)))                          # the second beast answers

    ev = [(t0, s * HIT) for t0, s in ev]
    buf = np.zeros(3 * L)
    for cyc in range(3):
        for t0, s in ev:
            i = int((cyc * DUR + t0) * SR)
            n = min(len(s), len(buf) - i)
            buf[i:i + n] += s[:n]

    drone, shim, pan = bed()
    tiled_d, tiled_s, tiled_p = np.tile(drone, 3), np.tile(shim, 3), np.tile(pan, 3)
    mono = buf + tiled_d * BED

    ir_t = np.arange(int(1.8 * SR)) / SR                                 # hall, so tails cross the seam
    ir = rng.normal(0, 1, len(ir_t)) * np.exp(-ir_t / 0.55)
    ir[0] = 0
    ir /= np.abs(ir).sum() / 6.0
    n2 = len(mono) + len(ir)
    wet = np.fft.irfft(np.fft.rfft(mono, n2) * np.fft.rfft(ir, n2))[:len(mono)]
    mono = mono + 0.40 * wet

    left = mono + tiled_s * (1.0 - tiled_p)
    right = mono + tiled_s * tiled_p
    dl = int(0.011 * SR)                                                 # a little width
    st = np.stack([left, np.roll(right, dl) * 0.92 + right * 0.08], 1)[L:2 * L]
    st /= np.abs(st).max()
    # Loudness: a memoryless soft saturator, never a compressor or loudnorm. Anything with a
    # time constant rides the gain and would make the loop's first and last second differ.
    st = np.tanh(DRIVE * st) / np.tanh(DRIVE)
    st /= np.abs(st).max() / 0.77   # under the target: AAC overshoots on encode

    pcm = (st * 32767).astype(np.int16)
    for name, data in (("emblem_loop.wav", pcm), ("emblem_loop_x3.wav", np.concatenate([pcm] * 3))):
        with wave.open(os.path.join(out_dir, name), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(data.tobytes())
    print("music: %.2f s, wrap step %.4f" % (DUR, float(np.abs(st[0] - st[-1]).max())))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build")
    main(ap.parse_args().out)
