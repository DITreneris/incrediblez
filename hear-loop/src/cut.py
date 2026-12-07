"""Measure once: plate (= sources/keys/hoop_empty.png, MAD 0.2 to the median), 16 figure cut-outs, ear mask.
Writes data/cut.npz (sprites as RGBA crops + their offsets, the ear mask)."""
import numpy as np, cv2
from PIL import Image
from pathlib import Path
R = Path(__file__).resolve().parents[1]

def main():
    F = [np.asarray(Image.open(R / f"sources/hear_{i:02d}.png").convert("RGB")).astype(np.float32) for i in range(1, 17)]
    plate = np.median(np.stack(F), 0)
    out = {"plate": plate.astype(np.uint8)}
    for i, f in enumerate(F, 1):
        d = np.abs(f - plate).max(2)
        core = (d > 22).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(core)
        keep = np.zeros_like(core)
        big = 1 + np.argmax(st[1:, 4]); bx, by, bw, bh = st[big, :4]
        for k in range(1, n):                      # the figure plus loose bits near it (a raised hand, hair tips)
            x, y, w, h, a = st[k]
            if k == big or (a > 60 and x < bx + bw + 40 and x + w > bx - 40 and y < by + bh + 40 and y + h > by - 40):
                keep[lab == k] = 1
        region = cv2.dilate(cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), np.ones((7, 7), np.uint8))
        a = np.clip((d - 6) / 16, 0, 1) * region
        # solid interior: fill holes where the figure matches what is behind it (skin on the ear, sneakers on silver)
        sil = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
        ff = sil.copy(); m = np.zeros((ff.shape[0] + 2, ff.shape[1] + 2), np.uint8); cv2.floodFill(ff, m, (0, 0), 1)
        filled = sil | (1 - ff)
        a = np.maximum(a, cv2.erode(filled, np.ones((5, 5), np.uint8)).astype(np.float32))
        hv = cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_RGB2HSV)
        teal = ((hv[..., 0] > 75) & (hv[..., 0] < 110) & (hv[..., 1] > 70)).astype(np.float32)   # wall caught in a fill
        a = a * (1 - cv2.GaussianBlur(teal, (0, 0), 1.0))
        a = cv2.GaussianBlur(a, (0, 0), 0.7)
        ys, xs = np.where(a > 0.02); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgba = np.dstack([f[y0:y1, x0:x1], a[y0:y1, x0:x1] * 255]).clip(0, 255).astype(np.uint8)
        out[f"fig{i:02d}"] = rgba; out[f"off{i:02d}"] = np.array([x0, y0])
    # ear: warm skin inside the ear box, not hair, not the silver clasp
    hsv = cv2.cvtColor(plate.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    box = np.zeros(plate.shape[:2], np.float32); box[20:480, 540:880] = 1
    skin = ((hsv[..., 0] < 22) & (hsv[..., 1] > 70) & (hsv[..., 2] > 110)).astype(np.float32) * box
    skin = cv2.morphologyEx(skin, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(skin.astype(np.uint8))
    ear = (lab == 1 + np.argmax(st[1:, 4])).astype(np.float32)
    poly = np.array([(600,60),(690,30),(780,48),(830,105),(848,200),(838,285),(862,360),(852,440),(800,482),
                     (720,472),(655,430),(598,360),(562,260),(562,150)], np.int32)        # traced ear outline: no cheek
    pm = np.zeros_like(ear); cv2.fillPoly(pm, [poly], 1); ear = ear * pm
    ear = cv2.morphologyEx(ear, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    out["ear"] = (cv2.GaussianBlur(ear, (0, 0), 6) * 255).astype(np.uint8)
    np.savez_compressed(R / "data/cut.npz", **out)
    print({k: v.shape for k, v in out.items() if k.startswith("fig")}, "ear px", int(ear.sum()))

if __name__ == "__main__": main()
