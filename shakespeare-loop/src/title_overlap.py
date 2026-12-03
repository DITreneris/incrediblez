import sys, numpy as np
argv=sys.argv[:]; sys.argv=["stage_b.py","build/x","/mnt/user-data/uploads/b4965f3e-image.jpg"]+argv[1:]
import stage_b as sb
cap={}
def fake_look(comp,sa,k): cap["a"]=sb.cam(sa,k,sb.cv2.INTER_LINEAR); return None
sb.look=fake_look
T=(sb.TA[...,0]>0.2); ys,xs=np.where(T); bx=(xs.min(),ys.min(),xs.max(),ys.max()); print("title box on screen: x %d-%d, y %d-%d"%(bx[0],bx[2],bx[1],bx[3]))
worst=(0,-1); gaps=[]
for c in range(225):
    sb.frame(c); a=cap["a"]>0.3
    ov=int((a&T).sum())
    # nearest moving pixel to the title block, inside the columns the title occupies (with 20 px margin)
    reg=a[:, max(bx[0]-20,0):bx[2]+20]; yy=np.where(reg.any(axis=1))[0]; top=int(yy.min()) if len(yy) else 9999
    gaps.append((c,top-bx[3],ov))
    if ov>worst[0]: worst=(ov,c)
g=sorted(gaps,key=lambda t:t[1])[:6]
print("letters covered by a moving thing, worst frame: %d px (frame %d)"%worst)
print("smallest gaps below the title (frame, px, covered px):",g)
print("frames with any overlap:",[c for c,_,ov in gaps if ov>0][:20])
