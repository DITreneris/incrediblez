"""WATERWORKS cover: frame 0 lowered 170 px, so the dome and its float lever (from y 130) sit inside the TikTok 3:4
(y 240-1680) and Instagram 4:5 (y 285-1635) grid crops; the title and the plate move with it. The 170 rows above are
the plain wall over the dome, stretched.  python3 src/cover.py [FRAME0.png] [OUT.png]"""
import sys, numpy as np, cv2
a=sys.argv[1:]; SRC=a[0] if a else "build/frames/f000.png"; OUT=a[1] if len(a)>1 else "waterworks_cover.png"
DY, WALL = 170, 118                       # the shift; the rows above the dome that are only wall
f=cv2.imread(SRC); top=cv2.resize(f[:WALL],(f.shape[1],DY),interpolation=cv2.INTER_CUBIC)
cov=np.vstack([top,f[:f.shape[0]-DY]])
cv2.imwrite(OUT,cov); print(OUT,"dome top at y",130+DY,"title at y",297+DY,"-",376+DY)
