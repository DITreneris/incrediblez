"""SWEET TOOTH frames v2: python3 src/stage_b.py OUT --from A --to B [--half] [--list a,b,c]"""
import os, sys, time, numpy as np, cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import look as L, timeline as T
BOWL_OCC=L.BOWL_A*(L.yy>1150)
LIP=np.array([-62.,-6.])                                   # the spoon bowl's lip, relative to its centre (unturned)
def frame(c):
    img=L.UNDER_T.copy()
    img,ring=L.lever(img,T.lever(c))
    img=L.tongue_bend(img,T.lick(c))
    img=L.spring_wind(img,T.spring(c))
    a_,sz=T.wet(c); img=L.dent(img,T.HEAP,min(1.0,a_*1.6)); img=L.wet(img,T.HEAP,sz,a_)
    G=T.grains(c)
    for st,p,sc,rot,al,m in G:
        if st=='tongue': img=L.grain(img,p,sc,rot,al,m)
    img=L.bowl(img)
    img,eye=L.arm_and_crown2(img,T.arm_tilt(c),T.crown_drop(c),T.press(c),T.glow(c),T.shiver(c))
    img=L.thread_eye(img,eye,ring,pulse=T.pulse(c))
    ang=T.spoon_ang(c); M=L.R(L.HINGE,ang)
    img=L.spoon(img,ang,full=False,front=BOWL_OCC if T.spoon_in_bowl(c) else None)
    tp=lambda off: M@np.array([L.BOWLC[0]+off[0],L.BOWLC[1]+off[1],1.0])
    for i,(st,p,sc,rot,al,m) in enumerate(G):
        if st=='spoon':
            q=tp(p)
            if T.spoon_in_bowl(c) and q[1]>1150: continue        # under the sugar in the bowl
            img=L.grain(img,q,sc,rot-ang,al,m)
        elif st=='fall':
            t=p; q0=tp(LIP+[0,-4]); q1=T.G_LAND[i]
            q=q0+(q1-q0)*t+np.array([0,-18*t*(1-t)])
            img=L.grain(img,q,sc,rot,1.0,0.0)
    return L.finish(img)
if __name__=="__main__":
    a=sys.argv[1:]; OUT=a[0]; os.makedirs(OUT,exist_ok=True); half="--half" in a
    if "--list" in a: ks=[int(v) for v in a[a.index("--list")+1].split(",")]
    else:
        lo,hi=0,T.N*(2 if half else 1)
        if "--from" in a: lo=int(a[a.index("--from")+1]); hi=int(a[a.index("--to")+1])
        ks=range(lo,hi)
    t0=time.time()
    for k in ks:
        c=k/2.0 if half else k
        cv2.imwrite(f"{OUT}/f_{k:03d}.png",cv2.cvtColor(frame(c),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_PNG_COMPRESSION,1])
        print("frame",k,round(time.time()-t0,1),flush=True)
