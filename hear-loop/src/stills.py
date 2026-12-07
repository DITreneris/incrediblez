import numpy as np, cv2, sys
from PIL import Image
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from look import put_title, title_layer
R = Path(__file__).resolve().parents[1]; B = R / "build/board"; B.mkdir(parents=True, exist_ok=True)
D = np.load(R / "data/cut.npz"); plate = D["plate"].astype(np.float32); ear = D["ear"].astype(np.float32)[..., None] / 255

def paste(img, k, dx=0, dy=0):
    s = D[f"fig{k:02d}"].astype(np.float32); x0, y0 = D[f"off{k:02d}"] + [dx, dy]
    h, w = s.shape[:2]; a = s[..., 3:] / 255
    img[y0:y0 + h, x0:x0 + w] = img[y0:y0 + h, x0:x0 + w] * (1 - a) + s[..., :3] * a
    return img

def flush(img, k):            # warm the ear: more red, a little less green/blue
    m = ear * k
    return img * (1 - m * np.array([0.0, 0.16, 0.20])) + m * np.array([22, 0, 0])

# 1 cut-out contact sheet on magenta (edges show), 2 ear mask, 3 frame 0 still + phone size
tiles = []
for k in range(1, 17):
    s = D[f"fig{k:02d}"].astype(np.float32); a = s[..., 3:] / 255
    bg = np.zeros_like(s[..., :3]) + [200, 40, 160]
    t = s[..., :3] * a + bg * (1 - a); t = cv2.resize(t, None, fx=0.6, fy=0.6)
    can = np.zeros((320, 260, 3), np.float32) + [200, 40, 160]; h, w = t.shape[:2]
    can[(320 - h) // 2:(320 - h) // 2 + h, (260 - w) // 2:(260 - w) // 2 + w] = t; tiles.append(can)
sheet = np.vstack([np.hstack(tiles[r * 8:(r + 1) * 8]) for r in range(2)])
Image.fromarray(sheet.clip(0, 255).astype(np.uint8)).save(B / "cutouts.png")
ov = plate.copy(); ov = ov * (1 - ear * 0.6) + np.array([0, 255, 0]) * ear * 0.6
Image.fromarray(ov[:700, 300:].clip(0, 255).astype(np.uint8)).save(B / "ear_mask.png")
f0 = paste(flush(plate.copy(), 0.6), 10)
f0 = put_title(f0)
im = Image.fromarray(f0.clip(0, 255).astype(np.uint8)); im.save(B / "still_f0.png")
im.resize((270, 480), Image.LANCZOS).save(B / "still_f0_phone.png")
print(title_layer()["box"])
