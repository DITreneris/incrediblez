#!/usr/bin/env python3
"""The pain loop's sound, cut to the same clock as the picture (timeline.py).

The machine: a ratchet click twelve times a turn (so it drags when the wheel does), the rope
creaking as it takes the load, the blade's knock on ivory, the striker's tick, the bell, a low
thud as the brain flinches, and the drop's small plip on the blade. The third time the rope
creaks for a full second while the blade hangs; the bell and the thud come on their own, ahead of
it; then the knock, the tick and a quieter bell that the brain no longer answers.

Written over three cycles with the middle kept, so the bell's tail crosses the seam; loudness from a
memoryless saturator stepped up until the WAV reaches about -15 LUFS under a -3.6 dBFS peak (AAC overshoots sharp knocks by up to 3 dB).

  A  the machine alone
  B  the same machine under a droning organ: an open fifth on D held the whole way round (its
     pitches fit a whole number of cycles into 7.5 s, so the drone has no seam), the opening of the
     Dies irae chant answering each bell, and a modern low end: a sub on D that ducks under each
     bell and a long falling bass hit with it. The bell is retuned to A so it sits on the fifth.

    python3 src/sound.py            # build/pain_loop_A.wav, _B.wav and their _x3
"""
import os, re, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL
import rig

SR = 48000
DUR = TL.N / TL.FPS; L = int(DUR * SR)
rng = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR
env = lambda t, a, tau: np.minimum(1, t / max(a, 1e-6)) * np.exp(-t / tau)


def lp1(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); p = 0.0
    for k in range(len(x)):
        p = (1 - a) * x[k] + a * p; y[k] = p
    return y

def tick(amp, f=2300.0):
    t = T(0.09)
    return amp * (np.sin(2 * np.pi * f * t) * env(t, 0.0003, 0.008) + np.sin(2 * np.pi * f * 1.9 * t) * env(t, 0.0003, 0.004) * 0.5
                  + rng.normal(0, 1, len(t)) * env(t, 0.0002, 0.003) * 0.6)

def knock(amp, f=520.0):
    """Steel on ivory: short, hard, a little hollow."""
    t = T(0.22)
    return amp * (np.sin(2 * np.pi * f * t) * env(t, 0.0006, 0.022) + np.sin(2 * np.pi * f * 2.4 * t) * env(t, 0.0004, 0.010) * 0.6
                  + np.sin(2 * np.pi * 160 * t) * env(t, 0.001, 0.05) * 0.5 + rng.normal(0, 1, len(t)) * env(t, 0.0003, 0.004) * 0.5)

def thud(amp):
    t = T(0.6); f = 70 * np.exp(-t * 7) + 42
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.006, 0.15)

def bell(amp, f=1568.0):
    t = T(1.9); y = 0
    for m, a, tau in ((1.0, 1.0, 0.55), (2.0, 0.45, 0.30), (2.76, 0.35, 0.22), (5.4, 0.18, 0.08), (0.5, 0.25, 0.7)):
        y = y + a * np.sin(2 * np.pi * f * m * t + m) * env(t, 0.001, tau)
    return amp * y * (1 + 0.12 * np.sin(2 * np.pi * 6.5 * t))

def creak(amp, dur, f0=210.0, f1=150.0):
    t = T(dur); f = np.linspace(f0, f1, len(t)) * (1 + 0.03 * np.sin(2 * np.pi * 9 * t))
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    grit = (np.sin(2 * np.pi * 23 * t) > 0.2).astype(float)
    return amp * lp1(saw * (0.4 + 0.6 * grit), 1500) * np.sin(np.pi * np.minimum(1, t / dur)) ** 0.7

def plip(amp):
    t = T(0.12); f = 900 + 1400 * np.exp(-t * 60)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.001, 0.02)

def whoosh(amp, dur=0.35):
    t = T(dur); y = lp1(rng.normal(0, 1, len(t)), 700)
    return amp * y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * t / dur) ** 2


def organ(f, dur, amp):
    """A principal pipe: stacked ranks, a breath of chiff, a slow speech and release, two pipes a hair apart."""
    t = T(dur + 0.25); y = 0
    for det in (-0.0018, 0.0018):
        for h, a in ((1, 1.0), (2, 0.62), (3, 0.34), (4, 0.26), (5, 0.10), (6, 0.11), (8, 0.06)):
            y = y + a * np.sin(2 * np.pi * f * (1 + det) * h * t + h * 0.7)
    e = np.minimum(1, t / 0.045) * np.clip((dur + 0.25 - t) / 0.25, 0, 1)
    chiff = lp1(rng.normal(0, 1, len(t)), 2500) * env(t, 0.002, 0.03) * 2.0
    return amp * (y / 4.0 * e + chiff * 0.25)

def sub_hit(amp):
    t = T(1.3); f = 36.7333 * 2 + 70 * np.exp(-t * 18)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return amp * (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * env(t, 0.004, 0.42)


NOTE = {'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'F4': 349.23}
DIES = (['F4', 'E4', 'F4', 'D4'], ['E4', 'C4', 'D4', 'D4'], ['F4', 'E4', 'F4', 'D4'])    # the chant's opening; plainchant, 13th century


def marks():
    fine = np.arange(0, TL.N, 0.05)
    u = np.array([TL.turns(x) for x in fine])
    clicks = [float(np.interp(k / 12.0, u, fine)) for k in range(int(np.ceil(u[0] * 12)), int(np.floor(u[-1] * 12)) + 1)]
    push = np.array([TL._push(x) for x in fine])
    hits = [float(fine[i]) for i in range(1, len(fine)) if push[i - 1] <= 0 < push[i] and TL.finger(fine[i]) < 2.0]
    pull = np.array([TL.pull(x) for x in fine])
    taut = [float(fine[i]) for i in range(1, len(fine)) if pull[i - 1] <= 0 < pull[i]]
    return clicks, hits, taut


def events(version):
    clicks, hits, taut = marks()
    g = 1.0 if version == 'A' else 0.7
    s = lambda fr: fr / TL.FPS
    ev = [(s(c), tick((0.10 + 0.03 * (i % 3 == 0)) * g, 2600 + 150 * (i % 4))) for i, c in enumerate(clicks)]
    for i, t in enumerate(taut):
        ev.append((s(t) - 0.05, creak(0.16 * g, 0.30 if i < 2 else 1.00, 200, 150 if i < 2 else 245)))
    for h in hits:
        ev.append((s(h), knock(0.85)))
    for r in TL.RELEASES:
        ev.append((s(r + 1.6), tick(0.5, 3100)))
    bf = 1568.0 if version == 'A' else 1760.0
    for d in TL.BELLS:                                                     # every time the bell sounds
        ev.append((s(d), bell(0.60 if d in TL.DINGS else 0.34, bf)))
    for d in TL.DINGS:                                                     # the times the brain answers: the thud, and the drop on steel
        ev += [(s(d) + 0.03, thud(0.80)), (s(d + rig.T_SNAP + rig.T_FALL), plip(0.26))]
    if version == "B":
        for d, phrase in zip(TL.DINGS, DIES):
            for k, n in enumerate(phrase):
                last = k == len(phrase) - 1
                t0 = s(d) + 0.10 + 0.36 * k
                ev += [(t0, organ(NOTE[n], 0.80 if last else 0.34, 0.26)), (t0, organ(NOTE[n] / 2, 0.80 if last else 0.34, 0.20))]
            ev.append((s(d), sub_hit(0.75)))
    return ev


def lufs(path):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr[-1500:]
    return float(re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", r)[-1])


def build(version):
    buf = np.zeros(3 * L)
    for cyc in range(3):
        for t0, snd in events(version):
            i = int((cyc * DUR + t0) * SR)
            if i < 0:
                continue
            n = min(len(snd), len(buf) - i); buf[i:i + n] += snd[:n] * 0.8
    t = np.arange(L) / SR
    bed = (np.cos(2 * np.pi * 48.0 * t) * 0.40 + np.cos(2 * np.pi * 72.0 * t) * 0.18) * (0.26 + 0.08 * np.cos(2 * np.pi * t / 2.5))
    if version == "B":
        duck = np.ones(L)
        for d in TL.DINGS:                                                    # the drone and the sub give way to each bell
            i = int(d / TL.FPS * SR); n = int(0.55 * SR); k = np.arange(n) / n
            idx = (i + np.arange(n)) % L
            duck[idx] = np.minimum(duck[idx], 0.35 + 0.65 * k ** 1.5)
        dr = 0
        for f, a in ((73.4667, 0.50), (110.1333, 0.34), (146.9333, 0.30), (220.2667, 0.16), (293.8667, 0.10), (440.5333, 0.05)):
            dr = dr + a * np.cos(2 * np.pi * f * t + f) * (1 + 0.05 * np.cos(2 * np.pi * (2 / 7.5) * t + f))
        sub = np.cos(2 * np.pi * 36.6667 * t) * 0.55 + np.cos(2 * np.pi * 73.4667 * t + 1.0) * 0.20
        bed = bed * 0.4 + (dr * 0.20 + sub * 0.45) * duck
    mono = buf + np.tile(bed, 3)
    it = np.arange(int(1.4 * SR)) / SR; ir = rng.normal(0, 1, len(it)) * np.exp(-it / (0.34 if version == 'A' else 0.75)); ir[0] = 0
    ir /= np.abs(ir).sum() / 5.0
    n2 = len(mono) + len(ir); wet = np.fft.irfft(np.fft.rfft(mono, n2) * np.fft.rfft(ir, n2))[:len(mono)]
    mono = mono + (0.26 if version == 'A' else 0.40) * wet
    st0 = np.stack([mono, np.roll(mono, int(0.007 * SR)) * 0.9 + mono * 0.1], 1)[L:2 * L]
    st0 /= np.abs(st0).max()
    os.makedirs("build", exist_ok=True)
    path = "build/pain_loop_%s.wav" % version
    for drive in (0.8, 1.0, 1.2, 1.5, 1.8, 2.2, 2.6, 3.2):
        st = np.tanh(drive * st0) / np.tanh(drive); st /= np.abs(st).max() / 0.66
        pcm = (st * 32767).astype(np.int16)
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
        lu = lufs(path)
        if lu >= -15.3:
            break
    with wave.open(path.replace(".wav", "_x3.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate([pcm] * 3).tobytes())
    clicks, hits, taut = marks()
    print("%s: %.2f s, drive %.1f, %.1f LUFS, wrap step %.4f; knocks at %s, bell at %s" % (
        path, DUR, drive, lu, float(np.abs(st[0] - st[-1]).max()), ["%.1f" % h for h in hits], ["%.1f" % d for d in TL.DINGS]))


if __name__ == "__main__":
    for v in ("A", "B"):
        build(v)
