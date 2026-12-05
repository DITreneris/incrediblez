"""Sprites from the white pose sheets: (1) edge decontamination — the rgb of semi-transparent edge pixels is
replaced by the colour of the nearest solid interior, and the alpha eroded by ~1 px, so no white fringe;
(2) the rope Gemini drew into the climbing poses is removed (the strand is drawn once, in code)."""
import numpy as np, cv2
from pathlib import Path
R = Path(__file__).resolve().parents[1]

def decontaminate(s):
    s = s.astype(np.float32); a = s[..., 3] / 255
    solid = (a > 0.97).astype(np.float32)
    num = cv2.GaussianBlur(s[..., :3] * solid[..., None], (0, 0), 2.5); den = cv2.GaussianBlur(solid, (0, 0), 2.5)[..., None]
    fill = num / np.maximum(den, 1e-3)
    edge = (a < 0.97)[..., None]
    s[..., :3] = np.where(edge & (den > 1e-3), fill, s[..., :3])
    a2 = cv2.erode(a, np.ones((3, 3), np.uint8)); a2 = cv2.GaussianBlur(a2, (0, 0), 0.6)
    s[..., 3] = np.minimum(a, a2 * 1.15).clip(0, 1) * 255
    return s.clip(0, 255).astype(np.uint8)

def strip_rope(s, rx):
    s = s.copy(); hv = cv2.cvtColor(s[..., :3], cv2.COLOR_RGB2HSV).astype(int)
    xx = np.arange(s.shape[1])[None].repeat(s.shape[0], 0)
    skin = (hv[..., 0] < 25) & (hv[..., 1] > 50) & (hv[..., 1] < 170) & (hv[..., 2] > 150)
    red = ((hv[..., 0] < 8) | (hv[..., 0] > 172)) & (hv[..., 1] > 120) & (hv[..., 2] > 70)
    shoe = (hv[..., 2] > 170) & (hv[..., 1] < 60)
    rope = (np.abs(xx - rx) < 9) & ~skin & ~red & ~shoe & (hv[..., 2] < 175)
    s[..., 3][rope] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats((s[..., 3] > 40).astype(np.uint8))
    s[..., 3][lab != 1 + np.argmax(st[1:, 4])] = 0
    return s

def fist_mask(s, rx):
    hv = cv2.cvtColor(s[..., :3], cv2.COLOR_RGB2HSV).astype(int); xx = np.arange(s.shape[1])[None]
    m = ((hv[..., 0] < 25) & (hv[..., 1] > 50) & (hv[..., 2] > 140) & (s[..., 3] > 128) & (np.abs(xx - rx) < 24)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return cv2.dilate(m, np.ones((5, 5), np.uint8)) * 255

if __name__ == "__main__":
    D = dict(np.load(R / "data/cut.npz"))
    for k in list(D):
        if not k.startswith("fig") or k[3] not in "rebcl": continue
        s = D[k]
        if k[3] in "cl": s = strip_rope(s, D["rope" + k[3:]][0]); D["fist" + k[3:]] = fist_mask(s, D["rope" + k[3:]][0])
        D[k] = decontaminate(s)
    np.savez_compressed(R / "data/cut.npz", **D); print("cleaned")
