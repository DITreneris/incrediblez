"""The runner: four poses of one stride from the Gemini cycle sheet (grey ground), keyed, scaled to the size he has
in the master (398 px from hair to shoe) and stood on the slats. The sheet's second row repeats the first (measured:
poses 5-8 differ from 1-4 less than neighbours differ), so the stride's other half is NOT in the sheet: the legs
are to be rigged (next step). Here the poses are only placed, to judge size, light and contact."""
import cv2, numpy as np, os
from paths import FILM, build
BOX = ((70, 32, 335, 456), (456, 32, 274, 456), (828, 27, 263, 462), (1183, 19, 293, 410))   # stride, plant, pass, flight
HEADX = (118, 500, 880, 1293)                                # the head's centre x in each box, on the sheet
K = 398 / 456.0                                              # sheet to film
FEET_Y, HEAD_X = 895.0, 424.0                                # where the master's runner stands: shoe line, head centre
_S = cv2.imread(os.path.join(FILM, 'sources', 'runner_cycle.png')).astype(np.float32)
def pose(i):
    x, y, w, h = BOX[i]; p = 6
    c = _S[y - p:y + h + p, x - p:x + w + p]
    bg = np.float32([127, 127, 128])
    d = np.abs(c - bg).max(2)
    sat = c.max(2) - c.min(2)
    a = np.clip((np.maximum(d, sat * 1.5) - 14) / 16, 0, 1)
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    a = cv2.erode(a, np.ones((3, 3), np.uint8)); a = cv2.GaussianBlur(a, (0, 0), 0.8)
    sz = (int(round(c.shape[1] * K)), int(round(c.shape[0] * K)))
    return cv2.resize(c, sz, interpolation=cv2.INTER_AREA), cv2.resize(a, sz, interpolation=cv2.INTER_AREA), (HEADX[i] - x + p) * K
GROUND = (0, 0, 0, 52)                                       # px the lowest shoe is above the shoe line (flight)
def put(o, i, dx=0.0, dy=0.0, tone=(0.80, 0.84, 0.92)):
    """o with pose i; tone (B,G,R) brings the sheet's daylight down to the wheel's candlelight"""
    c, a, hx = pose(i); h, w = a.shape
    x0 = int(round(HEAD_X - hx + dx)); y0 = int(round(FEET_Y - GROUND[i] - h + 6 * K + dy))
    c = c * np.float32(tone)
    sh = np.zeros(o.shape[:2], np.float32); sh[y0:y0 + h, x0:x0 + w] = a
    sh = cv2.GaussianBlur(np.roll(np.roll(sh, 8, 1), 3, 0), (0, 0), 6)[..., None] * 0.28      # his shadow on the wheel's back, away from the candle
    o = o * (1 - sh)
    o[y0:y0 + h, x0:x0 + w] = o[y0:y0 + h, x0:x0 + w] * (1 - a[..., None]) + c * a[..., None]
    return o
