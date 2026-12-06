"""COFFEE FIX.: every motion as a function of the frame clock c (225 frames = 5 bars of 3/4 at 120 BPM, 15 a beat).

  0-64    the pot pours (0-20), stops in a drop, tips back; the goblet tips, he swallows; the coffee runs up the tube,
          the sun valve opens, the cups fill (50); his eye opens; the smiths drink (55)
  64-165  they hammer: beats, eighths, sixteenths, thirty-seconds; the clock hand races four whole turns; his eye goes
          wide, the pupil pinches; the forge light grows, the workshop shakes, the head smokes; the camera leans in
  165     12      the striker hits the bell, the red smith stares, his eye goes red
  bar 5   176-225 they drop asleep, his eye shuts, the clock stops; the big gear has kept turning, its cam lifts the pot;
                  they stir (212) and wait (219): frame 0 is the pot starting to pour again
"""
import numpy as np
N = 225


def sm(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def wrap(d): return (d + N / 2) % N - N / 2
def bump(c, t0, a, b):
    """0 -> 1 over a frames from t0, back to 0 over b frames"""
    c = c % N; return sm((c - t0) / a) * (1 - sm((c - t0 - a) / b))


# ---------------------------------------------------------------- the machine
REST = -13.0                                             # the pot's tilt at rest, deg (spout up); 0 = pouring, as painted
def pot_tilt(c):
    c = c % N
    if c < 22: return 0.6 * np.sin(c * 0.5) * np.exp(-c / 8)              # pouring, it shudders as the stream starts
    if c < 42:                                                            # tips back, with a little bounce
        u = (c - 22) / 20; return REST * sm(u) + 2.0 * np.sin(np.pi * u) * (u > 0.5) * np.sin(u * 9)
    if c < 196: return REST
    u = (c - 196) / 29; return REST * (1 - sm(u) ** 1.3)                  # the cam lifts it into the pour


def stream(c):
    """how much coffee comes out of the spout (0..1): thick at the start, thinning, a last drop at 24-28"""
    c = c % N
    if c < 20: return 1.0 - 0.5 * (c / 20) ** 1.5
    if c >= 221: return 1.0
    return 0.0


def stream_front(c):
    """how far the stream's head has fallen (0..1): it leaves the spout at 221, so frame 0 is already pouring"""
    c = c % N; return min(1.0, (c - 221) / 3) if c >= 221 else 1.0


def drop(c):
    """the last drop, falling from the spout (0..1 of the way to the goblet), or None"""
    c = c % N
    return (c - 20) / 7 if 20 <= c < 27 else None


def gear_turn(c):
    """the big gear: one turn per loop, ticking (it is clockwork), deg"""
    t = c % N; k = np.floor(t / 5); f = t / 5 - k
    return (k + sm(np.clip(f * 2.5, 0, 1))) * 5 * 360 / N


def goblet_tip(c):
    """the arm tips the goblet up at his lips as the pour ends, holds it while he drinks, lowers it (deg)"""
    c = c % N
    if c < 16 or c >= 60: return 0.0
    if c < 26: return 16.0 * sm((c - 16) / 10) + 1.5 * np.sin((c - 16) * 0.6) * (c > 22)
    if c < 48: return 16.0 + 1.2 * np.sin((c - 26) * 0.85)                 # held up; it jerks with each swallow
    return 16.0 * (1 - sm((c - 48) / 12))


def gulp(c):
    """the lump going down his throat (0..1 along it), or None: three big swallows"""
    c = c % N
    for t0 in (27, 35, 43):
        if t0 <= c < t0 + 10: return (c - t0) / 10
    return None


def pulse(c):
    """the coffee in the head: (part, 0..1) for the trunk up to the valve, then the two branches to the cups"""
    c = c % N
    if 36 <= c < 47: return ("in", sm((c - 36) / 11))
    if 49 <= c < 57: return ("out", sm((c - 49) / 8))
    return None


def valve(c):
    """the sun valve turns a quarter to let it through, and back (deg)"""
    c = c % N
    return 90.0 * (sm((c - 43) / 5) * (1 - sm((c - 62) / 7))) + 6 * np.sin((c - 48) * 0.9) * np.exp(-max(c - 48, 0) / 4) * (43 <= c < 62)


def cups(c):
    """how full the smiths' brass cups are (0..1)"""
    c = c % N; return sm((c - 54) / 4) * (1 - sm((c - 58) / 2))


# ---------------------------------------------------------------- the smiths
STRIKES = ([64 + 15 * i for i in range(4)] + [116.5 + 7.5 * i for i in range(4)] + [142.75 + 3.75 * i for i in range(4)]
           + [155.9 + 1.875 * i for i in range(5)] + [165.0])           # beats, eighths, sixteenths, thirty-seconds: overclocked
def pose(c):
    c = c % N
    if c < 58: return "A"
    if c < 64: return "B"
    if c < 165:
        k = sum(1 for s in STRIKES if s <= c); return "D" if k % 2 else "C"
    if c < 176: return "E"
    if c < 210: return "F"
    if c < 218: return "W"
    return "A"


def since_strike(c):
    c = c % N; past = [s for s in STRIKES[:-1] if s <= c]
    return (c - past[-1]) if past and c < 168 else None


def hand(c):
    """the clock hand, deg clockwise from 12: still, then two whole turns, faster and faster, stopping dead at 12"""
    c = c % N
    if c < 64 or c >= 165: return 0.0
    u = (c - 64) / 101; return 4 * 360.0 * u ** 2.2                       # four whole turns, about ten times faster at the end


def bell(c):
    """the bell's swing after the strike (deg), and the striker's lift before it (0..1)"""
    c = c % N; d = c - 165
    sw = (7.0 * np.exp(-d / 9) * np.sin(d * 0.75) + 2.2 * np.exp(-d / 5) * np.sin(d * 2.9)) if 165 <= c < 205 else 0.0
    lift = sm((c - 158) / 6) * (c < 165) + (1 - sm((c - 165) / 2)) * (165 <= c < 168)
    return sw, lift


def shake(c):
    c = c % N; return 2.5 * np.exp(-(c - 165) / 4) * np.sin((c - 165) * 3.1) if 165 <= c < 180 else 0.0


# ---------------------------------------------------------------- him
def eye(c):
    """which eye, and how far into it from the one before (0..1)"""
    c = c % N
    if c < 50: return ("closed", None, 1.0)
    if c < 53: return ("closed", "awake", (c - 50) / 3)
    if c < 64: return ("awake", None, 1.0)
    if c < 66: return ("awake", "wide", (c - 64) / 2)
    if c < 164: return ("wide", None, 1.0)
    if c < 166: return ("wide", "red", (c - 164) / 2)
    if c < 177: return ("red", None, 1.0)
    if c < 180: return ("red", "closed", (c - 177) / 3)
    return ("closed", None, 1.0)


def twitch(c):
    """the red eye's lid flickers twice"""
    c = c % N; return 1.0 if (168 <= c < 170 or 172 <= c < 173) else 0.0


def breath(c):
    """his breathing, 0..1, three per loop"""
    return 0.5 - 0.5 * np.cos(2 * np.pi * 3 * (c % N) / N)


# ---------------------------------------------------------------- camera
def zoom(c):
    """the camera leans in with the frenzy and back out as they fall asleep"""
    c = c % N
    up = sm((c - 66) / 96); down = sm((c - 178) / 34)
    return 1.0 + 0.10 * up * (1 - down)


def frenzy(c):
    """how overclocked the workshop is (0..1): rising from the first strike, cut dead at the crash"""
    c = c % N; return sm((c - 64) / 101) ** 1.3 if 64 <= c < 176 else 0.0


def glow(c):
    """the warm forge light in the head: grows with the frenzy, flares on each strike, off at the crash"""
    s = since_strike(c); f = frenzy(c)
    return 0.0 if f == 0 else f * 0.55 + (0.45 * np.exp(-s / 2.5) if s is not None else 0.0) * (0.4 + 0.6 * f)


def pupil(c):
    """the pupil pinches as the eye goes wide (0..1)"""
    c = c % N; return sm((c - 64) / 4) * (c < 176)


def smoke(c):
    """the overheated head smokes: (rate 0..1 of the fast puffs, 0..1 of the one slow wisp after the crash)"""
    c = c % N
    fast = sm((c - 128) / 20) if 128 <= c < 176 else 0.0
    slow = (c - 176) / 40 if 176 <= c < 216 else None
    return fast, slow


def drip(c):
    """a drop gathers under the goblet's rim when it comes down (58-70), falls past the robe (70-82), splashes on the
    table (82) and the spot dries before the loop comes round: ('grow', 0..1) | ('fall', 0..1) | ('splash', frames since)"""
    c = c % N
    if 58 <= c < 72: return ("grow", sm((c - 58) / 14))
    if 72 <= c < 80: return ("fall", (c - 72) / 8)
    if 80 <= c < 190: return ("splash", c - 80)
    return None


def heads_up(c):
    """the smiths lift their heads as the coffee comes up the tube and the valve opens (0..1), until they drink"""
    c = c % N; return sm((c - 41) / 6) * (c < 58) + 0.15 * np.sin((c - 47) * 1.1) * np.exp(-max(c - 47, 0) / 4) * (47 <= c < 58)


def tube_fill(c):
    """how far up the coffee has filled the tube in the head (0..1 trunk, then 1..2 branches); it drains at the crash"""
    c = c % N
    if c < 34: return 0.0
    if c < 48: return sm((c - 34) / 14)
    if c < 58: return 1 + sm((c - 48) / 10)
    if c < 176: return 2.0
    if c < 196: return 2.0 * (1 - sm((c - 176) / 20))
    return 0.0
