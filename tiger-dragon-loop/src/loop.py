#!/usr/bin/env python3
"""Tiger & Dragon emblem: a seamless 6 s loop (4 bars of 4/4 at 160 BPM, 180 frames at 30 fps).

Everything that moves is a function of the frame clock with a period that divides 180, so the
loop is exact by construction (docs/rules-loops.md S3). Two motions to compare:

  A  turn    the whole disc makes one full revolution per loop
  B  living  the disc holds upright and breathes; a gold glint runs the rim once per loop,
             the smoke field behind it turns, and the two halves take the beat in turn

    python3 src/loop.py A [--size 540] [--out build]
"""
import argparse
import os
import shutil
import subprocess

import cv2
import numpy as np

from timeline import FPS, BAR, N     # 45 frames = one bar of 4/4 at 160 BPM; 180 frames = 6.0 s
TURNS, ROCK = 1, 22.0
GOLD = np.array([255, 205, 120], np.float32)
EMBER = np.array([255, 150, 70], np.float32)


def disc_from(path):
    """Read the artwork, make the disc a true circle, return a square RGB crop + its mask.
    The source disc is 882 x 903 - an ellipse. Rotating an ellipse wobbles, so fix it first."""
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB).astype(np.float32)
    m = (im.max(2) > 42).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    _, _, st, ce = cv2.connectedComponentsWithStats(m, 8)
    k = 1 + int(np.argmax(st[1:, 4]))
    x, y, w, h, _ = st[k]
    cx, cy = ce[k]
    if w != h:                                     # de-squash: scale x so the disc is round
        s = h / float(w)
        im = cv2.resize(im, (int(round(im.shape[1] * s)), im.shape[0]), interpolation=cv2.INTER_CUBIC)
        cx *= s
    R = h / 2.0
    S = int(round(R * 2.10))                       # a little air around the rim
    X, Y = np.mgrid[0:S, 0:S].astype(np.float32)
    out = np.zeros((S, S, 3), np.float32)
    x0, y0 = int(round(cx - S / 2)), int(round(cy - S / 2))
    sx0, sy0 = max(0, x0), max(0, y0)
    sx1, sy1 = min(im.shape[1], x0 + S), min(im.shape[0], y0 + S)
    out[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = im[sy0:sy1, sx0:sx1]
    rr = np.sqrt((X - S / 2) ** 2 + (Y - S / 2) ** 2)
    mask = np.clip((R + 1.0 - rr), 0, 1)[..., None]          # 1 inside the rim, soft at the edge
    return out * mask, mask, R


def halves(disc, mask):
    """The red half and the pale half, from the picture itself: redness and brightness."""
    r, g, b = disc[..., 0], disc[..., 1], disc[..., 2]
    red = ((r - g) > 28) & (r > 70)
    pale = (disc.mean(2) > 95) & ((r - b) < 70)
    k = np.ones((25, 25), np.uint8)
    red = cv2.morphologyEx(red.astype(np.uint8), cv2.MORPH_CLOSE, k)
    pale = cv2.morphologyEx(pale.astype(np.uint8), cv2.MORPH_CLOSE, k)
    blur = lambda a: cv2.GaussianBlur(a.astype(np.float32), (0, 0), 30)[..., None] * mask
    return blur(red), blur(pale)


FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "fonts") + "/"


def credit_layer(W, H, text="PROMPTANATOMY.APP"):
    """The credit in the top band: TikTok and Reels cover the bottom of the frame and the right
    edge. Cinzel letter-spaced in a dim gold, the same treatment as Every Night at Midnight."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONTS + "Cinzel.ttf", int(W / 33.0))
    tr = W / 150.0
    ws = [d.textlength(c, font=f) for c in text]
    x = (W - (sum(ws) + tr * (len(text) - 1))) / 2
    y = H * 0.155
    for c, w in zip(text, ws):
        d.text((x, y), c, font=f, fill=(150, 114, 66))
        x += w + tr
    return np.asarray(im).astype(np.float32)


def build(variant, W, out_dir, src, credit=None):
    H = W * 16 // 9
    disc, dmask, R0 = disc_from(src)
    S0 = disc.shape[0]
    S = int(round(W * 0.96))                                  # the disc fills the frame's width
    disc = cv2.resize(disc, (S, S), interpolation=cv2.INTER_AREA)
    dmask = cv2.resize(dmask[..., 0], (S, S), interpolation=cv2.INTER_AREA)[..., None]
    R = R0 * S / S0
    red_h, pale_h = halves(disc, dmask)

    CX, CY = W // 2, int(H * 0.455)                           # above centre: clear of the caption zone
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rad = np.sqrt((xx - CX) ** 2 + (yy - CY) ** 2)
    ang = np.arctan2(yy - CY, xx - CX)

    halo = np.exp(-((rad - R) / (R * 0.55)) ** 2) * 0.55      # where the smoke lives
    rng = np.random.default_rng(3)
    smoke = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), W / 26.0)
    smoke = (smoke - smoke.min()) / (smoke.max() - smoke.min())
    ring = np.exp(-((rad - R * 0.985) / (R * 0.022)) ** 2)    # the gold rim

    NP = 46                                                    # embers: every path repeats over the loop
    P = dict(a0=rng.uniform(0, 2 * np.pi, NP), rr=rng.uniform(0.35, 1.12, NP),
             ky=rng.integers(1, 3, NP), ph=rng.uniform(0, 1, NP), ph2=rng.uniform(0, 1, NP),
             kx=rng.integers(1, 3, NP), size=rng.uniform(1.0, 2.6, NP), br=rng.uniform(0.3, 1.0, NP))

    os.makedirs(out_dir, exist_ok=True)
    frames_dir = os.path.join(out_dir, "f_" + variant)
    shutil.rmtree(frames_dir, ignore_errors=True)
    os.makedirs(frames_dir)

    for c in range(N):
        p = c / N                                              # 0..1 over the loop
        bar = c / BAR                                          # 0..4
        beat = (c % BAR) / BAR                                 # 0..1 inside the bar
        swell = (0.5 + 0.5 * np.cos(2 * np.pi * beat)) ** 2    # a soft pulse on every downbeat

        if variant == "A":
            rot, breath = 360.0 * TURNS * p, 1.0
        elif variant == "C":
            # a rocking turn: never inverts, and sin() makes it exactly periodic
            rot, breath = ROCK * np.sin(2 * np.pi * p), 1.0 + 0.008 * np.sin(2 * np.pi * p * 2)
        else:
            rot, breath = 0.0, 1.0 + 0.011 * np.sin(2 * np.pi * p * 2)   # two breaths per loop

        M = cv2.getRotationMatrix2D((S / 2, S / 2), rot, breath)
        d = cv2.warpAffine(disc, M, (S, S), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0))
        dm = cv2.warpAffine(dmask[..., 0], M, (S, S), flags=cv2.INTER_CUBIC, borderValue=0)[..., None]
        rh = cv2.warpAffine(red_h[..., 0], M, (S, S), flags=cv2.INTER_CUBIC, borderValue=0)[..., None]
        ph_ = cv2.warpAffine(pale_h[..., 0], M, (S, S), flags=cv2.INTER_CUBIC, borderValue=0)[..., None]

        # The two halves take the beat in turn. Crossfaded on a cosine of period two bars, never
        # switched: switching at the bar line put the swap exactly where the glow peaks, which
        # popped at three bar lines and at the seam (caught by loop_gate L1: seam 6.0 against 1.0).
        s = 0.5 + 0.5 * np.cos(np.pi * c / BAR)
        side = s * rh + (1.0 - s) * ph_
        d = d * (1.0 + 0.16 * swell * side) + 26.0 * swell * side * (GOLD / 255.0)

        canvas = np.zeros((H, W, 3), np.float32)
        x0, y0 = CX - S // 2, CY - S // 2
        canvas[y0:y0 + S, x0:x0 + S] = d
        discmask = np.zeros((H, W, 1), np.float32)
        discmask[y0:y0 + S, x0:x0 + S] = dm

        # the smoke field turns once per loop (variant B's rotation lives here, not in the faces)
        sm = cv2.warpAffine(smoke, cv2.getRotationMatrix2D((CX, CY), -360.0 * p, 1.0), (W, H))
        canvas += (sm * halo * (1 - discmask[..., 0]) * (26 + 10 * swell))[..., None] * (EMBER / 255.0)

        # a gold glint running the rim, once per loop
        th = 2 * np.pi * p - np.pi / 2
        dth = np.abs(np.mod(ang - th + np.pi, 2 * np.pi) - np.pi)
        glint = np.exp(-(dth / 0.33) ** 2) * ring
        canvas += glint[..., None] * GOLD * (0.55 + 0.25 * swell)

        # embers, each on a path whose period divides the loop
        L = np.zeros((H, W), np.float32)
        for i in range(NP):
            fy = (p * P["ky"][i] + P["ph"][i]) % 1.0
            a = P["a0"][i] + 0.5 * np.sin(2 * np.pi * (p * P["kx"][i] + P["ph2"][i]))
            r_ = R * (P["rr"][i] + 0.30 * fy)
            x, y = int(CX + r_ * np.cos(a)), int(CY + r_ * np.sin(a) - fy * H * 0.07)
            if 0 <= x < W and 0 <= y < H:
                b = P["br"][i] * np.sin(np.pi * fy) * (0.55 + 0.45 * swell)
                cv2.circle(L, (x, y), max(1, int(P["size"][i] * W / 540)), float(b), -1, cv2.LINE_AA)
        canvas += cv2.GaussianBlur(L, (0, 0), 1.7)[..., None] * EMBER * 0.75

        canvas *= (1.0 - 0.33 * np.clip((rad / (W * 0.95)) ** 2, 0, 1))[..., None]   # vignette
        if credit is not None:
            canvas += credit                        # static: it adds nothing to the seam
        canvas += rng.normal(0, 1.1, (H, W, 1)).astype(np.float32)                   # grain
        cv2.imwrite(os.path.join(frames_dir, "f%03d.png" % c),
                    cv2.cvtColor(np.clip(canvas, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))

    mp4 = os.path.join(out_dir, "tiger_dragon_%s_%d.mp4" % (variant, W))
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
         "-i", os.path.join(frames_dir, "f%03d.png"),
         "-vf", "scale=out_color_matrix=bt709:out_range=tv",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "slow",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-color_range", "tv", "-movflags", "+faststart", mp4], check=True)
    print(mp4, "%d frames, %.2f s" % (N, N / FPS))
    return mp4


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("variant", choices=["A", "B", "C"])
    ap.add_argument("--turns", type=int, default=1, help="A: whole turns per loop")
    ap.add_argument("--rock", type=float, default=22.0, help="C: degrees each way")
    ap.add_argument("--size", type=int, default=540)
    ap.add_argument("--out", default="build")
    ap.add_argument("--src", default="sources/emblem_12.png")
    ap.add_argument("--credit", action="store_true", help="PROMPTANATOMY.APP in the top band")
    a = ap.parse_args()
    globals()["TURNS"], globals()["ROCK"] = a.turns, a.rock
    cr = credit_layer(a.size, a.size * 16 // 9) if a.credit else None
    build(a.variant, a.size, a.out, a.src, cr)
