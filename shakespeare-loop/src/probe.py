import sys, numpy as np
from PIL import Image
paths = sys.argv[1:]
ims = [np.asarray(Image.open(p).convert("RGB"), np.float32) for p in paths]
plate = np.median(np.stack(ims), 0)
def win(f, x0,y0,x1,y1): return f[y0:y1, x0:x1]
# regions read off the artwork (1080x1920)
R = dict(BOWL=(200,250,520,420), MOUTH=(430,230,620,400), TUBE_HI=(480,380,650,620),
         TUBE_LO=(470,600,660,820), CHEST=(360,470,800,1080))
print("%-8s" % "frame", "".join("%10s" % k for k in R), "  reading")
for i,f in enumerate(ims):
    vals={}
    for k,(x0,y0,x1,y1) in R.items():
        d = np.abs(win(f,x0,y0,x1,y1)-win(plate,x0,y0,x1,y1)).max(axis=2)
        vals[k] = float((d>30).mean()*100)
    # darkness inside the bowl cup = a figure sitting in it
    print("IMG_%02d  " % (i+1), "".join("%10.2f" % vals[k] for k in R))
