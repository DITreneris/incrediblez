"""The maker's plate (docs/rules-loops.md): PROMPT ANATOMY on an aged brass plate with two rivets, fixed to the front
rail of the scholar's bench, left of where the rod passes. Baked into the plate once, lit with the scene.
After smoking-loop/src/rig.py credit_plate (that one works in BGR; this one in RGB)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fonts", "Cinzel.ttf")


def maker_plate(img, cx=458, cy=821, text="PROMPT ANATOMY", size=9):
    rng = np.random.default_rng(11)
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_name("Bold")
    except Exception: pass
    tr = 0.5; d0 = ImageDraw.Draw(Image.new("L", (8, 8)))
    ws = [d0.textlength(ch, font=f) for ch in text]; tw = sum(ws) + tr * (len(text) - 1)
    pw, ph = int(tw + 16), 15
    x0, y0 = int(cx - pw / 2), int(cy - ph / 2)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    under = cv2.GaussianBlur(img[y0:y0 + ph, x0:x0 + pw].mean(2), (0, 0), 14)
    light = 0.80 + 0.20 * under / (under.mean() + 1e-6)
    mott = cv2.GaussianBlur(rng.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 4); mott = mott / (np.abs(mott).max() + 1e-6)
    tone = (0.92 + 0.14 * mott) * light * (1.06 - 0.16 * yy / ph)
    brass = np.stack([200 * tone, 148 * tone, 72 * tone], 2)
    green = np.clip(mott - 0.35, 0, 1)[..., None] * 0.5
    brass = brass * (1 - green) + np.array([72, 86, 60], np.float32) * green * light[..., None]
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 1), 2, fill=255)
    al = np.asarray(m).astype(np.float32) / 255
    inner = np.asarray(m.filter(ImageFilter.GaussianBlur(2.0))).astype(np.float32) / 255
    brass *= (0.55 + 0.45 * np.clip(inner * 1.25, 0, 1))[..., None]
    brass[1, 3:-3] *= 1.35; brass[-2, 3:-3] *= 0.6
    t = Image.new("L", (pw, ph), 0); d = ImageDraw.Draw(t); x = (pw - tw) / 2
    for ch, w in zip(text, ws): d.text((x, ph / 2 - size * 0.7), ch, font=f, fill=255); x += w + tr
    ta = np.asarray(t).astype(np.float32) / 255
    lip = np.clip(np.roll(ta, (1, 1), (0, 1)) - ta, 0, 1)[..., None]
    brass = brass * (1 + 0.6 * lip) * (1 - 0.0) ; brass = brass * (1 - 0.9 * ta[..., None]) + np.array([30, 18, 8], np.float32) * 0.9 * ta[..., None]
    for sx in (4, pw - 5):
        cv2.circle(brass, (sx, ph // 2), 2, (90, 60, 30), -1, cv2.LINE_AA); cv2.circle(brass, (sx, ph // 2 - 1), 1, (210, 170, 110), -1, cv2.LINE_AA)
    sh = np.zeros(img.shape[:2], np.float32); sh[y0 + 2:y0 + ph + 2, x0 + 1:x0 + pw + 1] = al
    img = img * (1 - 0.55 * cv2.GaussianBlur(sh, (0, 0), 1.5))[..., None]
    reg = img[y0:y0 + ph, x0:x0 + pw]; img[y0:y0 + ph, x0:x0 + pw] = reg * (1 - al[..., None]) + brass * al[..., None]
    return img
