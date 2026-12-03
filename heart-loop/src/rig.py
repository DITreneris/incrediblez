#!/usr/bin/env python3
"""The Heart That Operates Itself: a puppet built from three stills, not a morph of sixteen.

  build/A_1080.png  master: open hand, crank up, rope        (the plate everything sits on)
  build/B_1080.png  the same picture with the hand closed
  build/C_1080.png  the same picture without rope and crank
  build/D_1080.png  the same picture with the hand half closed
(src/prep.py makes these from sources/.)

One wheel turn = one squeeze = 45 frames; five turns = 225 frames = 7.5 s at 30 fps.
Everything is a function of the frame clock, so frame 225 is frame 0.

    python3 src/rig.py --size 1080 [--credit none|top|plate]
"""
import argparse, os, subprocess, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL
import fingers as FG

W, H, FPS, TURN, TURNS = 1080, 1920, 30, 45, 5   # the clock itself lives in timeline.py
N = TURN * TURNS
SUB = 1                          # sub-frames per clock frame: 2 renders the same 7.5 s at 60 fps (450 pictures)
HUB = (538.0, 1314.0)            # wheel axle
WRIST = (567.0, 868.0)           # where the rope leaves the brass lever
ARM = 64.0                       # hub -> crank pin, px
START = 66.0                     # crank angle at frame 0 (deg clockwise from 12 o'clock):
                                 # the first squeeze starts inside the first half second
LIQ_Y = 1320                     # liquid surface inside the sphere
TUBES = ((160, 210, 550, 445), (869, 919, 718, 548))   # x0, x1, liquid level, highest rise
HEART = (500.0, 520.0, 185.0, 255.0)                    # centre x, y and half-axes of the heart body
# glass arches, centre lines from the heart out to each column (the way a squeeze drives the liquid)
PATHS = (((430, 300), (390, 260), (320, 235), (250, 245), (200, 290), (185, 360), (185, 430), (185, 550)),
         ((600, 310), (670, 285), (750, 275), (830, 290), (880, 340), (895, 420), (895, 530), (894, 718)))


# v05: one circuit, one direction. heart -> right arch -> right column -> bottom pipe -> sphere (paddles)
#      -> bottom pipe -> left column -> left arch -> heart
CIRCUIT = ((600, 310), (670, 285), (750, 275), (830, 290), (880, 340), (895, 420), (895, 700), (895, 1180), (880, 1245),
           (840, 1275), (775, 1285), (538, 1300), (300, 1285), (240, 1275), (200, 1245), (185, 1180), (185, 700), (185, 430),
           (185, 360), (200, 290), (250, 245), (320, 235), (390, 260), (430, 300))
LAP = 36.0                       # frames (of a 45-frame turn) the surge takes to come back to the heart
ZOOM, SHIFT_Y = 1.12, -135.0     # v05 framing: the hero larger, the plate on the edge of the caption zone


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def pose(deg):
    """Clockwork steps, never a cross-fade: 0 open, 1 half, 2 closed. Three drawings, each
    held; a blend between two finger positions shows both at once."""
    d = deg % 360
    if d < 124 or d >= 268:
        return 0
    if d < 148 or d >= 236:
        return 1
    return 2


def squeeze(deg):
    """0..1, smooth: what the lever and the liquid follow."""
    d = deg % 360
    return float(sstep(124, 152, d) * (1 - sstep(232, 272, d)))


def load():
    A = cv2.imread("build/A_1080.png").astype(np.float32)
    B = cv2.imread("build/B_1080.png").astype(np.float32)
    C = cv2.imread("build/C_1080.png").astype(np.float32)
    D = cv2.imread("build/D_1080.png").astype(np.float32)        # half-closed hand, aligned and tone-matched
    bl = lambda x, s=2: cv2.GaussianBlur(x, (0, 0), s)
    # the edits came back as smaller JPEGs: bring the two hand poses up to the master's crispness
    B = np.clip(B + 0.7 * (B - bl(B, 1.3)), 0, 255)
    D = np.clip(D + 0.7 * (D - bl(D, 1.3)), 0, 255)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot(xx - HUB[0], yy - HUB[1])

    # --- hand + heart: where A and B differ, grown and feathered
    d = np.maximum(np.abs(bl(A) - bl(B)).mean(2), np.abs(bl(A) - bl(D)).mean(2))
    m = (d > 14).astype(np.uint8)
    m[:230] = 0; m[900:] = 0; m[:, :230] = 0; m[:, 800:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))
    m = cv2.dilate(m, np.ones((31, 31), np.uint8))
    hand = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 9)[..., None]

    # --- rope + crank: where A and C differ
    d = np.abs(bl(A) - bl(C)).mean(2)
    rc = (d > 16).astype(np.uint8); rc[:840] = 0; rc[1400:] = 0; rc[:, :470] = 0; rc[:, 620:] = 0
    rc = cv2.dilate(rc, np.ones((13, 13), np.uint8))
    rcf = cv2.GaussianBlur(rc.astype(np.float32), (0, 0), 3)[..., None]
    plate = A * (1 - rcf) + C * rcf                      # the master with rope and crank taken out

    # --- v05 fingers: jointed chains cut from the master; the plate loses them
    fspr, fcut = FG.build(A)
    plate = FG.clean(plate, fcut, [D, B])
    fsock = FG.sockets(A)
    # --- the brass lever on the wrist: cut out so it can follow the rope
    lb = np.zeros((H, W), np.uint8); lb[786:908, 532:612] = 1
    Ab_ = cv2.GaussianBlur(A, (0, 0), 1.0)
    brassy = ((Ab_[..., 2] - Ab_[..., 0] > 52) & (Ab_[..., 2] > 70) & (Ab_[..., 1] < Ab_[..., 2] - 18)).astype(np.uint8)
    knob = np.zeros((H, W), np.uint8); knob[868:906, 556:592] = 1      # the bound end of the rope rides on the lever
    lm = cv2.morphologyEx((brassy | knob) & lb, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n_, lab_, st_, _ = cv2.connectedComponentsWithStats(lm, 8)
    lm = (lab_ == 1 + int(np.argmax(st_[1:, 4]))).astype(np.uint8)
    lever_spr = (A.copy(), cv2.GaussianBlur(lm.astype(np.float32), (0, 0), 1.0)[..., None])
    plate = cv2.inpaint(np.clip(plate, 0, 255).astype(np.uint8), cv2.dilate(lm, np.ones((7, 7), np.uint8)), 6, cv2.INPAINT_TELEA).astype(np.float32)

    # --- crank sprite: the arm and its knot, cut from A around the hub
    cm = (d > 16).astype(np.uint8); cm[r > 104] = 0
    cm = cv2.morphologyEx(cm, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    cm = cv2.GaussianBlur(cm.astype(np.float32), (0, 0), 1.2)
    S = 120
    x0, y0 = int(HUB[0]) - S, int(HUB[1]) - S
    crank = (A[y0:y0 + 2 * S, x0:x0 + 2 * S].copy(), cm[y0:y0 + 2 * S, x0:x0 + 2 * S].copy())
    # the arm in A leans a little right of vertical; measure it so 0 deg means straight up
    ys, xs = np.where((cm > 0.5) & (r > 45))
    lean = 13.6                                          # knot at (553, 1252) against the hub

    # --- wheel: a clean interior (each ring filled with its own median, dry and wet apart)
    Cb = bl(C, 1.5)
    pm = np.zeros((H, W), np.uint8); fill = plate.copy()
    for half in (0, 1):
        sel = (yy < LIQ_Y) if half == 0 else (yy >= LIQ_Y)
        for r0 in range(44, 204, 3):
            ring = (r >= r0) & (r < r0 + 3) & sel
            if not ring.any():
                continue
            ch = Cb[..., 2] if half == 0 else Cb[..., 1]
            med = np.median(ch[ring])
            hit = ring & (ch > med + (22 if half == 0 else 9))
            pm[hit] = 1
            keep = ring & ~hit
            fill[ring] = np.median(C[keep], axis=0) if keep.sum() > 20 else np.median(C[ring], axis=0)
    pm = cv2.dilate(cv2.morphologyEx(pm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((15, 15), np.uint8))
    pm[(r > 46) & (r < 100)] = 1
    pm[(r > 204) | (r < 44)] = 0
    fill = cv2.GaussianBlur(fill, (0, 0), 4)
    pmf = cv2.GaussianBlur(pm.astype(np.float32), (0, 0), 4)[..., None]
    pmf[r < 43] = 0
    plate = plate * (1 - pmf) + fill * pmf
    hubcap = cv2.GaussianBlur(((r < 43)).astype(np.float32), (0, 0), 1.5)[..., None]

    R = 200
    x0, y0 = int(HUB[0]) - R, int(HUB[1]) - R
    disc = C[y0:y0 + 2 * R, x0:x0 + 2 * R]
    dy, dx = np.mgrid[0:2 * R, 0:2 * R].astype(np.float32) - R
    rr = np.hypot(dx, dy); aa = np.degrees(np.arctan2(dx, -dy))          # 0 = up, clockwise +
    P0 = 9.0                                                              # the upright dry paddle in C
    g = cv2.GaussianBlur(disc, (0, 0), 1.2)[..., 2]
    one = ((np.abs(aa - P0) < 14) & (rr > 46) & (rr < 190) & (g > 92)).astype(np.uint8)
    one = cv2.morphologyEx(one, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(one, 8)
    one = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.float32)
    one = cv2.GaussianBlur(one, (0, 0), 1.0)
    spoke = np.zeros((2 * R, 2 * R), np.float32)
    for k in range(8):
        t = np.radians(45.0 * k)
        cv2.line(spoke, (int(R + 40 * np.sin(t)), int(R - 40 * np.cos(t))), (int(R + 112 * np.sin(t)), int(R - 112 * np.cos(t))), 1.0, 6, cv2.LINE_AA)
    wheel = np.dstack([spoke * 38, spoke * 82, spoke * 132]).astype(np.float32); walpha = spoke.copy()
    for k in range(8):
        M = cv2.getRotationMatrix2D((R, R), -(45.0 * k - P0), 1.0)
        pc = cv2.warpAffine(disc, M, (2 * R, 2 * R), flags=cv2.INTER_CUBIC)
        pa = cv2.warpAffine(one, M, (2 * R, 2 * R), flags=cv2.INTER_LINEAR)
        wheel = wheel * (1 - pa[..., None]) + pc * pa[..., None]
        walpha = np.maximum(walpha, pa)
    shade = (0.84 + 0.28 * sstep(60, 185, rr))[..., None]                         # darker toward the hub
    wheel = wheel * shade
    # under the surface a paddle is seen through the liquid
    wet = sstep(LIQ_Y - 4, LIQ_Y + 10, yy)[int(HUB[1]) - R:int(HUB[1]) + R, int(HUB[0]) - R:int(HUB[0]) + R]
    # --- what the beats drive: all periodic, built from the timeline's own crossings
    closes, rels = TL.crossings(148), TL.crossings(236)
    def after(ts, fn):
        out = np.zeros(N * SUB, np.float32)
        for i in range(N * SUB):
            c = i / SUB
            for t in ts:
                for tt in (t, t - N):
                    if c >= tt:
                        out[i] += fn(c - tt)
        return out
    kick = after(closes, lambda d: np.exp(-d / 2.2))                              # the thump
    recoil = after(rels, lambda d: np.exp(-d / 6.0) * np.sin(2 * np.pi * d / 9.0))  # the spring back
    flush = after(rels, lambda d: np.exp(-d / 8.0))                               # colour returning
    surge = after(closes, lambda d: d)                                            # frames since the last squeeze
    surge = np.array([min([c - t if c >= t else c - t + N for t in closes]) for c in np.arange(N * SUB) / SUB], np.float32)
    # the heart body: a soft window the warp lives in, and the red flesh for the flush
    cxh, cyh, rxh, ryh = HEART
    e = np.sqrt(((xx - cxh) / rxh) ** 2 + ((yy - cyh) / ryh) ** 2)
    win = (1 - sstep(0.85, 1.45, e)) * sstep(330, 470, yy)                        # the vessels on top stay put
    Ab = bl(A, 1.5)
    flesh = (sstep(40, 70, Ab[..., 2] - Ab[..., 1]) * (1 - sstep(0.95, 1.2, e)))[..., None]
    lightmap = (0.55 + 0.45 * (1 - sstep(0, 1500, np.hypot(xx - 150, yy - 250))))[..., None]   # candle, upper left
    glow = np.exp(-(((xx - cxh) / 300.0) ** 2 + ((yy - cyh) / 340.0) ** 2))[..., None]
    # brass and glass that can catch the candle: the plate's own bright warm highlights
    lum = Ab.mean(2)
    spec = (sstep(150, 215, lum) * sstep(10, 45, Ab[..., 2] - Ab[..., 0]))[..., None]
    shine = (sstep(150, 205, lum) * flesh[..., 0])[..., None]                     # the wet shine on the heart
    vign = (1 - 0.30 * sstep(0.55, 1.25, np.hypot((xx - W / 2) / (W / 2), (yy - 860) / (H / 2))))[..., None]
    rs = np.random.default_rng(8)
    dust = dict(x=rs.uniform(170, 900, 60), y=rs.uniform(230, 1500, 60), ph=rs.uniform(0, 1, 60), ph2=rs.uniform(0, 1, 60),
                k=rs.integers(1, 3, 60), k2=rs.integers(1, 4, 60), size=rs.uniform(0.8, 2.0, 60), br=rs.uniform(0.25, 1.0, 60))
    # tube paths, resampled every 4 px
    paths = []
    for P in PATHS:
        P = np.array(P, np.float32); seg = np.hypot(*(P[1:] - P[:-1]).T); L = np.concatenate([[0], np.cumsum(seg)])
        t = np.arange(0, L[-1], 4.0)
        paths.append((np.stack([np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])], 1), t))
    # the circuit, resampled, and each frame's place in its own turn (0..45 from one squeeze to the next)
    Pc = np.array(CIRCUIT, np.float32); seg = np.hypot(*(Pc[1:] - Pc[:-1]).T); Lc = np.concatenate([[0], np.cumsum(seg)])
    tc = np.arange(0, Lc[-1], 4.0)
    circ = (np.stack([np.interp(tc, Lc, Pc[:, 0]), np.interp(tc, Lc, Pc[:, 1])], 1), tc, float(Lc[-1]), float(Lc[10]), float(Lc[12]))
    cl = sorted(closes); phase = np.zeros(N, np.float32)
    for c in range(N):
        prev = max([t for t in cl if t <= c] or [cl[-1] - N]); nxt = min([t for t in cl if t > c] or [cl[0] + N])
        phase[c] = (c - prev) / (nxt - prev) * TURN
    return dict(fsock=fsock, lever_spr=lever_spr, fspr=fspr, circ=circ, phase=phase, kick=kick, recoil=recoil, flush=flush, surge=surge, win=win, flesh=flesh, lightmap=lightmap,
                glow=glow, paths=paths, spec=spec, shine=shine, vign=vign, dust=dust, r=r, xx=xx, yy=yy, A=A, B=B, C=C, D=D, plate=plate, hand=hand, crank=crank, lean=lean, wheel=(wheel, walpha),
                wet=wet, hubcap=hubcap, R=R, S=S)


def rope(img, p0, p1, bow=0.0):
    """A twisted cord from the wrist lever to the crank pin; `bow` px of sideways quiver at its middle."""
    p0 = np.array(p0, np.float32); p1 = np.array(p1, np.float32)
    v = p1 - p0; L = float(np.hypot(*v)); u = v / L; nrm = np.array([-u[1], u[0]], np.float32)
    lay = np.zeros(img.shape[:2], np.float32); col = np.zeros_like(img)
    ts = np.linspace(0, 1, 24)
    pts = np.array([p0 + v * t + nrm * bow * np.sin(np.pi * t) for t in ts])
    ip = [pts.astype(np.int32)]
    cv2.polylines(lay, ip, False, 1.0, 9, cv2.LINE_AA)
    cv2.polylines(col, ip, False, (150, 196, 226), 9, cv2.LINE_AA)
    cv2.polylines(col, [(pts + nrm * 2.2).astype(np.int32)], False, (96, 136, 172), 3, cv2.LINE_AA)   # the shaded side
    for t in np.arange(4, L, 7.0):                                       # the twist
        c = p0 + u * t + nrm * bow * np.sin(np.pi * t / L)
        a = c - nrm * 4 - u * 2.5; b = c + nrm * 4 + u * 2.5
        cv2.line(col, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), (88, 122, 156), 1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.8)[..., None]
    col = cv2.GaussianBlur(col, (0, 0), 0.7)
    sh = cv2.GaussianBlur(np.roll(lay[..., 0], (5, 4), (0, 1)), (0, 0), 3)[..., None]
    img *= (1 - 0.35 * sh)                                               # its shadow on the wood
    return img * (1 - lay) + col * lay


def frame(c, K):
    deg = TL.deg(c)
    s = squeeze(deg)
    s_lag = squeeze(deg - 20)                                            # the liquid answers a moment later
    ix = int(round(c * SUB)) % (N * SUB)
    kick, recoil, flush = float(K["kick"][ix]), float(K["recoil"][ix]), float(K["flush"][ix])
    f = K["plate"].copy()

    # v05 circulation: the squeeze sends one surge round the circuit; it reaches the paddles, then
    # climbs the left column and refills the heart
    d = float(K["surge"][ix])                                            # frames since the hand last closed: the surge travels at one speed
    env = lambda c0, w: float(np.exp(-((d - c0) / w) ** 2))
    fill = env(LAP + 2.5, 4.0)                                           # diastole: the surge is home
    pts, tc, Ltot, tS0, tS1 = K["circ"]
    if d < LAP + 4:
        head = Ltot * min(1.0, d / LAP); tail = head - 330
        lay = np.zeros((H, W), np.float32)
        for lo, hi in ((0, tS0), (tS1, Ltot)):                           # not across the sphere: the paddles take it there
            sel = pts[(tc >= max(tail, lo)) & (tc <= min(head, hi))]
            if len(sel) > 1:
                cv2.polylines(lay, [sel.astype(np.int32)], False, 1.0, 30, cv2.LINE_AA)
        amp = 0.70 * sstep(0, 2, d) * (1 - sstep(LAP, LAP + 4, d))
        a = (cv2.GaussianBlur(lay, (0, 0), 5) * amp)[..., None]
        f = f * (1 - a) + (f * np.array([0.30, 0.22, 0.95], np.float32) + np.array([10, 4, 84], np.float32)) * a
    # the columns: the right one swells as the surge goes down it, the left one as it comes up
    for (x0, x1, lvl, top), rise_k in zip(TUBES, (env(25.5, 5.0), env(9.0, 4.5))):
        rise = int(round((lvl - top) * 0.85 * rise_k))
        if rise > 0:
            y0, y1 = lvl - rise - 12, lvl + 170
            strip = K["plate"][y0 + rise:y1 + rise, x0:x1]
            hh = y1 - y0
            wy = np.ones(hh, np.float32); wy[:12] = np.linspace(0, 1, 12); wy[-90:] = np.linspace(1, 0, 90)
            wx = np.ones(x1 - x0, np.float32); wx[:7] = np.linspace(0, 1, 7); wx[-7:] = np.linspace(1, 0, 7)
            a = (wy[:, None] * wx[None, :])[..., None]
            f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - a) + strip * a

    # the heart: dented where the fingers press (12 %), paler; swollen and flushed when the surge returns (6 %)
    k = 0.05 * s - 0.045 * recoil - 0.06 * fill
    cxh, cyh = HEART[0], HEART[1]
    wv = K["win"]
    def grip(dg):                                                        # the fingers travel for ~7 frames, not 3: no snap
        dd = dg % 360
        return float(sstep(96, 156, dd) * (1 - sstep(228, 282, dd)))
    lag = {fi: 2.0 * grip(deg - 5.0 * (4 - fi)) - 0.22 * recoil for fi in (1, 2, 3, 4)}
    # each fingertip presses its own dent, and the flesh between them bulges
    dx_ = np.zeros((H, W), np.float32); dy_ = np.zeros((H, W), np.float32); touch = np.zeros((H, W), np.float32)
    for fi, tp in FG.tips(lag).items():
        press = float(np.clip(lag[fi] - 0.9, 0, 1.1) / 1.1)
        if press <= 0: continue
        v = np.array([cxh - tp[0], cyh + 60 - tp[1]]); v /= np.hypot(*v)
        r2 = (K["xx"] - tp[0] - 14 * v[0]) ** 2 + (K["yy"] - tp[1] - 14 * v[1]) ** 2
        g = np.exp(-r2 / (2 * 36.0 ** 2)) - 0.50 * np.exp(-r2 / (2 * 78.0 ** 2))
        dx_ += 26.0 * press * g * v[0]; dy_ += 26.0 * press * g * v[1]
        touch += press * np.exp(-r2 / (2 * 30.0 ** 2))
    dx_ *= wv; dy_ *= wv
    dx_ += 6.0 * s * wv                                                   # gripped, the whole heart leans away from the hand
    mx = (cxh + (K["xx"] - cxh) / (1 - k * wv) - dx_).astype(np.float32)
    my = (cyh + (K["yy"] - cyh) / (1 + 0.45 * k * wv - 0.55 * 0.06 * fill * wv) - dy_).astype(np.float32)
    y0, y1, x0, x1 = 230, 900, 230, 800
    f[y0:y1, x0:x1] = cv2.remap(f, mx[y0:y1, x0:x1], my[y0:y1, x0:x1], cv2.INTER_CUBIC)
    f = f * (1 + K["flesh"] * (0.10 * flush + 0.16 * fill - 0.12 * s))  # paler when pressed, flushed when it fills
    f = f * (1 - 0.34 * np.clip(touch, 0, 1) * K["flesh"][..., 0])[..., None]      # contact shadow under each fingertip

    # the fingers: jointed, each a few degrees behind the next, springing open past rest on release
    f = FG.draw(f, K["fspr"], 0.0, lag, socket=K["fsock"])

    # the liquid in the sphere: dragged up on the side the paddles leave by, rocked by each thump
    speed = (TL.deg(c + 0.5) - TL.deg(c - 0.5)) / 8.0                    # 1.0 = the even pace
    ph = c / TURN
    xs_full = K["xx"][0]
    # one heavy wave: the surge breaks in on the right, runs across, and leaves damped ripples behind it
    age = d - TL.KICK_AT
    front = 760.0 - 52.0 * max(age, 0.0)                                  # x of the wave front, moving left
    on = sstep(-2, 0, age) * (1 - sstep(9, 13, age))
    behind = np.clip(xs_full - front, 0, None)
    wave = -36.0 * on * np.exp(-((xs_full - front) / 58.0) ** 2)
    wave = wave - 26.0 * sstep(6, 9, age) * (1 - sstep(11, 17, age)) * np.exp(-np.clip(xs_full - 338, 0, None) / 42.0)   # it rides up the far glass, then falls back
    ripple = 8.0 * sstep(0, 3, age) * float(np.exp(-max(age, 0.0) / 9.0)) * np.sin(behind / 19.0) * np.exp(-behind / 150.0) * (xs_full > front)
    # where the paddles go in (right) and come out (left) the surface is torn a little, more when the wheel runs fast
    churn = sum(2.2 * speed * np.exp(-((xs_full - (HUB[0] + sx * 128)) / 40.0) ** 2) * np.sin(np.radians(8 * deg) * 1.0 + xs_full / 7.0 * sx) for sx in (-1, 1))
    surf = (LIQ_Y - 9.0 * speed * (HUB[0] - xs_full) / 200.0 * 0.5 + 2.0 * kick * np.sin((xs_full - HUB[0]) / 60.0 + c * 0.9)
            + 0.9 * np.sin(2 * np.pi * (xs_full / 96.0 - ph)) + wave + ripple + churn)
    y0b, y1b = LIQ_Y - 50, LIQ_Y + 30
    band = f[y0b:y1b].copy()
    wetsrc = f[y1b:y1b + (y1b - y0b)][::-1]                              # liquid, mirrored up from below
    drysrc = f[y0b - (y1b - y0b):y0b][::-1]                              # dry glass, mirrored down from above
    below = sstep(-1.5, 1.5, K["yy"][y0b:y1b] - surf[None, :])[..., None]
    inside = (K["r"][y0b:y1b] < 203)[..., None]
    f[y0b:y1b] = np.where(inside, drysrc * (1 - below) + wetsrc * below, band)

    # the paddle wheel turns with the crank; three samples across the frame's shutter blur it when it runs free
    R = K["R"]; x0, y0 = int(HUB[0]) - R, int(HUB[1]) - R
    wheel, wal = K["wheel"]
    wc = np.zeros_like(wheel); wa = np.zeros_like(wal)
    for off in (-0.25 / SUB, 0.0, 0.25 / SUB):                             # the same shutter angle at any frame rate
        M = cv2.getRotationMatrix2D((R, R), -TL.deg(c + off), 1.0)
        wc += cv2.warpAffine(wheel, M, (2 * R, 2 * R), flags=cv2.INTER_CUBIC) / 3.0
        wa += cv2.warpAffine(wal, M, (2 * R, 2 * R), flags=cv2.INTER_LINEAR) / 3.0
    dyy = K["yy"][y0:y0 + 2 * R, x0:x0 + 2 * R]; dxx = K["xx"][y0:y0 + 2 * R, x0:x0 + 2 * R]
    depth = dyy - surf[None, x0:x0 + 2 * R]                              # px below the moving surface
    wet = sstep(-4, 10, depth)
    deep = sstep(0, 150, depth)[..., None]
    wetc = wc * (np.array([0.46, 0.54, 0.74], np.float32) - deep * np.array([0.16, 0.20, 0.16], np.float32)) + np.array([4, 2, 20], np.float32)
    # just out of the liquid (the left side, where they rise) a paddle is still wet: darker, with a sheen
    fresh = (sstep(0, 1, (HUB[0] - dxx) / 40.0) * (1 - sstep(0, 150, -depth)) * (1 - wet))[..., None]
    wc = wc * (1 - 0.22 * fresh) + 34.0 * fresh * sstep(110, 190, wc.mean(2))[..., None]
    wc = wc * (1 - wet[..., None]) + wetc * wet[..., None]
    wa = (wa * (1 - 0.32 * wet))[..., None]
    reg = f[y0:y0 + 2 * R, x0:x0 + 2 * R]
    f[y0:y0 + 2 * R, x0:x0 + 2 * R] = reg * (1 - wa) + wc * wa
    lay = np.zeros((H, W), np.float32)                                   # the meniscus
    xsi = np.arange(int(HUB[0]) - 198, int(HUB[0]) + 199, 4)
    cv2.polylines(lay, [np.stack([xsi, surf[xsi]], 1).astype(np.int32)], False, 1.0, 3, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.9)[..., None] * 0.75                                    # a thin dark meniscus, no glow
    f = f * (1 - lay) + np.array([14, 6, 58], np.float32) * lay
    hl = np.zeros((H, W), np.float32)                                                           # broken reflections riding just above it
    for xa in range(int(HUB[0]) - 170, int(HUB[0]) + 170, 46):
        xb = np.arange(xa, xa + 18, 3); cv2.polylines(hl, [np.stack([xb, surf[xb] - 3], 1).astype(np.int32)], False, 1.0, 1, cv2.LINE_AA)
    f = f + cv2.GaussianBlur(hl, (0, 0), 0.8)[..., None] * np.array([60, 70, 110], np.float32) * 0.5
    f = f * (1 - K["hubcap"]) + K["plate"] * K["hubcap"]

    # crank, then the rope to its pin
    S = K["S"]; x0, y0 = int(HUB[0]) - S, int(HUB[1]) - S
    cc, ca = K["crank"]
    M = cv2.getRotationMatrix2D((S, S), -(deg - K["lean"]), 1.0)
    rc_ = cv2.warpAffine(cc, M, (2 * S, 2 * S), flags=cv2.INTER_CUBIC)
    ra = cv2.warpAffine(ca, M, (2 * S, 2 * S), flags=cv2.INTER_LINEAR)[..., None]
    reg = f[y0:y0 + 2 * S, x0:x0 + 2 * S]
    f[y0:y0 + 2 * S, x0:x0 + 2 * S] = reg * (1 - ra) + rc_ * ra
    t = np.radians(deg)
    pin = (HUB[0] + ARM * np.sin(t), HUB[1] - ARM * np.cos(t))
    # the brass lever on the wrist follows the rope: it swings toward the pin and is drawn down as the hand closes
    LP = (568.0, 806.0)                                                  # lever pivot
    la = float(np.clip(0.85 * np.degrees(np.arctan2(pin[0] - WRIST[0], pin[1] - WRIST[1])), -9, 9))
    Ml = cv2.getRotationMatrix2D(LP, la, 1.0); Ml[1, 2] += 4.0 * s
    lc, lal = K["lever_spr"]
    y0l, y1l, x0l, x1l = 770, 930, 510, 640
    Mr = Ml.copy(); Mr[:, 2] += Ml[:, :2] @ np.array([x0l, y0l]) - np.array([x0l, y0l])
    wl = cv2.warpAffine(lc[y0l:y1l, x0l:x1l], Mr, (x1l - x0l, y1l - y0l), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    wal = cv2.warpAffine(lal[y0l:y1l, x0l:x1l], Mr, (x1l - x0l, y1l - y0l), flags=cv2.INTER_LINEAR)[..., None]
    f[y0l:y1l, x0l:x1l] = f[y0l:y1l, x0l:x1l] * (1 - wal) + wl * wal
    lever = tuple(Ml @ np.array([WRIST[0], WRIST[1] + 18.0, 1.0]))
    f = rope(f, lever, pin, bow=5.0 * kick * np.cos(c * 2.4))
    pc_ = (int(round(pin[0] * 4)), int(round(pin[1] * 4)))               # a brass eyelet where the rope is made fast to the crank
    cv2.circle(f, pc_, 44, (22, 40, 62), -1, cv2.LINE_AA, 2); cv2.circle(f, pc_, 36, (58, 104, 150), -1, cv2.LINE_AA, 2)
    cv2.circle(f, pc_, 17, (150, 196, 226), -1, cv2.LINE_AA, 2); cv2.circle(f, (pc_[0] - 12, pc_[1] - 14), 9, (150, 205, 235), -1, cv2.LINE_AA, 2)

    # candlelight: three slow flickers that each fit the loop a whole number of times, and a warm
    # pulse on the heart with every thump
    ph = 2 * np.pi * c / N
    flick = 0.030 * np.sin(7 * ph) + 0.022 * np.sin(11 * ph + 1.3) + 0.014 * np.sin(23 * ph + 0.4)
    f = f * (1 + flick * K["lightmap"])
    f = f + K["glow"] * np.array([6, 16, 44], np.float32) * (0.9 * kick + 0.5 * flush)
    # glints: brass and glass answer the candle harder than wood does; the sphere's rim catches each
    # paddle as it passes (eight to a turn); the heart's wet shine jumps when it is pressed
    f = f + K["spec"] * np.array([70, 110, 140], np.float32) * (flick * 6.0 + 0.10 * kick)
    th = np.radians(-128.0 + 5.0 * np.sin(np.radians(8 * deg)))
    gx, gy = HUB[0] + 196 * np.cos(th), HUB[1] + 196 * np.sin(th)
    rim = np.exp(-(((K["xx"] - gx) / 16.0) ** 2 + ((K["yy"] - gy) / 9.0) ** 2))[..., None]
    f = f + rim * np.array([150, 190, 215], np.float32) * (0.22 + 0.16 * np.cos(np.radians(8 * deg)))
    f = f + K["shine"] * np.array([120, 130, 150], np.float32) * (0.30 * s + 0.20 * flush)
    # dust in the candlelight: every mote's path fits the loop a whole number of times
    D = K["dust"]; lay = np.zeros((H, W), np.float32); p = c / N
    for i in range(len(D["x"])):
        fy = (p * D["k"][i] + D["ph"][i]) % 1.0
        x = D["x"][i] + 22 * np.sin(2 * np.pi * (p * D["k2"][i] + D["ph2"][i]))
        y = D["y"][i] - 70 * fy
        cv2.circle(lay, (int(x), int(y)), 1, float(D["br"][i] * np.sin(np.pi * fy)), -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.3)[..., None]
    f = f + lay * np.array([120, 170, 210], np.float32) * K["lightmap"] * 0.55
    f = f * K["vign"]
    if kick > 0.05:                                                      # the cabinet takes the knock
        M = np.float32([[1, 0, 0.8 * kick * np.cos(c * 2.1)], [0, 1, 2.6 * kick * np.cos(c * 1.3 + 0.6)]])
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if K.get("credit") is not None:
        _, ca, ce = K["credit"]
        f = f * (1 - 0.55 * ce)
        f = f * (1 - ca) + np.array([104, 176, 226], np.float32) * ca
    f = cv2.warpAffine(f, np.float32([[ZOOM, 0, W / 2 * (1 - ZOOM)], [0, ZOOM, SHIFT_Y]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    f = f + 0.35 * (f - cv2.GaussianBlur(f, (0, 0), 1.2))             # the enlargement softens: bring the edge back
    return np.clip(f, 0, 255).astype(np.uint8)


FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fonts", "Cinzel.ttf")


def credit_top(text="PROMPTANATOMY.APP"):
    """The credit lettered in gold on the beam under the top moulding, with a dark edge so it
    holds against the wood. Returns (colour, alpha)."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    f = ImageFont.truetype(FONT, 36); tr = 9
    d0 = ImageDraw.Draw(Image.new("L", (8, 8)))
    ws = [d0.textlength(ch, font=f) for ch in text]
    al = Image.new("L", (W, H), 0); d = ImageDraw.Draw(al)
    x = (W - (sum(ws) + tr * (len(text) - 1))) / 2
    for ch, w in zip(text, ws):
        d.text((x, 96), ch, font=f, fill=255); x += w + tr
    a = np.asarray(al).astype(np.float32) / 255
    edge = np.asarray(al.filter(ImageFilter.GaussianBlur(4))).astype(np.float32) / 255
    return ("top", a[..., None], np.clip(edge * 1.6, 0, 1)[..., None])


def credit_plate(img, cx=540, cy=1544, text="PROMPTANATOMY.APP"):
    """The maker's plate: Prompt Anatomy is the fictional manufacturer of the machines in this
    series, so the name is part of the apparatus and never an overlay. Oxidised brass on the beam
    of the wheel's stand, two rivets, engraved Roman capitals. Its metal is the scene's own brass
    in shade (sampled from the stand bolt and the tube collars), mottled, grimed at the edges and
    lit like the wood under it. Painted into the plate once, so it is fixed to the cabinet in
    every frame and nothing about the lettering can drift or flicker."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    rng = np.random.default_rng(11)
    f = ImageFont.truetype(FONT, 21); tr = 2.2
    d0 = ImageDraw.Draw(Image.new("L", (8, 8)))
    ws = [d0.textlength(ch, font=f) for ch in text]
    tw = sum(ws) + tr * (len(text) - 1)
    pw, ph = int(tw + 46), 38
    x0, y0 = int(cx - pw / 2), int(cy - ph / 2)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    # the light the wood under it already has, so the plate sits in the same shade
    under = cv2.GaussianBlur(img[y0:y0 + ph, x0:x0 + pw].mean(2), (0, 0), 14)
    light = 0.80 + 0.20 * under / (under.mean() + 1e-6)
    mott = cv2.GaussianBlur(rng.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 5)
    mott = mott / (np.abs(mott).max() + 1e-6)
    fine = cv2.GaussianBlur(rng.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 0.8) * 0.05
    tone = (0.92 + 0.14 * mott + fine) * light * (1.06 - 0.16 * yy / ph)
    brass = np.stack([52 * tone, 88 * tone, 126 * tone], 2)                               # BGR, oxidised
    green = np.clip(mott - 0.35, 0, 1)[..., None] * 0.55                                  # a little verdigris
    brass = brass * (1 - green) + np.array([58, 84, 70], np.float32) * green * light[..., None]
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 1), 3, fill=255)
    al = np.asarray(m).astype(np.float32) / 255
    inner = np.asarray(m.filter(ImageFilter.GaussianBlur(3.0))).astype(np.float32) / 255
    brass *= (0.50 + 0.50 * np.clip(inner * 1.25, 0, 1))[..., None]                       # grime gathered at the rim
    brass[1, 3:-3] *= 1.35; brass[2:-2, 1] *= 1.2                                         # worn top and left edges catch light
    brass[-2, 3:-3] *= 0.6; brass[2:-2, -2] *= 0.7
    t = Image.new("L", (pw, ph), 0); d = ImageDraw.Draw(t)
    x = (pw - tw) / 2
    for ch, w in zip(text, ws):
        d.text((x, ph / 2 - 15), ch, font=f, fill=255); x += w + tr
    ta = np.asarray(t).astype(np.float32) / 255
    lip = np.clip(np.roll(ta, (1, 1), (0, 1)) - ta, 0, 1)[..., None]                      # the lit far wall of each cut
    shade = np.clip(np.roll(ta, (-1, -1), (0, 1)) - ta, 0, 1)[..., None]
    brass = brass * (1 + 0.68 * lip) * (1 - 0.30 * shade)                                 # v05: engraving 15 % harder
    brass = brass * (1 - 0.97 * ta[..., None]) + np.array([6, 11, 18], np.float32) * 0.97 * ta[..., None]
    for sx in (11, pw - 12):                                                              # rivets
        cv2.circle(brass, (sx, ph // 2), 4, (30, 54, 80), -1, cv2.LINE_AA)
        cv2.circle(brass, (sx - 1, ph // 2 - 1), 2, (96, 150, 190), -1, cv2.LINE_AA)
        cv2.circle(brass, (sx, ph // 2), 5, (16, 28, 40), 1, cv2.LINE_AA)
    sh = np.zeros(img.shape[:2], np.float32); sh[y0 + 2:y0 + ph + 2, x0 + 1:x0 + pw + 1] = al
    img *= (1 - 0.6 * cv2.GaussianBlur(sh, (0, 0), 2.2))[..., None]                       # a tight contact shadow
    reg = img[y0:y0 + ph, x0:x0 + pw]
    img[y0:y0 + ph, x0:x0 + pw] = reg * (1 - al[..., None]) + brass * al[..., None]
    pad = 6                                                                               # the picture's own softness
    r = img[y0 - pad:y0 + ph + pad, x0 - pad:x0 + pw + pad]
    img[y0 - pad:y0 + ph + pad, x0 - pad:x0 + pw + pad] = cv2.GaussianBlur(r, (0, 0), 0.55)
    return img


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=540)
    ap.add_argument("--out", default="build")
    ap.add_argument("--credit", choices=["none", "top", "plate"], default="plate")
    ap.add_argument("--fps", type=int, default=30, choices=[30, 60])
    ap.add_argument("--part", default="0/1", help="k/n: render every n-th picture starting at k (parallel runs)")
    ap.add_argument("--stills", action="store_true", help="only write the check stills")
    a = ap.parse_args()
    SUB = a.fps // 30
    K = load()
    K["credit"] = credit_top() if a.credit == "top" else None
    if a.credit == "plate":
        K["plate"] = credit_plate(K["plate"])
    os.makedirs(a.out, exist_ok=True)
    if a.stills:
        for c in (0, 8, 13, 20, 30, 40, 150):
            cv2.imwrite("%s/still_%03d.png" % (a.out, c), frame(c, K))
        raise SystemExit
    fd = os.path.join(a.out, "f" if a.fps == 30 else "f60"); os.makedirs(fd, exist_ok=True)
    hh = a.size * 16 // 9
    k0, kn = (int(x) for x in a.part.split("/"))
    for i in range(k0, N * SUB, kn):
        im = frame(i / SUB, K)
        if a.size != W:
            im = cv2.resize(im, (a.size, hh), interpolation=cv2.INTER_AREA)
        cv2.imwrite("%s/f%03d.png" % (fd, i), im)
    if kn > 1:
        raise SystemExit
    mp4 = "%s/heart_%d_silent%s.mp4" % (a.out, a.size, "" if a.fps == 30 else "_60")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps),
                    "-i", os.path.join(fd, "f%03d.png"),
                    "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "slow",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-color_range", "tv", "-movflags", "+faststart", mp4], check=True)
    print(mp4)
