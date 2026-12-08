"""What is the same on every frame: the parts in front of the gear, the title, the maker's plate."""
import cv2, numpy as np
from PIL import Image, ImageDraw
from paths import build
import plate_title_lib as PTL
import gear as G
H, W = 1920, 1080
_P = cv2.imread(build('plate.png')).astype(np.float32)
yy, xx = np.mgrid[:H, :W].astype(np.float32)
def _front():
    """hub, post, crank lever, fist and handle as they are in the still (until the arm is rigged)"""
    r = np.hypot(xx - G.C[0], yy - G.C[1])
    m = (r <= 34) | ((np.abs(xx - 643) <= 13) & (yy > G.C[1]))
    lev = np.zeros((H, W), np.uint8); cv2.line(lev, (int(G.C[0]), int(G.C[1])), (690, 632), 1, 20)
    wall = np.float32([70, 112, 150])
    box = (xx > 648) & (xx < 765) & (yy > 572) & (yy < 652)
    notwall = np.abs(_P - _P[640:660, 770:790].reshape(-1, 3).mean(0)).max(2) > 26
    m = m | (lev > 0) | (box & notwall)
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8)[..., None]
FRONT = _front()
def front(o): return o * (1 - FRONT) + _P * FRONT
# ---- title: one layer, the same pixels on every frame (rules-loops section 10): the wall darkened behind it with no edge,
# full paint, a cut edge, the heaviest weight
LINES = (("RAT", 58), ("RACE.", 58)); TX, TY, LEAD = 384, 300, 1.0     # ends at x 576: the devil's head starts at 597 and shakes
def _title():
    ink = Image.new("L", (W, H), 0); d = ImageDraw.Draw(ink); y = TY
    for text, size in LINES:
        f = PTL.font(size, "Black"); PTL.tracked(d, (TX, y), text, f, 255, 0.04); y += int(size * LEAD)
    return np.asarray(ink, np.float32) / 255
TI = _title(); _ys, _xs = np.where(TI > 0.1); TBOX = (_xs.min() - 28, _ys.min() - 22, _xs.max() + 28, _ys.max() + 24)
_blk = np.zeros((H, W), np.float32); _blk[TBOX[1]:TBOX[3], TBOX[0]:TBOX[2]] = 1; _blk = cv2.GaussianBlur(_blk, (0, 0), 26)[..., None]
_sh = cv2.GaussianBlur(np.roll(np.roll(TI, 3, 0), 3, 1), (0, 0), 1.3)[..., None] * 0.85; _ti = cv2.GaussianBlur(TI, (0, 0), 0.5)[..., None]
def title(o):                                                # o is BGR here
    o = o * (1 - _blk * 0.45); o = o * (1 - _sh) + np.float32([9, 18, 28]) * _sh
    return o * (1 - _ti) + np.float32([140, 198, 226]) * _ti
PLATE_BOX = (770, 961, 950, 991)                             # the shelf's front edge, under the devil: fixed, wooden, as in the series
def maker(o):
    rgb = PTL.maker_plate(o[..., ::-1].copy(), box=PLATE_BOX, text="PROMPTANATOMY.APP"); return rgb[..., ::-1]
