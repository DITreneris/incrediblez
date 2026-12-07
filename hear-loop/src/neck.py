"""Neck from a Gemini edit of the plate (sources/neck/n*.jpg): only the new skin under the jaw is taken.
It is registered to the plate on the ear, its own hoop is filled out with skin, and it goes into both plate and bg."""
import sys, numpy as np, cv2
from PIL import Image
from pathlib import Path
R = Path(__file__).resolve().parents[1]

def build(path, D):
    plate = D["plate"].astype(np.float32); bg = D["bg"].astype(np.float32)
    hoop = D["hoop_a"].astype(np.float32); hoop /= hoop.max()
    g = np.array(Image.open(path).convert("RGB")).astype(np.float32); g = cv2.resize(g, (1080, 1920), interpolation=cv2.INTER_AREA)
    a = cv2.cvtColor(plate[0:900, 300:1080].astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    b = cv2.cvtColor(g[0:900, 300:1080].astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    W = np.eye(2, 3, dtype=np.float32)
    _, W = cv2.findTransformECC(a, b, W, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-5), None, 5)
    W[:, 2] += W[:, :2] @ np.array([300, 0], np.float32) - np.array([300, 0], np.float32)
    g = cv2.warpAffine(g, W, (1080, 1920), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    gh = cv2.cvtColor(g.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
    gwall = (gh[..., 0] > 75) & (gh[..., 0] < 110) & (gh[..., 1] > 60)
    gmetal = (gh[..., 1] < 45) & (gh[..., 2] > 110)                        # Gemini's own hoop: grey metal
    gmetal = cv2.dilate((gmetal | (hoop > 0.1)).astype(np.uint8), np.ones((27, 27), np.uint8)) > 0   # its hoop sits where ours does
    # Gemini's own hoop shadow on the skin: darker than the skin around it, close to the band -> unknown too
    V = cv2.cvtColor(g.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)[..., 2].astype(np.float32)
    Vref = cv2.medianBlur(V.astype(np.uint8), 61).astype(np.float32)
    nearband = cv2.dilate((hoop > 0.1).astype(np.uint8), np.ones((121, 121), np.uint8)) > 0
    gshadow = nearband & (V < Vref * 0.9) & ~((gh[..., 0] > 75) & (gh[..., 0] < 110) & (gh[..., 1] > 60))
    gshadow = cv2.dilate(gshadow.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    gmetal = gmetal | gshadow
    yy_, xx_ = np.mgrid[:1920, :1080]
    gmetal = gmetal | ((((xx_ - 700) / 190.0) ** 2 + ((yy_ - 1695) / 70.0) ** 2) < 1)     # the crease where its hoop rested on the shoulder
    yy, xx = np.mgrid[:1920, :1080]
    clean = (~gmetal).astype(np.float32)
    sk = cv2.GaussianBlur(((~gwall) & (~gmetal)).astype(np.float32), (0, 0), 18)
    wl = cv2.GaussianBlur((gwall & (~gmetal)).astype(np.float32), (0, 0), 18)
    sk2 = cv2.GaussianBlur(((~gwall) & (~gmetal)).astype(np.float32), (0, 0), 70)
    wl2 = cv2.GaussianBlur((gwall & (~gmetal)).astype(np.float32), (0, 0), 70)
    near_ok = (sk + wl) > 0.05                                             # deep inside a wide unknown: ask a wider neighbourhood
    body = np.where(gmetal, np.where(near_ok, sk > wl, sk2 > wl2), ~gwall)                               # under Gemini's hoop: whatever surrounds it
    body = cv2.morphologyEx(body.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(bool)
    region = body & (yy > 470)
    region[440:640, 695:795] = False                                       # the clasp stays ours
    region = region.astype(np.float32)
    w = ((~gmetal) & body).astype(np.float32)[..., None]
    fill = None
    for sg in (60, 24, 9):                                              # coarse first, finer laid over it where there is support
        cf = cv2.GaussianBlur(w[..., 0], (0, 0), sg)[..., None]
        f = cv2.GaussianBlur(g * w, (0, 0), sg) / (cf + 1e-6)
        k = np.clip((cf - 0.05) / 0.3, 0, 1)
        fill = f if fill is None else fill * (1 - k) + f * k
    # keep the skin's grain where it is filled: high-pass of the skin 110 px above, laid over the smooth fill
    hp = g - cv2.GaussianBlur(g, (0, 0), 3)
    wg = cv2.erode(w[..., 0], np.ones((25, 25), np.uint8))[..., None]      # grain only from skin well away from any edge
    grain = np.roll(hp * wg, 140, axis=0) + np.roll(hp * wg, -140, axis=1) * (1 - np.roll(wg, 140, axis=0))
    src = np.where(gmetal[..., None], fill + grain * 0.7, g)
    M = cv2.GaussianBlur(region, (0, 0), 2.0)
    M = M * np.clip((yy - 470) / 60, 0, 1)                                 # fade in under the lobe, no hard line
    M = M[..., None]
    plate2 = plate * (1 - M * (1 - hoop[..., None])) + src * M * (1 - hoop[..., None])
    bg2 = bg * (1 - M) + src * M
    return plate2, bg2, M[..., 0]

if __name__ == "__main__":
    k = sys.argv[1]
    D = dict(np.load(R / "data/cut.npz"))
    if "plate_noneck" not in D: D["plate_noneck"] = D["plate"].copy(); D["bg_noneck"] = D["bg"].copy()
    D["plate"], D["bg"] = D["plate_noneck"], D["bg_noneck"]
    p2, b2, M = build(R / f"sources/neck/n{k}.jpg", D)
    D["plate"] = p2.astype(D["plate"].dtype); D["bg"] = b2.astype(D["bg"].dtype)
    np.savez(R / "data/cut.npz", **D); print("neck", k, "skin share", round(float((M > 0.5).mean()), 3))
