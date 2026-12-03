#!/usr/bin/env python3
"""Bring the sources to one 1080x1920 frame.

  sources/A_master.png   nose_01: fan open, lungs full. Every frame starts from it.
  sources/B_folded.png   nose_09: fan folded, lungs empty. Read for measurements only.
  sources/P_clean.jpg    an edit of A with the fan, its pivot, the rod and the crank arm taken out
  sources/S_sneeze.jpg   an edit of A with the nose hair blown out; only the hair is taken from it

The edits come back a little off; affine ECC on the parts that should not have changed puts them
back on the master. The clean plate's wall was repainted greener, so it is tone-matched to the
master's wall (per channel) before it is used. Writes build/A.png, B.png, P.png, S.png.
"""
import os
import cv2
import numpy as np

W, H = 1080, 1920


def load(p):
    x = cv2.imread(p)
    return cv2.resize(x, (W, H), interpolation=cv2.INTER_AREA) if x.shape[:2] != (H, W) else x


def align(A, X, boxes):
    ga = cv2.cvtColor(A, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gx = cv2.cvtColor(X, cv2.COLOR_BGR2GRAY).astype(np.float32)
    keep = np.zeros((H, W), np.uint8)
    for y0, y1, x0, x1 in boxes:
        keep[y0:y1, x0:x1] = 255
    s = 0.5
    M = np.eye(2, 3, dtype=np.float32)
    cc, M = cv2.findTransformECC(cv2.resize(ga, None, fx=s, fy=s), cv2.resize(gx, None, fx=s, fy=s), M, cv2.MOTION_AFFINE,
                                 (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 400, 1e-7), cv2.resize(keep, None, fx=s, fy=s), 5)
    M[:, 2] /= s
    return cv2.warpAffine(X, M, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE), cc


if __name__ == "__main__":
    os.makedirs("build", exist_ok=True)
    A = load("sources/A_master.png")
    # the fan's mask: the gold above the nose, as one filled shape (rig.py trims the rod off it)
    Af0 = A.astype(np.float32)
    yy0, xx0 = np.mgrid[0:H, 0:W]
    m = ((Af0[..., 2] > 85) & (Af0[..., 2] - Af0[..., 0] > 28) & (yy0 < 640) & (yy0 > 20)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    m = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(m, cs, -1, 1, -1)
    np.save("build/fanmask.npy", m)
    B = load("sources/B_folded.png")
    LUNGS_NOSE = ((1180, 1840, 60, 1020), (560, 1100, 200, 560))
    P, c1 = align(A, load("sources/P_clean.jpg"), LUNGS_NOSE)
    S, c2 = align(A, load("sources/S_sneeze.jpg"), LUNGS_NOSE)
    # tone: fit the plate's wall to the master's wall where neither has the fan or the machine
    Af, Pf = A.astype(np.float32), P.astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    fan = np.load("build/fanmask.npy") if os.path.exists("build/fanmask.npy") else None
    wall = ((yy > 40) & (yy < 1150) & (xx > 45) & (xx < 1035) & (Af.max(2) < 70))
    if fan is not None:
        wall &= cv2.dilate(fan, np.ones((71, 71), np.uint8)) == 0     # and its painted shadow
    wall &= ~((xx > 190) & (xx < 930) & (yy > 560))                          # not the nose or the drum
    out = np.empty_like(Pf)
    for ch in range(3):
        a, b = Pf[..., ch][wall], Af[..., ch][wall]
        k = np.polyfit(a, b, 1)
        out[..., ch] = Pf[..., ch] * k[0] + k[1]
    # the plate's own light under the fan (a halo, a smudge) is not the master's: keep the plate's
    # grain, and take the light from the master's wall around it, carried smoothly across the gap
    # the master's wall light, as a smooth surface fitted to the wall around the fan (no blobs)
    ys, xs = np.where(wall)
    sel = np.random.default_rng(0).choice(len(ys), min(len(ys), 60000), replace=False)
    ys, xs = ys[sel] / H, xs[sel] / W
    X = np.column_stack([np.ones_like(xs), xs, ys, xs * xs, ys * ys, xs * ys, xs ** 3, ys ** 3])
    gy, gx = yy / H, xx / W
    G = np.stack([np.ones_like(gx), gx, gy, gx * gx, gy * gy, gx * gy, gx ** 3, gy ** 3], -1)
    lo_a = np.empty_like(Af)
    sm = cv2.GaussianBlur(Af, (0, 0), 6)
    for ch in range(3):
        k = np.linalg.lstsq(X, sm[..., ch][(ys * H).astype(int), (xs * W).astype(int)], rcond=None)[0]
        lo_a[..., ch] = G @ k
    lo_p = cv2.GaussianBlur(out, (0, 0), 25)
    relit = out - lo_p + lo_a
    zone = cv2.GaussianBlur(((yy < 640) & ~((xx > 560) & (yy > 600))).astype(np.float32), (0, 0), 20)[..., None]   # only where the fan was
    P = np.clip(out * (1 - zone) + relit * zone, 0, 255).astype(np.uint8)
    for n, x in (("A", A), ("B", B), ("P", P), ("S", S)):
        cv2.imwrite("build/%s.png" % n, x)
    print("plate on master: ecc %.3f; sneeze edit: ecc %.3f" % (c1, c2))
