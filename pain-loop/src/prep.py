#!/usr/bin/env python3
"""Bring the two source stills to one 1080x1920 frame.

  sources/A_master.png   the master: knife up, bell, striker, thread, rope, crank knob
  sources/P_clean.jpg    the same cabinet with every moving part taken out (an edit of the master)

The clean plate is an edit, so it comes back a hair off: affine ECC on the parts that should not
have changed (hand, tray, base, pillars) puts it back on the master, and an unsharp mask gives it
the master's grain. Writes build/A_1080.png and build/P_1080.png.
"""
import os
import cv2
import numpy as np

W, H = 1080, 1920
KEEP = ((900, 1130, 180, 880), (500, 610, 270, 830), (1640, 1920, 0, 1080), (300, 1600, 0, 70), (300, 1600, 1010, 1080))

if __name__ == "__main__":
    os.makedirs("build", exist_ok=True)
    A = cv2.imread("sources/A_master.png")
    if A.shape[:2] != (H, W):
        A = cv2.resize(A, (W, H), interpolation=cv2.INTER_AREA)
    P = cv2.resize(cv2.imread("sources/P_clean.jpg"), (W, H), interpolation=cv2.INTER_AREA)
    ga = cv2.cvtColor(A, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gp = cv2.cvtColor(P, cv2.COLOR_BGR2GRAY).astype(np.float32)
    keep = np.zeros((H, W), np.uint8)
    for y0, y1, x0, x1 in KEEP:
        keep[y0:y1, x0:x1] = 255
    s = 0.5
    M = np.eye(2, 3, dtype=np.float32)
    cc, M = cv2.findTransformECC(cv2.resize(ga, None, fx=s, fy=s), cv2.resize(gp, None, fx=s, fy=s), M, cv2.MOTION_AFFINE,
                                 (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 400, 1e-7), cv2.resize(keep, None, fx=s, fy=s), 5)
    M[:, 2] /= s
    P = cv2.warpAffine(P, M, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    Pf = P.astype(np.float32)
    P = np.clip(Pf + 0.9 * (Pf - cv2.GaussianBlur(Pf, (0, 0), 1.4)), 0, 255).astype(np.uint8)
    cv2.imwrite("build/A_1080.png", A)
    cv2.imwrite("build/P_1080.png", P)
    hp = lambda x: cv2.GaussianBlur(x, (0, 0), 2.5) - cv2.GaussianBlur(x, (0, 0), 12)
    k = keep > 0
    g2 = cv2.cvtColor(P, cv2.COLOR_BGR2GRAY).astype(np.float32)
    print("plate on master: ecc %.3f, structure %.3f on the untouched parts" % (cc, np.corrcoef(hp(ga)[k], hp(g2)[k])[0, 1]))
