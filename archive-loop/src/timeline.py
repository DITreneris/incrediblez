"""MEMORY ARCHIVE: one clock for the picture and the sound. 225 frames = five bars of 3/4 at 120 BPM.

The story (grill picks, Dec 5): he pushes, the wheel follows; one book per loop, with a stall; frame 0
is the teeter of the second shove.

    0- 6   the second shove ends; the white book, past the shelf's end, tips
    6-15   it turns over and drops into the mouth of the brass chute
   15-44   it slides down the chute, faster and faster; 44-49 it drops into the furnace (flare at 48)
   10-60   the ram runs back; the wheel's momentum carries it
   75-86   a fresh red book drops out of the hopper into the empty first slot
  120-142  the first shove: the row moves 0.78 of a book; the white book hangs over the edge
  142-192  ... and does not fall: it rocks and settles back. He comes upright off the lever and looks at it
  192-207  he draws the ram back a little and shoves again, harder; 207 it meets the row

The wheel is a true crank: one full turn per loop. Half a turn is the push (pin at the left = ram home,
pin at the right = one book on); the flywheel carries the ram home through the other half.
  212-225  the row moves on; at 219 the white book's weight passes the edge and it starts to tip

The row is one continuous offset R(c) in book widths, R(c + 225) = R(c) + 1. Book n sits at
p = n + R(c). A book's look depends only on p (it ages as it moves right), so the loop closes exactly.
"""
import numpy as np

N = 225; FPS = 30
MX0 = 536.0                                                        # the master's first book (where the sprite was cut)
X0 = 566.0                                                         # the first slot: right under the hopper's spout (566-617)
PITCH = 51.0; BW = 49.0; BT, BB = 650.0, 797.0                    # books stand close, 2 px apart
RAM_REST = X0 - 5 - 531.0                                          # the ram sits 30 px further on than in the master
EDGE = np.array([887.0, 797.0])                                   # the shelf's right end, its top corner
WC = np.array([636.0, 934.0]); RC = 28.1                          # wheel centre; crank radius = half a book: the stroke is one book
RAMPIN0 = np.array([445.0 + 30.0, 765.0]); ROD = float(np.linalg.norm(WC + [-28.1, 0.0] - RAMPIN0))   # rod: ram pin to crank pin
CHUTE = np.array([[925.0, 850.0], [897.0, 1240.0], [860.0, 1590.0]])   # the trough's centre line: top, middle, lip
FURNACE = np.array([852.0, 1700.0])                               # inside the furnace mouth
HOPPER_Y = 641.0                                                  # the hopper spout's lower lip


def sm(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u

TIP_P = (887.0 - BW / 2 - X0) / PITCH                            # past this the last book's weight is over the edge
R_STALL = round(TIP_P - 5 - 0.07, 3)
RET = 90.0                                                         # frames the flywheel takes to carry the ram home
S2 = 213.0                                                         # the second shove meets the row (set below)


def _s_raw(phi, rc):
    t = np.radians(180 + phi); pin = WC + rc * np.array([np.cos(t), np.sin(t)])
    rod = np.linalg.norm(WC + [-rc, 0.0] - RAMPIN0)
    return pin[0] - np.sqrt(rod ** 2 - (pin[1] - RAMPIN0[1]) ** 2) - RAMPIN0[0]
def _extremes(rc):
    lo = np.linspace(-90, 90, 1801); hi = np.linspace(90, 270, 1801)
    sl = [_s_raw(p, rc) for p in lo]; sh = [_s_raw(p, rc) for p in hi]
    return lo[int(np.argmin(sl))], min(sl), hi[int(np.argmax(sh))], max(sh)
for _ in range(30):                                               # the crank radius that makes the stroke exactly one book
    PH_LO, S_LO, PH_HI, S_HI = _extremes(RC); RC = RC * PITCH / (S_HI - S_LO)
PH_LO, S_LO, PH_HI, S_HI = _extremes(RC)
ROD = float(np.linalg.norm(WC + [-RC, 0.0] - RAMPIN0))
def s_of_phi(phi): return _s_raw(phi, RC) - S_LO                 # 0 at home, PITCH one book on
_PH = np.linspace(PH_LO, PH_HI, 2001); _S = np.array([s_of_phi(p) for p in _PH])
def phi_of_s(s): return float(np.interp(s, _S, _PH))           # on the push half


def _ret(u):                                                      # the flywheel carries the ram home: matches the push's speed at dead centre, comes to rest
    return 1.1 * u + 0.8 * u * u - 0.9 * u ** 3


V_END = (PH_LO + 360 - PH_HI) * 1.1 / RET                          # deg/frame at dead centre = the return's start
SST = PITCH * R_STALL                                              # the ram where the first shove stalls
SH0 = 194.0; SHD = N + 6 - SH0; BETA = 3.0                         # the second shove: from the wind-up to dead centre
WIND = 34.0                                                        # how far he draws the ram back before it
def _shove(c):
    """the second shove, in crank degrees: from rest, drawn back, to dead centre at V_END, fast through the middle"""
    u = np.clip((c - SH0) / SHD, 0, 1); a, b = phi_of_s(SST - WIND), PH_HI
    h01, h11 = -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return a + (b - a) * (h01 + BETA * u * u * (1 - u) ** 2) + h11 * SHD * V_END


def crank(c):
    """wheel angle, deg clockwise: one full turn per loop, the cause of everything on the shelf"""
    c = c % N
    if c < 6: return _shove(c + N)
    if c < 6 + RET: return PH_HI + (PH_LO + 360 - PH_HI) * _ret((c - 6) / RET)
    if c < 120: return PH_LO + 360.0
    if c < 142: return PH_LO + (phi_of_s(SST) - PH_LO) * sm((c - 120) / 22)
    if c < SH0: return phi_of_s(_push_s(c))
    return _shove(c)


def _push_s(c):
    """the ram in the stall: straining, jerked back, held while he looks, drawn back further: the wind-up"""
    if c < 150: return SST + 1.0 * np.sin((c - 142) * 2.1) * np.exp(-(c - 142) / 12)              # straining
    if c < 184: return SST - 26 * sm((c - 150) / 6) + 0.6 * np.sin((c - 150) * 0.9) * sm((c - 156) / 4)   # jerks it back, holds it trembling
    return SST - 26 - (WIND - 26) * sm((c - 184) / 10)                                              # draws back for the run


def ram(c):
    """the ram's face offset from rest (px), always from the crank"""
    c = c % N
    if 6 + RET <= c < 120: return 0.0
    return float(s_of_phi(crank(c)))


def row(c):
    """R(c): the row's offset in book widths, R(c + 225) = R(c) + 1. The ram pushes it; nothing pulls it back."""
    c = c % N
    if c < 6: return ram(c) / PITCH
    if c < 120: return 1.0
    if c < 142: return 1 + ram(c) / PITCH
    if c < SH0: return 1 + R_STALL
    return 1 + max(ram(c) / PITCH, R_STALL)


def row_u(c):
    """the row's offset, unwrapped: R(c + 225) = R(c) + 1"""
    return row(c % N) + np.floor(c / N)


LAG = 0.7                                                         # frames per book: the shove runs down the row
def book_p(n, c):
    """where book n stands: it follows the row LAG*j frames late, j = its place counted from the ram"""
    j = n + row_u(c)                                              # roughly its slot number now
    return n + row_u(c - LAG * np.clip(j, 0, 6))


def book_tilt(n, c):
    """lean (deg, + = top to the right): back as it is shoved, rocking as it stops"""
    th = 0.0
    for k in range(0, 14):
        a = book_p(n, c - k + 1) - 2 * book_p(n, c - k) + book_p(n, c - k - 1)
        th += -300 * a * np.exp(-k / 3.0) * np.cos(0.9 * k)
    cc = c % N
    if n + row(c) < 0.5 and 120 <= cc < 132: th += 3.0 * np.exp(-(cc - 120) / 3) * np.sin((cc - 120) * 1.2)     # the new one settles
    if 0.5 <= n + row(c) < 1.5 and 110 <= cc < 128: th += 3.5 * np.exp(-(cc - 111) / 4) * np.sin((cc - 111) * 0.9)  # its landing jolts its neighbour
    return float(np.clip(th, -4.5, 4.5))


def ripple(n, c):
    """the hard shove runs down the row: each book jumps and rocks a beat after the one before (tilt deg, lift px)"""
    j = np.clip(n + row(c), 0, 6); d = ((c % N) - (S2 + 1.4 * j)) % N           # wraps: the last books still rock after frame 0
    if d > 22: return 0.0, 0.0
    return -5.0 * np.exp(-d / 4.5) * np.sin(d * 0.75), -4.0 * np.exp(-d / 3.0) * abs(np.sin(d * 0.9))


def books(c):
    """[(p, x_left, tilt, lift)] for every book standing on the shelf (the overhanging one is tip()'s)."""
    R = row(c); out = []; first = -1 if c % N >= 120 else 0           # older indices are behind the ram: no book there
    for n in range(first, 7):
        p0 = n + R
        if p0 > 5.95: continue
        if p0 < 0.5 and 6 <= c % N < 120: continue              # the first slot is empty until the hopper refills it
        if p0 > 5.6 and tip(c) is not None: continue           # the overhanging book is drawn by tip()
        p = book_p(n, c); rt, rl = ripple(n, c)
        out.append((p, X0 + PITCH * p, float(np.clip(book_tilt(n, c) + rt, -6, 6)), rl))
    return out


def new_book(c):
    """the fresh book out of the hopper: its top y (it slides down out of the spout), or None once seated"""
    c = c % N
    if 88 <= c < 110: u = (c - 88) / 22; return lerp(HOPPER_Y - (BB - BT) - 4, BT, u ** 1.8)
    if 110 <= c < 122: return BT - 11 * np.exp(-(c - 110) / 3) * abs(np.sin((c - 110) * 0.75))   # bounces as it lands
    return None


LAST = 5 * LAG                                                     # the last book's lag
def _last_p(c):                                                   # the overhanging book's p, in the stall and the second shove
    return 5 + row_u(c - LAST) - (1 if (c % N) >= 120 else 0)
def _cross():
    for c in np.arange(SH0, N + 6, 0.05):
        if 5 + row_u(c - LAST) - 1 >= TIP_P: return c
    return S2 + 20
T_CROSS = _cross()                                                # its weight passes the shelf's corner
S2 = float(next(c for c in np.arange(SH0, N, 0.05) if s_of_phi(crank(c)) >= SST))   # the ram meets the row


def tip(c):
    """the overhanging book: (x_left, top_y, angle deg clockwise about the shelf corner), or None"""
    c = c % N
    if 142 <= c < T_CROSS:                                  # the stall: it hangs over, rocks and settles back
        d = c - 142; th = 6.0 * np.exp(-d / 6) * abs(np.sin(d * 0.55))
        for t0, a in ((156, 12.0), (166, 9.0), (175, 11.0)):           # while he stares it teeters on the edge, and stays
            if t0 <= c < t0 + 8: th = max(th, a * np.sin(np.pi * (c - t0) / 8) ** 1.5)
        return X0 + PITCH * _last_p(c), BT, th
    if c >= 142 or c < 6:
        cu = c if c >= 142 else c + N; t = cu - T_CROSS
        p = 5 + row_u(cu - LAST) - 1
        return X0 + PITCH * p, BT, (30 * (t / 10) ** 2 if t > 0 else 0.0)
    return None


def rot_about(p, o, deg):
    """rotate p about o, clockwise on screen (y down)"""
    t = np.radians(deg); d = p - o
    return o + np.array([d[0] * np.cos(t) - d[1] * np.sin(t), d[0] * np.sin(t) + d[1] * np.cos(t)])


def along(v):
    """the clockwise angle that turns a book upside down along direction v (top first, sliding down)"""
    return (np.degrees(np.arctan2(-v[0], v[1])) + 180) % 360


def _chute(s):
    """point and direction on the chute's centre line, s in 0..1"""
    a, b, d = CHUTE
    p = (1 - s) ** 2 * a + 2 * (1 - s) * s * b + s * s * d
    v = 2 * (1 - s) * (b - a) + 2 * s * (d - b)
    return p, v / np.linalg.norm(v)


def falling(c):
    """the leaving book after it lets go of the shelf: (centre x, centre y, angle deg cw, alpha) or None"""
    c = c % N
    if 6 <= c < 11:                                         # turns over and drops into the chute's mouth
        u = (c - 6) / 5
        x6, _, th6 = tip(5.999); p0 = rot_about(np.array([x6 + BW / 2, (BT + BB) / 2]), EDGE, th6); p1, v1 = _chute(0.0)
        x = lerp(p0[0], p1[0], sm(u)); y = lerp(p0[1], p1[1], u * u) - 30 * np.sin(np.pi * u) * (1 - u)
        return x, y, lerp(th6, along(v1), sm(u)), 1.0
    if 11 <= c < 44:                                        # in the trough already moving, faster and faster
        t = (c - 11) / 33; u = 0.3 * t + 0.7 * t * t; p, v = _chute(u)
        return p[0], p[1], along(v), 1.0
    if 44 <= c < 49:                                        # off the lip and into the fire
        u = (c - 44) / 5; p, v = _chute(1.0)
        return lerp(p[0], FURNACE[0], u), lerp(p[1], FURNACE[1], u * u), along(v) + 10 * u, 1 - sm(u * 1.2)
    return None


def flare(c):
    """the furnace's flare as the book burns: 0..1"""
    d = (c - 47) % N
    return np.exp(-d / 18) * (1 - np.exp(-d / 1.5))


PIPE = np.array([[777.0, 150.0], [781.0, 200.0], [766.0, 240.0], [731.0, 265.0], [700.0, 276.0]])
NECK = np.array([[600.0, 330.0], [598.0, 450.0], [596.0, 560.0]])
def along_path(P, u):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.clip(u, 0, 1) * d[-1]
    i = min(int(np.searchsorted(d, t, side="right")) - 1, len(P) - 2); f = (t - d[i]) / max(d[i + 1] - d[i], 1e-6)
    return P[i] * (1 - f) + P[i + 1] * f


DROP_X = 780.0
def feed(c):
    """the next memory arrives from outside: a book falls past the skull's crown and into it (36-46), a lump runs
    down the brass pipe that comes through the bone (46-60), the books in the funnel jump (62-92), a lump runs down
    the funnel's neck (70-88), the spout lets it out (88)"""
    c = c % N; out = {}
    if 30 <= c < 48: u = (c - 30) / 17; out["drop"] = (DROP_X - 6 * u, lerp(-70, 105, u ** 1.7), lerp(-95, 15, u ** 0.8))   # tumbling end over end
    if 46 <= c < 60: out["pipe"] = along_path(PIPE, sm((c - 46) / 14) ** 0.9)
    if 45 <= c < 62: out["puff"] = (c - 45) / 17
    if 61 <= c < 92: d = c - 62; out["jostle"] = (-6.0 * np.exp(-max(d, 0) / 6) * np.sin(max(d, 0) * 0.85 + 0.6) + 6.0 * np.sin(0.6) * np.exp(-max(d, 0) / 1.5) if d >= 0 else 0.0)
    if 70 <= c < 89: out["neck"] = along_path(NECK, ((c - 70) / 18) ** 1.3)
    return out


def glance(c):
    """his head turns to the book that will not fall, and holds: the hesitation (deg)"""
    c = c % N
    return 28.0 * sm((c - 151) / 6) * (1 - sm((c - 178) / 6))


def turn(c):
    """his upper body (deg about the waist, + = toward the books): rears back to look, then leans into the run"""
    c = c % N
    return -7.0 * sm((c - 150) / 5) * (1 - sm((c - 179) / 7)) + 6.0 * sm((c - 183) / 9) * (1 - sm((c - 203) / 10))


def upright(c):
    """he jerks up off the lever to look (0..1), then crouches into it (<0) for the run, and drives through"""
    c = c % N
    return 1.3 * sm((c - 150) / 5) * (1 - sm((c - 180) / 8)) - 0.4 * sm((c - 183) / 9) * (1 - sm((c - 202) / 10))


def effort(c):
    """the shake of the drive (px)"""
    c = c % N
    if 142 <= c < 150: return 1.5 * np.exp(-(c - 142) / 10)
    if 196 <= c < 214: return 1.6 * np.sin(np.pi * (c - 196) / 18)
    return 0.0


def _wrap(d): return (d + N / 2) % N - N / 2
def breath(c, cycles=3, ph=0.0):
    """a slow breath, 0..1, whole cycles per loop: quicker in, slower out"""
    t = 2 * np.pi * (cycles * c / N + ph)
    return 0.5 - 0.5 * np.cos(t + 0.35 * np.sin(t))


def sigh(c):
    """the scholar: three quiet breaths, and a deep one let out after the book goes (0..1 in, negative = out)"""
    return 0.6 * breath(c, 3, 0.1) - 1.4 * np.exp(-(_wrap(c - 6) / 9) ** 2) + 1.0 * np.exp(-(_wrap(c + 8) / 7) ** 2)


def lean(c):
    """how far his weight is on the lever: follows the ram, plus the strain of the stall"""
    return ram(c) / PITCH
