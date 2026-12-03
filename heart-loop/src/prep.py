#!/usr/bin/env python3
"""Bring the four generated stills onto one grid: build/{A,B,C,D}_1080.png.

  sources/A_master.png   the master: open hand, crank up, rope       (1512 x 2688)
  sources/B_closed.jpg   edit of A: hand closed                      (1449 x 2576)
  sources/C_nocrank.jpg  edit of A: rope and crank arm removed       (1449 x 2576)
  sources/D_half.jpg     edit of A: hand half closed                 (1438 x 2576, cropped narrower)

The edits come back smaller, slightly warmer and softer than the master, and D came back about
11 px narrower, so stretched to size it sat 5 px off at the edges. Each edit is resized, D is
aligned to A (affine ECC on everything but the hand), and each is tone-matched to A on the parts
of the cabinet that must not change. Prints the structure correlation there: 1.0 is the same
drawing; under about 0.95 the generator redrew the wood and the still should be made again.
"""
import os
import cv2
import numpy as np

A = cv2.imread("sources/A_master.png")
H, W = A.shape[:2]
f = lambda v: int(v * H / 1920)
g = lambda v: int(v * W / 1080)
static = np.zeros((H, W), bool)
static[0:f(330)] = 1; static[f(300):f(1500), :g(150)] = 1
static[f(300):f(1500), g(930):] = 1; static[f(1560):] = 1
bl = lambda x: cv2.GaussianBlur(x, (0, 0), 2.5)
hp = lambda x: bl(x) - cv2.GaussianBlur(x, (0, 0), 12)
gray = lambda x: cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
os.makedirs("build", exist_ok=True)
cv2.imwrite("build/A_1080.png", cv2.resize(A, (1080, 1920), interpolation=cv2.INTER_AREA))
Af = A.astype(np.float32)
for name, src, align in (("B", "B_closed.jpg", False), ("C", "C_nocrank.jpg", False), ("D", "D_half.jpg", True)):
    X = cv2.resize(cv2.imread("sources/" + src), (W, H), interpolation=cv2.INTER_LANCZOS4)
    if align:
        sc = 0.5
        a = cv2.resize(gray(A), None, fx=sc, fy=sc); d = cv2.resize(gray(X), None, fx=sc, fy=sc)
        mask = np.full(a.shape, 255, np.uint8)
        mask[int(f(250) * sc):int(f(900) * sc), int(g(230) * sc):int(g(800) * sc)] = 0      # not the hand
        M = np.eye(2, 3, dtype=np.float32)
        _, M = cv2.findTransformECC(a, d, M, cv2.MOTION_AFFINE,
                                    (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), mask, 5)
        M[:, 2] /= sc
        X = cv2.warpAffine(X, M, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP,
                           borderMode=cv2.BORDER_REPLICATE)
    X = X.astype(np.float32)
    for c in range(3):
        p = np.polyfit(X[..., c][static], Af[..., c][static], 1)
        X[..., c] = np.clip(X[..., c] * p[0] + p[1], 0, 255)
    corr = np.corrcoef(hp(gray(Af))[static], hp(gray(X))[static])[0, 1]
    print("%s  structure correlation with the master in the static cabinet: %.3f%s"
          % (name, corr, "" if corr > 0.95 else "   <- REDRAWN, generate again"))
    cv2.imwrite("build/%s_1080.png" % name, cv2.resize(X.astype(np.uint8), (1080, 1920), interpolation=cv2.INTER_AREA))
