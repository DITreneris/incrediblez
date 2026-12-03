"""COLD CALL, review pass: the hat, the bareheaded figure (Gemini bare_2, only the figure used), the hero leaflet,
the page turn. Cached in build/parts2.npz."""
import os, sys, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import look as L, parts as Q
P=L.P; H,W=L.H,L.W; xx,yy=L.xx,L.yy
HAT_POLY=[(741,1137),(791,1133),(794,1178),(801,1186),(796,1193),(760,1195),(733,1190),(731,1181),(744,1177)]
BARE_POLY=[(726,1196),(736,1170),(752,1156),(775,1150),(798,1160),(812,1185),(814,1205),(822,1212),(850,1260),(865,1300),(880,1330),
           (908,1442),(895,1447),(862,1365),(862,1470),(840,1482),(808,1470),(800,1405),(772,1470),(728,1470),(740,1420),(758,1360),
           (733,1340),(718,1300),(716,1260),(740,1240),(732,1215)]
def _grab(img,poly,it=6):
    pm=np.zeros((H,W),np.uint8); cv2.fillPoly(pm,[np.array(poly,np.int32)],1)
    m=np.full((H,W),cv2.GC_BGD,np.uint8)
    m[cv2.dilate(pm,np.ones((13,13),np.uint8))>0]=cv2.GC_PR_BGD; m[pm>0]=cv2.GC_PR_FGD
    m[cv2.erode(pm,np.ones((13,13),np.uint8))>0]=cv2.GC_FGD
    bgr=cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR); a=np.zeros((1,65)); b=np.zeros((1,65))
    cv2.grabCut(bgr,m,None,a,b,it,cv2.GC_INIT_WITH_MASK)
    out=((m==1)|(m==3)).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(out); out=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
    return cv2.morphologyEx(out,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
CACHE='build/parts2.npz'
if os.path.exists(CACHE) and os.path.getmtime(CACHE)>os.path.getmtime(__file__):
    Z=np.load(CACHE); BARE=Z['BARE']; BMASK=Z['BMASK']; HAT=Z['HAT']; HMASK=Z['HMASK']
else:
    B=np.load('build/bare_2_reg.npy')
    BMASK=_grab(B,BARE_POLY)
    # tone: the coat and trousers to picture 1's
    both=(BMASK>0)&(Q.MAN>0)&(yy>1230)
    BARE=B*(P[both].mean(0)/B[both].mean(0))
    HMASK=_grab(P,HAT_POLY,5)&(yy<1197).astype(np.uint8)
    HAT=P.copy()
    np.savez_compressed(CACHE,BARE=BARE.astype(np.float32),BMASK=BMASK,HAT=HAT.astype(np.float32),HMASK=HMASK)
ys,xs=np.where(HMASK>0); HB=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
HSPR=HAT[HB[1]:HB[3],HB[0]:HB[2]]; HA=cv2.GaussianBlur(HMASK.astype(np.float32),(0,0),0.7)[HB[1]:HB[3],HB[0]:HB[2]]
HAT_C=np.array([(HB[0]+HB[2])/2,(HB[1]+HB[3])/2])
ys,xs=np.where(BMASK>0); HEAD_TOP=np.array([float(xs[ys<ys.min()+6].mean()),float(ys.min())])
# where the hat sits on the bare head: its brim on the hair, a little forward, levelled (picture 1 tilts it back)
HAT_ON=np.array([HEAD_TOP[0]-1,HEAD_TOP[1]+(HAT_C[1]-HB[1])-8]); HAT_TILT=-6.0

def figure(img,lean_px,hop_px,hat):
    """top-hat: the bareheaded figure (always), sheared about his feet; hat (x,y,ang) drawn on top if given."""
    clean=Q.no_man(img)
    w=np.clip((1470-yy)/330.0,0,1)**1.15
    dx=-lean_px*w; dy=-hop_px*np.clip((1480-yy)/40,0,1)
    mx=(xx-dx).astype(np.float32); my=(yy-dy).astype(np.float32)
    fig=cv2.remap(BARE,mx,my,cv2.INTER_LINEAR); fa=cv2.remap(BMASK.astype(np.float32),mx,my,cv2.INTER_LINEAR)
    fa=cv2.GaussianBlur(fa,(0,0),0.8)[...,None]
    out=clean*(1-fa)+fig*fa
    if hat is not None:
        x,y,ang=hat
        out,_=L.paste(out,HSPR,HA,x,y,1.0,ang)
    return out

def hat_on_head(lean_px,hop_px):
    """the hat's centre when it sits on his head, moved with the shear at that height."""
    w=np.clip((1470-HAT_ON[1])/330.0,0,1)**1.15
    return (HAT_ON[0]-lean_px*w,HAT_ON[1]-hop_px,HAT_TILT)

# ---------------- the hero leaflet: from the doorway to the newspaper's top edge, folded over it
PAPER_EDGE=np.array([583.,364.])
def hero(img,h,start):
    if h<=0.001: return img
    spr,a=Q.LEAF[1]
    if h<=1:                                   # flying, turning, from the briefcase to the paper
        u=h; x=start[0]+(PAPER_EDGE[0]-start[0])*u; y=start[1]+(PAPER_EDGE[1]+18-start[1])*u-60*np.sin(np.pi*u)
        tilt=0.3+0.7*abs(np.cos(u*4.0))
        s2=cv2.resize(spr,(max(2,int(spr.shape[1]*tilt)),spr.shape[0])); a2=cv2.resize(a,(s2.shape[1],s2.shape[0]))
        out,_=L.paste(img,s2,a2,x,y,1.0,-200*u+20)
        return out
    # folded over the top edge: the front flap hangs down the paper, red header toward camera (upside down)
    f=min(h-1,1.0)
    flap=spr[::-1]                              # header at the bottom of the hanging flap
    hh=int(flap.shape[0]*(0.45+0.25*f)); fl=cv2.resize(flap[-hh:],(flap.shape[1],hh)); fa=cv2.resize(a[-hh:],(flap.shape[1],hh))
    back=spr[:int(spr.shape[0]*0.3)]*0.8; ba=a[:back.shape[0]]
    out=img
    # the back flap sticks up behind the edge, the front flap hangs over the column, with a soft shadow on the paper
    out,_=L.paste(out,back,ba,PAPER_EDGE[0]+2,PAPER_EDGE[1]-back.shape[0]/2+2,1.0,-4)
    sh=np.exp(-(((xx-PAPER_EDGE[0]-3)/16)**2+((yy-PAPER_EDGE[1]-hh/2-3)/(hh*0.55))**2))*0.35
    out=out*(1-sh[...,None])
    sw=2*np.sin(f*9)*np.exp(-f*2)
    out,_=L.paste(out,fl,fa,PAPER_EDGE[0],PAPER_EDGE[1]+hh/2,1.0,sw)
    return out

# ---------------- one page turn: the right page lifts about the spine and lies over the left page
SPINE=604.0
PAGE_POLY=np.array([(604,372),(626,366),(650,355),(664,353),(662,372),(648,408),(636,438),(605,444)],np.int32)
_pm=np.zeros((H,W),np.uint8); cv2.fillPoly(_pm,[PAGE_POLY],1)
ys,xs=np.where(_pm>0); PB=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
PSPR=P[PB[1]:PB[3],PB[0]:PB[2]].copy(); PA=cv2.GaussianBlur(_pm.astype(np.float32),(0,0),0.7)[PB[1]:PB[3],PB[0]:PB[2]]
def page(img,u):
    if u<=0.001 or u>=0.999: return img
    c=np.cos(np.pi*u); w=PB[2]-PB[0]; h=PB[3]-PB[1]
    nw=max(2,int(round(w*abs(c))))
    spr=PSPR if c>0 else PSPR[:,::-1]*0.82
    a=PA if c>0 else PA[:,::-1]
    sp=cv2.resize(spr,(nw,h)); al=cv2.resize(a,(nw,h))*(1-np.clip((u-0.85)/0.15,0,1))
    lift=int(6*np.sin(np.pi*u))
    x0=int(SPINE) if c>0 else int(SPINE)-nw
    out=img.copy(); y0=PB[1]-lift
    seg=out[y0:y0+h,x0:x0+nw]; out[y0:y0+h,x0:x0+nw]=seg*(1-al[...,None])+sp*al[...,None]
    return out

# ---------------- the other leaflets: three, edge-on, fluttering by the door (the review: depth, not a scatter)
DOOR_LEAVES=[((372,410),0.30,-30),((402,470),0.40,20),((385,528),0.28,75)]
def door_leaves(img,f,c):
    if f<=0.001: return img
    out=img
    for k,((tx,ty),tilt,ang) in enumerate(DOOR_LEAVES):
        spr,a=Q.LEAF[3+k]
        fk=np.clip(f*1.3-k*0.15,0,1)
        x=L.DC+(tx-L.DC)*fk; y=455+(ty-455)*fk
        t=tilt+0.12*np.sin(c*0.9+k*2)
        s2=cv2.resize(spr,(max(2,int(spr.shape[1]*t)),spr.shape[0])); a2=cv2.resize(a,(s2.shape[1],s2.shape[0]))
        out,_=L.paste(out,s2,a2,x,y,0.85,ang+8*np.sin(c*0.7+k),shade=0.85)
    return out
