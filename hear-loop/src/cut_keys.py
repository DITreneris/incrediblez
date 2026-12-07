"""Cut the Gemini keys (whisper w1-3, gasp g1-4): body below NECK from frame 10's matte (the legs are unchanged),
upper body from colour (red suit, dark hair) closed into a hull, so Gemini's repainted ear never comes along."""
import numpy as np, cv2, sys
from PIL import Image
from pathlib import Path
R = Path(__file__).resolve().parents[1]
D = dict(np.load(R / "data/cut.npz")); plate = D["plate"].astype(np.float32)
f10 = np.asarray(Image.open(R / "sources/hear_10.png").convert("RGB")).astype(np.float32)
s10 = D["fig10"]; x0, y0 = D["off10"]; A10 = np.zeros((1920, 1080), np.float32)
A10[y0:y0 + s10.shape[0], x0:x0 + s10.shape[1]] = s10[..., 3] / 255
gray = lambda a: cv2.cvtColor(a.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)

def cut(name, path, neck):
    a = np.asarray(Image.open(path).convert("RGB").resize((1080, 1920), Image.LANCZOS)).astype(np.float32)
    mask = np.ones((1920, 1080), np.uint8); mask[100:650, 600:1000] = 0
    _, M = cv2.findTransformECC(gray(plate), gray(a), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE, (3, 200, 1e-6), mask, 5)
    r = cv2.warpAffine(a, M, (1080, 1920), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    legs = (slice(450, 560), slice(650, 790)); r = r * (f10[legs].reshape(-1, 3).mean(0) / r[legs].reshape(-1, 3).mean(0))
    hv = cv2.cvtColor(r.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.int16)
    box = np.zeros((1920, 1080), np.uint8); box[140:neck + 30, 620:1010] = 1
    red = ((hv[..., 0] < 8) | (hv[..., 0] > 172)) & (hv[..., 1] > 120) & (hv[..., 2] > 60)
    hair = (hv[..., 2] < 75) & (np.abs(r - plate).max(2) > 25)
    redm = (red & box.astype(bool)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(redm, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)))
    body = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)            # the suit: one piece
    near = cv2.dilate(body, np.ones((41, 41), np.uint8))
    hm = (hair & box.astype(bool)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(hm)
    hk = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 150 and (near & (lab == i)).any()]).astype(np.uint8)
    keep = body | hk
    hull = np.zeros_like(keep); cv2.fillPoly(hull, [cv2.convexHull(np.argwhere(keep)[:, ::-1].astype(np.int32))], 1)
    d = np.abs(cv2.GaussianBlur(r, (0, 0), 1.5) - cv2.GaussianBlur(plate, (0, 0), 1.5)).max(2)
    up = (hull & (d > 18).astype(np.uint8)) | keep
    up = cv2.morphologyEx(up, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    ff = up.copy(); m = np.zeros((1922, 1082), np.uint8); cv2.floodFill(ff, m, (0, 0), 1); up = up | (1 - ff)
    n, lab, st, _ = cv2.connectedComponentsWithStats(up); up = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 600]).astype(np.float32)
    yy = np.arange(1920)[:, None]
    al = np.where(yy < neck, up, np.maximum(A10, up * (yy < neck + 30)))
    teal = ((hv[..., 0] > 75) & (hv[..., 0] < 110) & (hv[..., 1] > 70)).astype(np.float32)
    al = cv2.GaussianBlur(al * (1 - teal), (0, 0), 0.8)
    ys, xs = np.where(al > 0.02); Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    D[f"fig{name}"] = np.dstack([r[Y0:Y1, X0:X1], al[Y0:Y1, X0:X1] * 255]).clip(0, 255).astype(np.uint8)
    D[f"off{name}"] = np.array([X0, Y0])

def clean_whisper():
    """drop stray pieces of Gemini's repainted ear behind the ponytail: skin-coloured, left of the hair, above the hips"""
    for k in ("w1", "w2", "w3"):
        s = D["fig" + k].copy(); hv = cv2.cvtColor(s[..., :3], cv2.COLOR_RGB2HSV).astype(int)
        a = s[..., 3] > 128; hair = (hv[..., 2] < 75) & a
        ys, xs = np.where(hair[:200]); xmin = xs.min()
        skin = (hv[..., 0] < 25) & (hv[..., 1] > 60) & (hv[..., 1] < 170) & (hv[..., 2] > 120)
        yy, xx = np.mgrid[:s.shape[0], :s.shape[1]]
        s[..., 3][(xx < xmin - 2) & (yy < 115) & skin] = 0; D["fig" + k] = s

if __name__ == "__main__":
    G = R / "sources/gemini"
    for n in (1, 2, 3): cut(f"w{n}", G / f"w{n}.jpg", 300)
    for n in (1, 2, 3, 4): cut(f"g{n}", G / f"g{n}.jpg", 440)
    clean_whisper()
    np.savez_compressed(R / "data/cut.npz", **D)
    tiles = []
    for k in ["w1", "w2", "w3", "g1", "g2", "g3", "g4"]:
        s = D[f"fig{k}"].astype(np.float32); X, Y = D[f"off{k}"]; X -= 70; A = s[..., 3:] / 255; P = plate.copy()
        P[Y:Y + s.shape[0], X:X + s.shape[1]] = P[Y:Y + s.shape[0], X:X + s.shape[1]] * (1 - A) + s[..., :3] * A
        tiles.append(P[120:600, 520:960])
    Image.fromarray(np.hstack(tiles).clip(0, 255).astype(np.uint8)).save(R / "build/board/keys_left70.png")
