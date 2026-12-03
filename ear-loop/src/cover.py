# ECHO CHAMBER cover: the frame-0 strike, reframed so ear, brain, bell and title sit inside the
# TikTok 3:4 (y 240-1680) and Instagram 4:5 (y 285-1635) grid crops.  python3 src2/cover.py OUT.png [--k 0.88 --ear 330 --ty 335]
import sys,os; sys.argv=[sys.argv[0],"/tmp/_cov"]+sys.argv[1:]
import numpy as np, cv2
sys.path.insert(0,os.path.dirname(__file__)); import stage_b as B
a=sys.argv; arg=lambda n,d: float(a[a.index(n)+1]) if n in a else d
OUT=a[2] if len(a)>2 and not a[2].startswith("--") else "build/echo_chamber_cover.png"
K=arg("--k",0.88); EAR=arg("--ear",360); TY=int(arg("--ty",365))
EAR0=110+30                                   # ear top in the film: canvas y 110 at OY=-30 -> 140 px into the scaled master
B.S=0.70*K; B.OX=int(round((1080-B.W*B.S)/2)); B.OY=int(round(EAR-EAR0*K))
can=B.layout(B.master_frame(0))
y0=B.OY
if y0>0:                                      # rows above the painting: the carved base panel, flipped, as a cornice
    top=can[1920-y0:][::-1].copy()            # (mirroring the arch would hang an upside-down ear over the film)
    ramp=np.linspace(0.55,0.85,y0)[:,None,None]; can[:y0]=top*ramp
B.TITLE_Y=TY; B.TA,B.TC,B.TU,B.TD=B.title_layer()
B.finish(can).save(OUT); print(OUT,"S",round(B.S,3),"OY",B.OY)
