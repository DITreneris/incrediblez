"""Cut a pose sheet whose panels include a drawn wall: GrabCut per panel, seeded by colour.
Sure figure: red suit, skin, dark hair. Sure background: white, and wall pixels (grey/beige, low saturation)
farther than 12 px from the sure-figure. Sneakers (cream) are left 'probable' for GrabCut to decide."""
import numpy as np, cv2, sys
from PIL import Image
from pathlib import Path
R = Path(__file__).resolve().parents[1]

def cut_wall_sheet(path, rows=2, cols=3):
    im = np.asarray(Image.open(path).convert("RGB")); H, W = im.shape[:2]; out = []
    for r in range(rows):
        for c in range(cols):
            y0, y1, x0, x1 = H * r // rows, H * (r + 1) // rows, W * c // cols, W * (c + 1) // cols
            p = im[y0:y1, x0:x1].copy(); hv = cv2.cvtColor(p, cv2.COLOR_RGB2HSV).astype(int)
            lum = p.mean(2); sat = p.max(2).astype(int) - p.min(2)
            red = ((hv[..., 0] < 10) | (hv[..., 0] > 170)) & (hv[..., 1] > 110) & (hv[..., 2] > 60)
            skin = (hv[..., 0] < 22) & (hv[..., 1] > 70) & (hv[..., 1] < 190) & (hv[..., 2] > 120) & ~red
            hair = (lum < 90) & (sat < 90)
            fg = (red | skin | hair).astype(np.uint8)
            fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
            big = 1 + np.argmax(st[1:, 4]); body = cv2.dilate((lab == big).astype(np.uint8), np.ones((25, 25), np.uint8))
            fg = fg & body
            white = (lum > 240) & (sat < 18)
            near = cv2.dilate(fg, np.ones((9, 9), np.uint8)).astype(bool)
            shoe_zone = cv2.dilate((red).astype(np.uint8), np.ones((81, 81), np.uint8)).astype(bool) & (lum > 140)
            wall = (sat < 60) & (lum > 80) & (lum < 236) & ~near & ~shoe_zone
            m = np.full(p.shape[:2], cv2.GC_BGD, np.uint8)
            m[shoe_zone] = cv2.GC_PR_BGD; m[near] = cv2.GC_PR_FGD; m[wall] = cv2.GC_BGD; m[fg.astype(bool)] = cv2.GC_FGD
            sh = shoe_zone & (lum > 185) & (sat < 60) & (hv[..., 0] < 30); m[sh] = cv2.GC_PR_FGD
            bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
            cv2.grabCut(cv2.cvtColor(p, cv2.COLOR_RGB2BGR), m, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
            a = np.isin(m, [cv2.GC_FGD, cv2.GC_PR_FGD]).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(a); a = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
            ff = a.copy(); mk = np.zeros((a.shape[0] + 2, a.shape[1] + 2), np.uint8); cv2.floodFill(ff, mk, (0, 0), 1)
            holes = ((1 - ff) & (1 - a)).astype(np.uint8)
            n2, l2, s2, _ = cv2.connectedComponentsWithStats(holes)
            a = a | np.isin(l2, [i for i in range(1, n2) if s2[i, 4] < 300]).astype(np.uint8)
            al = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 0.8)
            ys, xs = np.where(al > 0.05); Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            out.append(np.dstack([p[Y0:Y1, X0:X1], al[Y0:Y1, X0:X1] * 255]).astype(np.uint8))
    return out

if __name__ == "__main__":
    rows = []
    for p in sys.argv[1:]:
        S = cut_wall_sheet(p); tiles = []
        for s in S:
            s = s.astype(np.float32); s = cv2.resize(s, None, fx=360 / max(s.shape[:2]), fy=360 / max(s.shape[:2]))
            bg = np.zeros((370, 370, 3)) + [200, 40, 160]; a = s[..., 3:] / 255; h, w = s.shape[:2]
            bg[:h, :w] = bg[:h, :w] * (1 - a) + s[..., :3] * a; tiles.append(bg)
        rows.append(np.hstack(tiles))
    Image.fromarray(np.vstack(rows).clip(0, 255).astype(np.uint8)).resize((1110, 185 * len(rows))).save(R / "build/board/climb_cut.png")
