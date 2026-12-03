"""FULL DISCLOSURE cover: frame 0 (the slam), the picture at 0.92 and lowered so the candle flame, the brain and the bowl
sit inside the TikTok 3:4 (y 240-1680) and Instagram 4:5 (y 285-1635) grid crops; the title scales and moves with it.
python3 src/cover.py OUT.png [--k 0.92 --oy 290]"""
import sys, os, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
a=sys.argv[1:]; OUT=a[0] if a and not a[0].startswith("--") else "build/full_disclosure_cover.png"
arg=lambda n,d: float(a[a.index(n)+1]) if n in a else d
import look, stage_b as B, timeline as T
K=arg("--k",0.92); OY=int(arg("--oy",290)); OX0,OY0=look.OX,look.OY
look.TX=OX0+(look.TX-OX0)*K+ (int(round((1080-look.W*look.S*K)/2))-OX0); look.TY=OY+(look.TY-OY0)*K
look.S=look.S*K; look.OX=int(round((1080-look.W*look.S)/2)); look.OY=OY
look.TA,look.TC,look.TU,look.TD,look.TBOX=look.title_layer(K)
f=look.frame(B.master(0),0.0)
cv2.imwrite(OUT,cv2.cvtColor(f,cv2.COLOR_RGB2BGR)); print(OUT,"S",round(look.S,3),"OY",OY,"title",look.TBOX)
