"""Title, grade helpers. Title: two lines top-left over the wall and hair edge (grill Q3 A)."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
R = Path(__file__).resolve().parents[1]
FONT = str(R.parent / "fonts/Cinzel.ttf")
LINES = ["DID YOU", "HEAR?"]
X0, Y0, SIZE, LEAD = 46, 74, 92, 104

def title_layer():
    ink = Image.new("L", (1080, 1920), 0); d = ImageDraw.Draw(ink)
    f = ImageFont.truetype(FONT, SIZE)
    try: f.set_variation_by_name("Black")
    except Exception: pass
    tr = 0.08
    for j, text in enumerate(LINES):
        x = X0
        for ch in text:
            d.text((x, Y0 + j * LEAD), ch, font=f, fill=255); x += d.textlength(ch, font=f) * (1 + tr)
    I = np.asarray(ink, np.float32) / 255
    r = np.random.default_rng(21)
    low = cv2.GaussianBlur(r.uniform(0, 1, I.shape).astype(np.float32), (0, 0), 9); low = (low - low.min()) / (low.max() - low.min())
    a = cv2.GaussianBlur(I, (0, 0), 0.5)
    sh = cv2.GaussianBlur(np.roll(np.roll(I, 3, 0), 3, 1), (0, 0), 1.3) * 0.85
    col = np.array([238, 228, 210], np.float32)[None, None, :] * (0.95 + 0.08 * low[..., None])
    ys, xs = np.where(I > 0.1); blk = np.zeros_like(I)
    blk[ys.min() - 22:ys.max() + 18, max(xs.min() - 40, 0):xs.max() + 30] = 1
    dark = cv2.GaussianBlur(blk, (0, 0), 30)[..., None] * 0.50
    return dict(a=a[..., None], col=col, sh=sh[..., None], dark=dark, box=(xs.min(), ys.min(), xs.max(), ys.max()))

_T = {}
def put_dark(img):
    """the dark block behind the letters: applied to the scene BEHIND her, so she is never dimmed passing it"""
    if not _T: _T.update(title_layer())
    return img * (1 - _T["dark"])

def put_title(img, dark=True):
    if not _T: _T.update(title_layer())
    t = _T
    if dark: img = img * (1 - t["dark"])
    img = img * (1 - t["sh"]) + np.array([8, 16, 20], np.float32) * t["sh"]
    return img * (1 - t["a"]) + t["col"] * t["a"]
