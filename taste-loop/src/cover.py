"""SWEET TOOTH cover: frame 0 (pressed hardest, the thumbnail), pushed in x1.10 about the machine so it fills the
TikTok 3:4 (y 240-1680) and Instagram 4:5 (y 285-1635) grid crops; the title stays inside both.
python3 src/cover.py [OUT.png] [--k 1.10 --cy 930]"""
import sys, os, numpy as np, cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stage_b as B
a=sys.argv[1:]; OUT=a[0] if a and not a[0].startswith("--") else "build/sweet_tooth_cover.png"
arg=lambda n,d: float(a[a.index(n)+1]) if n in a else d
K=arg("--k",1.10); CY=arg("--cy",930.0); CX=540.0
f=B.frame(0.0)
M=np.float32([[K,0,CX*(1-K)],[0,K,CY*(1-K)]])
c=cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
cv2.imwrite(OUT,cv2.cvtColor(c,cv2.COLOR_RGB2BGR)); print(OUT,"x%.2f about (%d,%d); title now y %d-%d"%(K,CX,CY,CY+(520-CY)*K,CY+(659-CY)*K))
