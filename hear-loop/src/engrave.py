"""The maker's mark: PROMPT ANATOMY engraved up the clasp's front face like a hallmark (baked into bg; run after hoop.py)."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
R = Path(__file__).resolve().parents[1]

def main():
    D = dict(np.load(R / "data/cut.npz")); bg = D["bg"].astype(np.float32)
    font = ImageFont.truetype(str(R.parent / "fonts/Cinzel.ttf"), 10)
    try: font.set_variation_by_name("Bold")
    except Exception: pass
    txt = Image.new("L", (100, 14), 0); ImageDraw.Draw(txt).text((1, 0), "PROMPT ANATOMY", font=font, fill=255)
    t = np.rot90(np.asarray(txt, np.float32) / 255, 1); h, w = t.shape
    x0, y0 = 729 - w // 2, 458
    m = np.zeros(bg.shape[:2], np.float32); m[y0:y0 + h, x0:x0 + w] = t
    m = cv2.warpAffine(m, cv2.getRotationMatrix2D((729, 505), -3, 1), (1080, 1920))
    cut = cv2.GaussianBlur(m, (0, 0), 0.5); hi = np.roll(np.roll(cut, 1, 0), 1, 1) * (1 - cut)
    bg = bg * (1 - cut[..., None] * 0.55) + np.array([60, 58, 56]) * cut[..., None] * 0.55
    bg = bg * (1 - hi[..., None] * 0.35) + np.array([235, 232, 226]) * hi[..., None] * 0.35
    D["bg"] = bg.clip(0, 255).astype(np.uint8); np.savez_compressed(R / "data/cut.npz", **D)
    Image.fromarray(D["bg"][440:600, 680:780]).resize((400, 640), Image.LANCZOS).save(R / "build/board/clasp_mark.png")

if __name__ == "__main__": main()
