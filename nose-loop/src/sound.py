#!/usr/bin/env python3
"""BREATHE: the sound, cut to the same clock as the picture (timeline.py).

  - breath: air through the nose, shaped by the lungs' own flow; in is thinner and higher, out
    lower and rounder. The three hitches are three short sucks of air, each a little higher.
  - the held breath: a thin whistle in the nostril, rising, under trembling hairs
  - the freeze: three frames of nothing at all
  - CHOO: a broadband burst with a low thump, the fan's brass leaves slapping shut, the machine's
    jolt, and the leaves rattling as they rebound
  - the machine: a soft brass tick twelve times a turn of the rotor, a leather creak as the lungs
    fold, and a low drone whose pitches fit a whole number of cycles into 7.5 s

Written over three cycles with the middle kept; loudness from a look-ahead limiter run over all
three (its gain repeats with the loop), then measured after AAC (docs/rules-loops.md section 8).

  B adds a quiet oboe (the most nasal of instruments) in G minor over the calm breaths: a few slow
    notes that stop half-way through the first hitch, as if the player held his breath too, leave
    the hold, the freeze and the sneeze empty, and come back after.

    python3 src/sound.py        # build/nose_A.wav, build/nose_B.wav and their _x3
"""
import os, re, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL

SR = 48000
DUR = TL.N / TL.FPS
L = int(round(DUR * SR))
rng = np.random.default_rng(3)


def T(d):
    return np.arange(int(d * SR)) / SR


def env(t, a, tau):
    return np.minimum(1, t / max(a, 1e-6)) * np.exp(-t / tau)


def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))


def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x))


def per_sample(fn):
    """A function of the frame, sampled at every audio sample of one cycle (periodic)."""
    fr = np.arange(0, TL.N, 0.25)
    v = np.array([fn(c) for c in fr])
    return np.interp(np.arange(L) / SR * TL.FPS, fr, v, period=TL.N)


def tick(amp, f=2600.0):
    t = T(0.06)
    return amp * (np.sin(2 * np.pi * f * t) * env(t, 0.0003, 0.006) + rng.normal(0, 1, len(t)) * env(t, 0.0002, 0.002) * 0.5)


def clang(amp):
    """Brass leaves slapping shut: a few inharmonic partials and a bright click."""
    t = T(0.9); y = 0
    for m, a, tau in ((1.0, 1.0, 0.18), (2.32, 0.6, 0.12), (3.71, 0.45, 0.08), (5.9, 0.3, 0.05), (8.2, 0.2, 0.03)):
        y = y + a * np.sin(2 * np.pi * 430 * m * t + m) * env(t, 0.0008, tau)
    return amp * (y / 2.2 + rng.normal(0, 1, len(t)) * env(t, 0.0002, 0.004) * 0.6)


def thump(amp):
    t = T(0.5); f = 55 + 70 * np.exp(-t * 25)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.003, 0.11)


def choo(amp):
    """The sneeze's burst of air: loud, broadband, bright at first, then a breathy tail."""
    t = T(0.7)
    n = rng.normal(0, 1, len(t))
    body = bp(n, 300, 6500) * env(t, 0.006, 0.09)
    hiss = bp(n, 2500, 9000) * env(t, 0.004, 0.22) * 0.35
    return amp * (body + hiss) / 3.0


def creak(amp, dur, f0, f1):
    t = T(dur); f = np.linspace(f0, f1, len(t)) * (1 + 0.04 * np.sin(2 * np.pi * 11 * t))
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    grit = (np.sin(2 * np.pi * 27 * t) > 0.3).astype(float)
    return amp * lp(saw * (0.35 + 0.65 * grit), 1400) * np.sin(np.pi * np.minimum(1, t / dur)) ** 0.8


def events():
    """(time in s, sound) for one cycle."""
    s = lambda fr: fr / TL.FPS
    ev = []
    # the rotor's ratchet: twelve ticks a turn, wherever the clock puts them
    fr = np.arange(0, TL.N, 0.05); u = np.array([TL.turns(c) for c in fr])
    for k in range(int(np.ceil(u.min() * 12)), int(np.floor(u.max() * 12)) + 1):
        i = np.where(np.diff(np.sign(u - k / 12.0)) != 0)[0]
        for j in i:
            ev.append((s(fr[j]), tick(0.07 + 0.02 * (k % 3 == 0), 2500 + 160 * (k % 4))))
    # the lungs' leather as they fold (each breath out) and open (each breath in)
    for c0, c1, f0, f1 in ((63, 100, 170, 120), (100, 130, 120, 190), (130, 175, 175, 115)):
        ev.append((s(c0), creak(0.05, s(c1 - c0), f0, f1)))
    # the sneeze
    ev += [(s(TL.SNAP0), choo(1.0)), (s(TL.SNAP0 + 0.4), thump(0.9)), (s(TL.SNAP0 + 2.6), clang(0.55))]
    for k, d in enumerate((6.0, 9.0, 12.5)):                          # the leaves rattle as they rebound
        ev.append((s(TL.SNAP0 + d), clang(0.16 / (k + 1))))
    return ev


def bed_and_breath():
    t = np.arange(L) / SR
    air = per_sample(TL.airflow)                                        # + out, - in
    held = per_sample(TL.held)
    frz = per_sample(TL.frozen)
    n = rng.normal(0, 1, L)
    out = bp(n, 250, 1600) * np.clip(air, 0, None) * 1.25
    inn = bp(n, 900, 4200) * np.clip(-air, 0, None) * 1.6
    breath = (out + inn) * (1 - frz)
    # the hitches: three short sucks of air, each a little higher
    for c, f in ((176.5, 1400), (189, 1800), (202, 2300)):
        tt = t - c / TL.FPS
        tt = (tt + DUR / 2) % DUR - DUR / 2
        g = np.exp(-0.5 * ((tt - 0.06) / 0.05) ** 2)
        breath += bp(n, f * 0.6, f * 1.6) * g * 0.22
    # the held breath: a thin whistle in the nostril, rising, cut by the freeze
    whf = 1900 + 500 * held
    wh = np.sin(2 * np.pi * np.cumsum(whf) / SR) * (1 + 0.3 * np.sin(2 * np.pi * 7 * t))
    whistle = wh * held * (1 - frz) * 0.035 + bp(n, 3000, 7000) * held * (1 - frz) * 0.02
    # a low drone that closes on itself: 48 and 72 Hz fit whole cycles into 7.5 s
    drone = (np.cos(2 * np.pi * 48 * t) * 0.6 + np.cos(2 * np.pi * 72 * t + 1) * 0.3 + np.cos(2 * np.pi * 96 * t + 2) * 0.12)
    drone *= 0.09 * (1 - 0.85 * frz)
    return breath * 0.5 + whistle + drone


OBOE = [  # (start frame, length in frames, Hz): G minor, under the calm breaths
    (48, 28, 587.33), (76, 22, 466.16), (98, 30, 523.25), (128, 26, 440.00), (154, 22, 466.16),
    (176, 9, 392.00)]                                                    # the last is cut off by the first hitch


def oboe_note(f, dur, cut=False):
    """A synthetic oboe: a reedy harmonic stack (strong 2nd-4th), a nasal formant near 1.2 kHz and
    another near 3 kHz, breath in the attack, vibrato that comes in late."""
    t = T(dur + (0.02 if cut else 0.35))
    vib = 1 + 0.0045 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.25) / 0.3, 0, 1)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    y = 0
    for h, a in ((1, 0.55), (2, 1.0), (3, 0.85), (4, 0.7), (5, 0.42), (6, 0.3), (7, 0.2), (8, 0.14), (9, 0.09), (10, 0.06)):
        if f * h < 9000:
            g = 1 + 1.4 * np.exp(-((f * h - 1200) / 380) ** 2) + 0.7 * np.exp(-((f * h - 3000) / 600) ** 2)
            y = y + a * g * np.sin(h * ph + h * 0.3)
    att = np.clip(t / 0.07, 0, 1)
    rel = np.clip((dur + (0.005 if cut else 0.3) - t) / (0.005 if cut else 0.3), 0, 1)
    swell = 0.85 + 0.15 * np.sin(np.pi * np.clip(t / max(dur, 0.1), 0, 1))
    breath = bp(rng.normal(0, 1, len(t)), 1500, 5000) * np.exp(-t / 0.08) * 0.25
    return (y / 4.0 * swell + breath) * att * rel


def oboe_track():
    x = np.zeros(L)
    for k, (c, n, f) in enumerate(OBOE):
        cut = k == len(OBOE) - 1
        nt = oboe_note(f, n / TL.FPS, cut)
        i = int(c / TL.FPS * SR)
        idx = (i + np.arange(len(nt))) % L
        np.add.at(x, idx, nt)
    return x


def limit(x, ceiling=0.70, look=0.004, release=0.08):
    """Look-ahead peak limiter (gain from the loudest sample in the next few ms, released slowly)."""
    a = np.abs(x).max(1) if x.ndim == 2 else np.abs(x)
    n = int(look * SR)
    pk = np.array([a[i:i + n].max() for i in range(0, len(a), n)])
    pk = np.repeat(pk, n)[:len(a)]
    pk = np.maximum(pk, np.roll(pk, -n))
    g = np.minimum(1.0, ceiling / np.maximum(pk, 1e-9))
    r = np.exp(-1 / (release * SR))
    out = np.empty_like(g); cur = 1.0
    for i in range(len(g)):
        cur = g[i] if g[i] < cur else g[i] + (cur - g[i]) * r
        out[i] = cur
    return x * (out[:, None] if x.ndim == 2 else out)


def lufs(path):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", r)[-1])


def build(version):
    one = bed_and_breath()
    if version == "B":
        one = one + oboe_track() * 0.026          # about 10 dB under the breath
    buf = np.tile(one, 3)
    for cyc in range(3):
        for t0, snd in events():
            i = int((cyc * DUR + t0) * SR)
            if 0 <= i < len(buf):
                k = min(len(snd), len(buf) - i); buf[i:i + k] += snd[:k]
    # a small room
    it = np.arange(int(0.9 * SR)) / SR
    ir = rng.normal(0, 1, len(it)) * np.exp(-it / 0.28); ir[0] = 0; ir /= np.abs(ir).sum() / 4.0
    n2 = len(buf) + len(ir)
    wet = np.fft.irfft(np.fft.rfft(buf, n2) * np.fft.rfft(ir, n2))[:len(buf)]
    mix = buf + 0.22 * wet
    st = np.stack([mix, np.roll(mix, int(0.006 * SR)) * 0.85 + mix * 0.15], 1)
    os.makedirs("build", exist_ok=True)
    path = "build/nose_%s.wav" % version
    for gain in (2.0, 2.6, 3.3, 4.2, 5.2, 6.5, 8.0, 10.0):
        y = limit(st * gain / np.abs(st).max(), 0.66)[L:2 * L]
        pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
        lu = lufs(path)
        if lu >= -15.3:
            break
    with wave.open(path.replace(".wav", "_x3.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate([pcm] * 3).tobytes())
    print("%s: %.2f s, gain %.1f, %.1f LUFS, wrap step %.4f, sneeze at %.2f s" % (
        path, DUR, gain, lu, float(np.abs(y[0] - y[-1]).max()), TL.SNAP0 / TL.FPS))


if __name__ == "__main__":
    for v in sys.argv[1:] or ("A", "B"):
        build(v)
