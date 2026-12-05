"""Cut the hoop from the plate (warm grey metal inside the fitted ring band), rebuild what is behind it.
data/cut.npz gets hoop_a (alpha) and bg (plate without the hoop; the clasp stays in bg)."""
import numpy as np, cv2
from PIL import Image
from pathlib import Path
R = Path(__file__).resolve().parents[1]
C, A = (533.3, 1111.6), (518.3, 564.9)

def main():
    D = dict(np.load(R / "data/cut.npz")); P = D["plate"]
    hv = cv2.cvtColor(P, cv2.COLOR_RGB2HSV).astype(int)
    yy, xx = np.mgrid[:1920, :1080].astype(np.float32)
    r = np.sqrt(((xx - C[0]) / A[0]) ** 2 + ((yy - C[1]) / A[1]) ** 2)
    band = (r > 0.80) & (r < np.where(yy > 1000, 1.17, 1.12))
    metal = (hv[..., 0] < 45) & (((hv[..., 1] < 120) & (hv[..., 2] > 105)) | ((hv[..., 1] < 150) & (hv[..., 2] > 60) & (r < 1.0))
                                 | ((hv[..., 1] < 100) & (hv[..., 2] > 85))) & band
    neck = (xx > 820) & (yy < 1000) & (r > 1.0) & (hv[..., 1] > 75); metal &= ~neck
    m = cv2.morphologyEx(metal.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 2000]).astype(np.uint8)
    clasp = np.zeros_like(m); clasp[440:640, 695:795] = 1
    hoop = m & (1 - clasp)
    a = cv2.GaussianBlur(cv2.dilate(hoop, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.9)
    # fill behind the ring by normalised convolution of what is NOT metal (any warm pixel in the band counts as metal)
    hole = cv2.dilate((hoop | ((hv[..., 0] < 45) & band & ~((xx > 820) & (yy < 1000) & (hv[..., 1] > 75))).astype(np.uint8)), np.ones((9, 9), np.uint8))
    hole[440:640, 695:795] = 0
    keep = (1 - hole).astype(np.float32)
    num = cv2.GaussianBlur(P.astype(np.float32) * keep[..., None], (0, 0), 18); den = cv2.GaussianBlur(keep, (0, 0), 18)[..., None]
    fill = num / np.maximum(den, 1e-3)
    hs = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 2)[..., None]
    bg = (P * (1 - hs) + fill * hs).clip(0, 255).astype(np.uint8)
    hoop_fill = hole
    # the inpainted ring is smooth; add the wall's grain back from a clean teal patch
    patch = P[1700:1900, 300:700].astype(np.float32); grain = patch - cv2.GaussianBlur(patch, (0, 0), 6)
    reps = np.tile(grain, (10, 3, 1))[:1920, :1080]
    k = hs
    bg = (bg.astype(np.float32) + reps * k).clip(0, 255).astype(np.uint8)
    D["hoop_a"] = (a * 255).astype(np.uint8); D["bg"] = bg
    np.savez_compressed(R / "data/cut.npz", **D)
    print("hoop px", int(hoop.sum()))
    Image.fromarray(bg).resize((540, 960)).save(R / "build/board/bg_nohoop.png")
    Image.fromarray((a * 255).astype(np.uint8)).resize((540, 960)).save(R / "build/board/hoop_alpha.png")

if __name__ == "__main__": main()
