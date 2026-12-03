#!/usr/bin/env python3
"""The heart loop's sound, in two versions cut to the same clock as the picture (timeline.py):

  A  foley   the machine alone: ratchet, wet press, rope creak, glass ring, wood knock, slosh
  B  waltz   the same machine, quieter, playing a music-box waltz in D minor. The notes sit on the
             crank's own position, three to a turn, so when the crank jams the tune hangs with it
             and hurries after: the mechanism plays the music.

Both go nearly silent while the crank is stuck. Written over three cycles with the middle kept, so
tails cross the seam; loudness comes from a memoryless saturator stepped up until the WAV reaches
about -15 LUFS under a -2.5 dBFS peak (AAC overshoots on encode).

    python3 src/sound.py            # build/heart_loop_A.wav, _B.wav and their _x3
"""
import os, re, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL

SR = 48000
DUR = TL.N / TL.FPS; L = int(DUR * SR)
rng = np.random.default_rng(5)
T = lambda d: np.arange(int(d * SR)) / SR
env = lambda t, a, tau: np.minimum(1, t / max(a, 1e-6)) * np.exp(-t / tau)
sec = lambda frames: [f / TL.FPS for f in frames]


def lp1(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); p = 0.0
    for k in range(len(x)):
        p = (1 - a) * x[k] + a * p; y[k] = p
    return y

def thump(f0, amp, dur=0.7):
    t = T(dur); f = f0 * np.exp(-t * 9) + 38
    return amp * (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.004, 0.16) + rng.normal(0, 1, len(t)) * env(t, 0.001, 0.02) * 0.08)

def tick(amp, f=2300.0):
    t = T(0.09)
    return amp * (np.sin(2 * np.pi * f * t) * env(t, 0.0003, 0.008) + np.sin(2 * np.pi * f * 1.9 * t) * env(t, 0.0003, 0.004) * 0.5
                  + rng.normal(0, 1, len(t)) * env(t, 0.0002, 0.003) * 0.6)

def squelch(amp, dur=0.34):
    """The wet press: low-passed noise whose brightness closes down as the hand does."""
    t = T(dur); n = rng.normal(0, 1, len(t))
    y = lp1(n, 900) * np.exp(-t / 0.10) + lp1(n, 260) * (1 - np.exp(-t / 0.05)) * np.exp(-t / 0.16) * 1.6
    wob = 1 + 0.6 * np.sin(2 * np.pi * 31 * t) * np.exp(-t / 0.12)
    return amp * y * wob / (np.abs(y).max() + 1e-9) * np.minimum(1, t / 0.006)

def slosh(amp, dur=0.55):
    t = T(dur); y = lp1(rng.normal(0, 1, len(t)), 520) - lp1(rng.normal(0, 1, len(t)), 120) * 0.3
    return amp * y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * t / dur) ** 2

def gurgle(amp, dur, f0, f1):
    """The surge in a glass column: a low body that glides in pitch, with bubbles breaking in it."""
    t = T(dur); f = np.linspace(f0, f1, len(t))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.7
    bub = lp1(rng.normal(0, 1, len(t)), 420) * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * t + 3 * np.sin(2 * np.pi * 3.1 * t))) ** 2
    y = body + 1.6 * bub / (np.abs(bub).max() + 1e-9)
    return amp * y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * t / dur) ** 1.5

def creak(amp, dur, f0=210.0, f1=150.0):
    """Rope and wood under load: a stick-slip buzz that sags in pitch."""
    t = T(dur); f = np.linspace(f0, f1, len(t)) * (1 + 0.03 * np.sin(2 * np.pi * 9 * t))
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    grit = (np.sin(2 * np.pi * 23 * t) > 0.2).astype(float)
    y = lp1(saw * (0.4 + 0.6 * grit), 1500)
    return amp * y * np.sin(np.pi * np.minimum(1, t / dur)) ** 0.7

def ring(amp, f=1740.0):
    t = T(1.4)
    return amp * (np.sin(2 * np.pi * f * t) * env(t, 0.002, 0.42) + np.sin(2 * np.pi * f * 2.76 * t) * env(t, 0.002, 0.16) * 0.35)

def knock(amp):
    t = T(0.25)
    return amp * (np.sin(2 * np.pi * 142 * t) * env(t, 0.001, 0.045) + np.sin(2 * np.pi * 310 * t) * env(t, 0.001, 0.02) * 0.5
                  + rng.normal(0, 1, len(t)) * env(t, 0.0005, 0.006) * 0.25)

def pluck(f, amp, dur=1.6):
    """A music-box comb tooth."""
    t = T(dur)
    return amp * (np.sin(2 * np.pi * f * t) * env(t, 0.001, 0.55) + np.sin(2 * np.pi * f * 3.01 * t) * env(t, 0.001, 0.12) * 0.30
                  + np.sin(2 * np.pi * f * 5.4 * t) * env(t, 0.0005, 0.03) * 0.18)


def u_to_frame(u):
    """Crank position in turns (from the start angle) -> frame time, by inverting the timeline."""
    target = TL.START + 360.0 * u
    fine = np.arange(0, TL.N + 0.001, 0.05); d = np.array([TL.deg(float(x)) if x < TL.N else TL.deg(0) + 1800 for x in fine])
    i = np.searchsorted(d, target)
    return float(fine[min(i, len(fine) - 1)])


half_in, closed, rel, opened = (sec(TL.crossings(a)) for a in (124, 148, 236, 268))
jam_in, jam_out = TL.JAM_IN / TL.FPS, TL.JAM_OUT / TL.FPS
N4 = {'D4': 293.66, 'F4': 349.23, 'A4': 440.0, 'B4': 493.88, 'C#5': 554.37, 'D5': 587.33, 'E5': 659.25,
      'F5': 698.46, 'G5': 783.99, 'A5': 880.0, 'A3': 220.0, 'E4': 329.63, 'G4': 392.0, 'C#4': 277.18, 'D3': 146.83}


def events(version):
    ev = []
    g = 1.0 if version == "A" else 0.55                     # under the waltz the machine steps back
    for i, t in enumerate(half_in):
        ev.append((t, tick(0.30 * g)))
    for i, t in enumerate(closed):
        ev += [(t, tick(0.42 * g, 1900)), (t, thump(92, 0.95)), (t + 0.24, thump(120, 0.5, 0.5)),
               (t - 0.05, squelch(0.55 * g)), (t + 0.02, knock(0.35 * g)), (t + 0.03, ring(0.10 * g)),
               (t + 0.12, slosh(0.34 * g))]
    kick = TL.KICK_AT / TL.FPS                                # v05: the surge is heard going round
    for t in closed:
        ev += [(t + 0.08, gurgle(0.20 * g, kick - 0.10, 96, 62)),          # down the right column
               (t + kick - 0.02, slosh(0.50 * g, 0.62)), (t + kick, thump(70, 0.22, 0.4)),   # into the sphere, against the paddles
               (t + kick + 0.20, gurgle(0.16 * g, 0.42, 60, 92))]           # and up the left one
    for t in rel:
        ev.append((t, tick(0.26 * g, 2600)))
    for t in opened:
        ev.append((t, tick(0.22 * g, 2900)))
    for b in range(TL.TURNS):                                # the rope takes the load before each squeeze
        if b < len(half_in):
            ev.append((half_in[b] - 0.20, creak(0.11 * g, 0.34)))
    ev += [(jam_in, knock(0.6)), (jam_in, tick(0.5, 1500)),                       # the jam: a clunk,
           (jam_in + 0.03, creak(0.22, jam_out - jam_in - 0.02, 190, 235)),      # strain rising,
           (jam_out - 0.01, tick(0.55, 1700))]                                    # and the release
    if version == "B":
        # D minor waltz, three notes to a turn, beat one on the squeeze. (melody, chord tones on 2 and 3)
        bars = [(['A5', None, 'F5'], ['D4', 'F4', 'A4']), (['D5', 'E5', 'F5'], ['D4', 'F4', 'A4']),
                (['E5', None, 'C#5'], ['C#4', 'E4', 'G4']), (['A4', 'B4', 'C#5'], ['C#4', 'E4', 'G4']),
                (['D5', None, 'A4'], ['D4', 'F4', 'A4'])]
        u0 = (148.0 - TL.START) / 360.0                       # where in a turn the hand closes
        for b, (mel, ch) in enumerate(bars):
            for k in range(3):
                t = u_to_frame(b + u0 + k / 3.0) / TL.FPS      # even in crank angle, so the tune lilts with the effort
                if mel[k]:
                    ev.append((t, pluck(N4[mel[k]], 0.34)))
                if k:
                    for n in ch:
                        ev.append((t, pluck(N4[n], 0.085, 1.0)))
                else:
                    ev.append((t, pluck(N4[ch[0]] / 2, 0.20, 1.8)))
    return ev


def _unwarp(frac_deg):
    """A fraction of a turn in degrees -> the uniform fraction the timeline's effort warp maps to it."""
    us = np.linspace(0, 1, 2001); w = np.array([TL._effort(u) for u in us])
    return float(us[np.searchsorted(w, frac_deg)])


def lufs(path):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr[-1500:]
    return float(re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", r)[-1])


def build(version):
    buf = np.zeros(3 * L)
    for cyc in range(3):
        for t0, s in events(version):
            i = int((cyc * DUR + t0) * SR)
            if i < 0:
                continue
            n = min(len(s), len(buf) - i); buf[i:i + n] += s[:n] * 0.8
    t = np.arange(L) / SR
    quiet = np.ones(L)                                                         # the bed drops while it is stuck
    a, b = int(jam_in * SR), int(jam_out * SR)
    quiet[a:b] = 0.18; quiet = np.convolve(quiet, np.ones(2400) / 2400, mode="same")
    turn = 0.5 + 0.5 * np.cos(2 * np.pi * t / 1.5)
    bed = (np.cos(2 * np.pi * 48.0 * t) * 0.42 + np.cos(2 * np.pi * 72.0 * t) * 0.22 + np.cos(2 * np.pi * 96.0 * t) * 0.10 * turn) \
        * (0.34 + 0.16 * turn) * quiet * (1.0 if version == "A" else 0.6)
    mono = buf + np.tile(bed, 3)
    it = np.arange(int(1.4 * SR)) / SR; ir = rng.normal(0, 1, len(it)) * np.exp(-it / (0.30 if version == "A" else 0.42)); ir[0] = 0
    ir /= np.abs(ir).sum() / 5.0
    n2 = len(mono) + len(ir); wet = np.fft.irfft(np.fft.rfft(mono, n2) * np.fft.rfft(ir, n2))[:len(mono)]
    mono = mono + (0.22 if version == "A" else 0.34) * wet
    st0 = np.stack([mono, np.roll(mono, int(0.007 * SR)) * 0.9 + mono * 0.1], 1)[L:2 * L]
    st0 /= np.abs(st0).max()
    os.makedirs("build", exist_ok=True)
    path = "build/heart_loop_%s.wav" % version
    for drive in (0.8, 1.0, 1.2, 1.5, 1.8, 2.2, 2.6):
        st = np.tanh(drive * st0) / np.tanh(drive); st /= np.abs(st).max() / 0.75
        pcm = (st * 32767).astype(np.int16)
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
        lu = lufs(path)
        if lu >= -15.3:
            break
    with wave.open(path.replace(".wav", "_x3.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate([pcm] * 3).tobytes())
    print("%s: %.2f s, drive %.1f, %.1f LUFS, wrap step %.4f" % (path, DUR, drive, lu, float(np.abs(st[0] - st[-1]).max())))


if __name__ == "__main__":
    for v in ("A", "B"):
        build(v)
