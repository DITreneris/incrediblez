"""Cut a pose sheet on white: per grid cell, everything that is not white (sneakers are cream, so distance from
white is used), holes filled. Returns RGBA crops, heights, sole points."""
import numpy as np, cv2, sys
from PIL import Image
from pathlib import Path
R = Path(__file__).resolve().parents[1]

def cut_sheet(path, rows=2, cols=4):
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32); H, W = im.shape[:2]
    dist = 255 - im.min(2)                                   # how far from white
    fg = (cv2.GaussianBlur(dist, (0, 0), 1.0) > 16).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(fg)
    out = []
    for r in range(rows):
        for c in range(cols):
            x0, x1, y0, y1 = W * c / cols, W * (c + 1) / cols, H * r / rows, H * (r + 1) / rows
            ids = [i for i in range(1, n) if st[i, 4] > 40 and x0 <= cen[i, 0] < x1 and y0 <= cen[i, 1] < y1]
            m = np.isin(lab, ids).astype(np.uint8)
            sil = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
            ff = sil.copy(); mk = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, mk, (0, 0), 1)
            holes = (1 - ff) & (1 - sil)
            solid = sil | (holes & (cv2.GaussianBlur(dist, (0, 0), 1.5) > 12)).astype(np.uint8)
            a = np.maximum(np.clip((cv2.GaussianBlur(dist, (0, 0), 0.6) - 8) / 18, 0, 1) * cv2.dilate(solid, np.ones((3, 3), np.uint8)),
                           cv2.erode(solid, np.ones((5, 5), np.uint8)).astype(np.float32))
            ys, xs = np.where(a > 0.05); Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            rgb = im[Y0:Y1, X0:X1]; al = a[Y0:Y1, X0:X1]
            rgb = (rgb - 255 * (1 - al[..., None])) / np.maximum(al[..., None], 0.05)   # un-premultiply the white
            out.append(np.dstack([rgb.clip(0, 255), al * 255]).astype(np.uint8))
    return out

if __name__ == "__main__":
    for p in sys.argv[1:]:
        S = cut_sheet(p); print(Path(p).name, [s.shape[0] for s in S])

def add_run(path, prefix="r", height=435, scale=None, rows=2, cols=4):
    """cut the sheet, scale to the master runner, match the suit's colour to frame 01, store as r1..r8"""
    D = dict(np.load(R / "data/cut.npz")); S = cut_sheet(path, rows, cols)
    k = scale if scale else height / np.median([s.shape[0] for s in S])
    ref = D["fig01"].astype(np.float32); hv = cv2.cvtColor(ref[..., :3].astype(np.uint8), cv2.COLOR_RGB2HSV)
    suit = (ref[..., 3] > 200) & ((hv[..., 0] < 8) | (hv[..., 0] > 172)) & (hv[..., 1] > 120)
    mref = ref[..., :3][suit].mean(0)
    for i, s in enumerate(S, 1):
        s = cv2.resize(s, None, fx=k, fy=k, interpolation=cv2.INTER_AREA).astype(np.float32)
        h2 = cv2.cvtColor(s[..., :3].clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
        su = (s[..., 3] > 200) & ((h2[..., 0] < 8) | (h2[..., 0] > 172)) & (h2[..., 1] > 120)
        g = mref / s[..., :3][su].mean(0); s[..., :3] *= np.clip(g, 0.8, 1.25)
        top = np.zeros(s.shape[:2], bool); top[: int(s.shape[0] * 0.35)] = True       # hair: drop white caught between strands
        lum = s[..., :3].mean(2); sat = s[..., :3].max(2) - s[..., :3].min(2)
        s[..., 3][top & (lum > 170) & (sat < 45)] = 0
        s[..., 3] = cv2.GaussianBlur(s[..., 3], (0, 0), 0.6)
        D[f"fig{prefix}{i}"] = s.clip(0, 255).astype(np.uint8); D[f"off{prefix}{i}"] = np.array([0, 0])
    np.savez_compressed(R / "data/cut.npz", **D); print("added", prefix, round(k, 3))

def cut_cells(path, rows, cols, trim=6):
    """like cut_sheet, but each panel is cropped first (a rope runs across panels)"""
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32); H, W = im.shape[:2]; out = []
    for r in range(rows):
        for c in range(cols):
            y0, y1, x0, x1 = H * r // rows + trim, H * (r + 1) // rows - trim, W * c // cols + trim, W * (c + 1) // cols - trim
            p = im[y0:y1, x0:x1]; dist = 255 - p.min(2)
            fg = (cv2.GaussianBlur(dist, (0, 0), 1.0) > 16).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
            keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 300]).astype(np.uint8)
            sil = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
            ff = sil.copy(); mk = np.zeros((sil.shape[0] + 2, sil.shape[1] + 2), np.uint8); cv2.floodFill(ff, mk, (0, 0), 1)
            holes = (1 - ff) & (1 - sil)
            solid = sil | (holes & (cv2.GaussianBlur(dist, (0, 0), 1.5) > 12)).astype(np.uint8)
            a = np.maximum(np.clip((cv2.GaussianBlur(dist, (0, 0), 0.6) - 8) / 18, 0, 1) * cv2.dilate(solid, np.ones((3, 3), np.uint8)),
                           cv2.erode(solid, np.ones((5, 5), np.uint8)).astype(np.float32))
            ys, xs = np.where(a > 0.05); Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            rgb = (p[Y0:Y1, X0:X1] - 255 * (1 - a[Y0:Y1, X0:X1, None])) / np.maximum(a[Y0:Y1, X0:X1, None], 0.05)
            out.append(np.dstack([rgb.clip(0, 255), a[Y0:Y1, X0:X1] * 255]).astype(np.uint8))
    return out

def rope_x(s):
    """x of the rope in a sprite: the darkest thin column in the top 12% rows (above her head only the rope)"""
    a = s[..., 3] > 128; top = max(int(s.shape[0] * 0.12), 8)
    cols = a[:top].sum(0); return float(np.average(np.arange(s.shape[1]), weights=cols + 1e-6))
