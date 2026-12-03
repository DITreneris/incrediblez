import sys, numpy as np
from PIL import Image
paths = sys.argv[1:]
ims = [np.asarray(Image.open(p).convert("RGB"), np.float32) for p in paths]
h, w, _ = ims[0].shape
print("size", w, "x", h, " n =", len(ims), " aspect %.4f" % (w/h))
small = [np.asarray(Image.open(p).convert("RGB").resize((266,266), Image.LANCZOS), np.float32) for p in paths]
def d(a,b): return float(np.abs(a-b).mean())
steps = [d(small[i], small[i+1]) for i in range(len(small)-1)]
seam  = d(small[-1], small[0])
print("\nconsecutive steps (266x266 mean|diff|, bridge.py metric):")
for i,s in enumerate(steps): print("  %02d->%02d  %6.2f" % (i+1, i+2, s))
print("  16->01  %6.2f   <-- seam" % seam)
print("median %.2f  p80 %.2f  max %.2f  seam/p80 %.2f" % (np.median(steps), np.percentile(steps,80), max(steps), seam/np.percentile(steps,80)))
# where does the picture change at all?
mx = np.zeros((h,w), np.float32)
for i in range(len(ims)-1):
    mx = np.maximum(mx, np.abs(ims[i+1]-ims[i]).max(axis=2))
m = mx > 20
ys, xs = np.where(m)
print("\nchanging pixels: %.2f%% of frame; bbox x %d-%d  y %d-%d" % (100*m.mean(), xs.min(), xs.max(), ys.min(), ys.max()))
# per-frame: where is the change vs the median plate
plate = np.median(np.stack(ims), 0)
print("\nper-frame change vs the 16-frame median plate (bbox + area):")
for i,f in enumerate(ims):
    dd = np.abs(f-plate).max(axis=2) > 28
    if dd.sum() < 40: print("  IMG_%02d  (matches the plate)" % (i+1)); continue
    ys,xs = np.where(dd)
    band = "TOP(bowl/mouth)" if ys.mean() < h*0.28 else ("MID(tube/chest)" if ys.mean() < h*0.62 else "LOW")
    print("  IMG_%02d  x %4d-%4d  y %4d-%4d  area %6d  centre y %4d  %s" % (i+1, xs.min(), xs.max(), ys.min(), ys.max(), dd.sum(), int(ys.mean()), band))
