# v05 post: maker's plate on the iron base, lamp light on the room, the blackout and the relight, series grade
import numpy as np, cv2, sys, os
from PIL import Image
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fonts", "Cinzel.ttf")
H,W=1920,1080; N=225
yy,xx=np.mgrid[:H,:W].astype(np.float32)
def credit_plate(img, cx=797, cy=1494, text="PROMPTANATOMY.APP", FS=15, TR=1.4, PH=30):
    """The maker's plate (see docs/rules-loops.md): Prompt Anatomy built the machine, so the name is
    a part of it. Oxidised brass, two rivets, engraved Roman capitals, on the panel between the
    brain's tray and the knife. Painted into the plate once, so it cannot drift or flicker."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    rng = np.random.default_rng(11)
    f = ImageFont.truetype(FONT, FS); tr = TR
    d0 = ImageDraw.Draw(Image.new("L", (8, 8)))
    ws = [d0.textlength(ch, font=f) for ch in text]
    tw = sum(ws) + tr * (len(text) - 1)
    pw, ph = int(tw + 40), PH
    x0, y0 = int(cx - pw / 2), int(cy - ph / 2)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    under = cv2.GaussianBlur(img[y0:y0 + ph, x0:x0 + pw].mean(2), (0, 0), 14)
    light = 0.80 + 0.20 * under / (under.mean() + 1e-6)
    mott = cv2.GaussianBlur(rng.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 5)
    mott = mott / (np.abs(mott).max() + 1e-6)
    fine = cv2.GaussianBlur(rng.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 0.8) * 0.05
    tone = 0.86 * (0.92 + 0.14 * mott + fine) * light * (1.06 - 0.16 * yy / ph)
    brass = np.stack([52 * tone, 88 * tone, 126 * tone], 2)
    green = np.clip(mott - 0.35, 0, 1)[..., None] * 0.55
    brass = brass * (1 - green) + np.array([58, 84, 70], np.float32) * green * light[..., None]
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 1), 3, fill=255)
    al = np.asarray(m).astype(np.float32) / 255
    inner = np.asarray(m.filter(ImageFilter.GaussianBlur(3.0))).astype(np.float32) / 255
    brass *= (0.40 + 0.60 * np.clip(inner * 1.15, 0, 1) ** 1.4)[..., None]
    brass[1, 3:-3] *= 1.35; brass[2:-2, 1] *= 1.2
    brass[-2, 3:-3] *= 0.6; brass[2:-2, -2] *= 0.7
    t = Image.new("L", (pw, ph), 0); d = ImageDraw.Draw(t)
    x = (pw - tw) / 2
    for ch, w in zip(text, ws):
        d.text((x, ph / 2 - FS*0.72), ch, font=f, fill=255); x += w + tr
    ta = np.asarray(t).astype(np.float32) / 255
    lip = np.clip(np.roll(ta, (1, 1), (0, 1)) - ta, 0, 1)[..., None]
    shade = np.clip(np.roll(ta, (-1, -1), (0, 1)) - ta, 0, 1)[..., None]
    brass = brass * (1 + 0.55 * lip) * (1 - 0.30 * shade)
    brass = brass * (1 - 0.88 * ta[..., None]) + np.array([10, 17, 26], np.float32) * 0.88 * ta[..., None]
    for sx in (11, pw - 12):
        cv2.circle(brass, (sx, ph // 2), 4, (30, 54, 80), -1, cv2.LINE_AA)
        cv2.circle(brass, (sx - 1, ph // 2 - 1), 2, (96, 150, 190), -1, cv2.LINE_AA)
        cv2.circle(brass, (sx, ph // 2), 5, (16, 28, 40), 1, cv2.LINE_AA)
    sh = np.zeros(img.shape[:2], np.float32); sh[y0 + 2:y0 + ph + 2, x0 + 1:x0 + pw + 1] = al
    img *= (1 - 0.6 * cv2.GaussianBlur(sh, (0, 0), 2.2))[..., None]
    reg = img[y0:y0 + ph, x0:x0 + pw]
    img[y0:y0 + ph, x0:x0 + pw] = reg * (1 - al[..., None]) + brass * al[..., None]
    pad = 6
    r = img[y0 - pad:y0 + ph + pad, x0 - pad:x0 + pw + pad]
    img[y0 - pad:y0 + ph + pad, x0 - pad:x0 + pw + pad] = cv2.GaussianBlur(r, (0, 0), 0.55)
    return img



_RIG = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rig.py")).read()
exec(_RIG.split('# ---------------- shutter')[0].split('def disc_k')[0].replace("K={k:v.astype(np.float32) for k,v in np.load('data/keys.npz').items()}","").replace("WM=np.load('data/wheel_median.npy').astype(np.float32)","").replace("I1=K['01']; ",""))
exec('def disc_k'+_RIG.split('def disc_k')[1].split('# ---------------- shutter')[0])
LAMP=(950.,800.)
rl=np.hypot(xx-LAMP[0],yy-LAMP[1])
lampW=np.exp(-(rl/430.)**2)                                       # what the lamp reaches
eyeSide=np.clip((900-xx)/500,0,1)*np.exp(-((yy-800)/520.)**2)     # what the shutter takes the lamp from
def flick(c):
    t=c/N; return 0.06*np.sin(2*np.pi*13*t)+0.04*np.sin(2*np.pi*(29*t+.3))+0.03*np.sin(2*np.pi*(47*t+.7))   # same as the flame
def shut(c): return float(np.clip((disc_k(c)-1)/(KC-1),0,1))
def relight(c):                                                   # warm wave from the lamp when the shutter lifts (5.2 s)
    t=(c-156)/30.0
    if t<=0 or t>1.3: return None
    front=470*min(t/0.5,1.0)**0.7                                   # runs out from the lamp over half a second
    ring=np.exp(-((rl-front)/150.)**2)*np.clip(1-(t-0.35)/0.95,0,1)
    return ring*np.clip(t/0.08,0,1)
vig=1-0.30*np.clip((np.hypot((xx-540)/540,(yy-930)/980)-0.55)/0.65,0,1)**1.6
PLATE=None
def post(f,c):
    global PLATE
    o=f.astype(np.float32)
    lum=o.mean(2,keepdims=True)
    spec=np.clip((lum-70)/120,0,1)                                    # brass and glass catch the flicker most
    o*=1+(flick(c)*0.55*lampW*(0.35+0.65*spec[...,0]))[...,None]
    s=shut(c); o*=1-(0.16*s*eyeSide)[...,None]                       # the shutter takes the lamp off the eye side
    r=relight(c)
    if r is not None: o=o*(1+0.14*r[...,None])+np.array([26.,12.,0.])*r[...,None]
    # grade: warm the shadows a touch, cool nothing, vignette
    o=o*np.array([1.03,1.0,0.94])+np.array([3.,1.,-1.])
    o*=vig[...,None]
    o=np.clip(o,0,255)
    bgr=o[...,::-1].copy()
    bgr=credit_plate(bgr)
    return np.clip(bgr[...,::-1],0,255)
if __name__=='__main__':
    src,dst=sys.argv[1],sys.argv[2]; os.makedirs(dst,exist_ok=True)
    for c in [int(x) for x in sys.argv[3:]]:
        Image.fromarray(post(np.asarray(Image.open(f'{src}/f{c:03d}.png')),c).astype(np.uint8)).save(f'{dst}/f{c:03d}.png')
