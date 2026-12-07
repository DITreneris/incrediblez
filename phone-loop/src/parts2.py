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
# v04 (7 Dec): the bareheaded man is the painting's own top-hat with only the hat taken off (src/nohat.py, Gemini
# nohat_2): his face, moustache and sharpness stay the painting's. bare_2 (another man, half as sharp, its forehead cut
# by the horn's shadow where the brim had been) is no longer used.
if all(os.path.exists('build/nohat_%s.npy'%n) for n in ('fig','mask','bg')) and not os.environ.get('NOHAT_BUILD'):
    BARE=np.load('build/nohat_fig.npy'); BMASK=np.load('build/nohat_mask.npy'); NH_BG=np.load('build/nohat_bg.npy')
else: NH_BG=None
ys,xs=np.where(BMASK>0); HEAD_TOP=np.array([float(xs[ys<ys.min()+6].mean()),float(ys.min())])
# where the hat sits on the bare head: its brim on the hair, a little forward, levelled (picture 1 tilts it back)
HAT_ON=np.array([HEAD_TOP[0]-1,HEAD_TOP[1]+(HAT_C[1]-HB[1])-8]); HAT_TILT=-6.0

def figure(img,lean_px,hop_px,hat,g=1.0):
    """top-hat: the bareheaded figure (always), sheared about his feet; hat (x,y,ang) drawn on top if given.
    g: the horn's swell, so the patch of horn where the hat was swells with it."""
    if abs(g-1)>1e-4 and NH_BG is not None:                          # the plate behind him, swollen with the horn like the rest of the brass
        beh=Q.horn(Q._behind(img),g); m=cv2.GaussianBlur(cv2.dilate(Q.MAN,np.ones((13,13),np.uint8)).astype(np.float32),(0,0),1.5)
        M=np.float32([[g,0,Q.PIVOT[0]*(1-g)],[0,g,Q.PIVOT[1]*(1-g)]])
        A=np.maximum(m,cv2.warpAffine(Q.HORNFULL,M,(W,H)))[...,None]  # the whole swollen horn from the clean plate: no outline of him left in the brass
        clean=img*(1-A)+beh*A
    else: clean=Q.no_man(img)
    if NH_BG is not None and not os.path.exists('build/empty_reg_1.npy'):   # where the hat was: the edit's horn (not needed with the empty-horn plate)
        M=np.float32([[g,0,Q.PIVOT[0]*(1-g)],[0,g,Q.PIVOT[1]*(1-g)]])
        bgm=cv2.GaussianBlur(cv2.warpAffine(NH_BG,M,(W,H)),(0,0),2.0)[...,None]
        clean=clean*(1-bgm)+cv2.warpAffine(BARE,M,(W,H),borderMode=cv2.BORDER_REFLECT)*bgm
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

# ---------------- the fall (Gemini fall_2): upside down in the glass, arms flung out; only what is inside the
# glass is used. His briefcase and bowler (outside the glass in the edit) fall in after him, a beat late.
FALL_POLY=[(48,648),(150,648),(150,700),(136,760),(140,800),(142,840),(136,880),(115,892),(60,892),(24,872),(20,830),(38,790),(48,740),(44,700)]
CASE_POLY=[(140,872),(150,866),(196,866),(208,880),(206,932),(150,938),(138,926)]
BOWL_POLY=[(168,700),(190,688),(210,700),(212,730),(196,742),(172,736)]
FCACHE='build/fall.npz'
if os.path.exists(FCACHE) and os.path.getmtime(FCACHE)>os.path.getmtime(__file__):
    Z=np.load(FCACHE); FALLI=Z['FALLI']; FMASK=Z['FMASK']; CMASK=Z['CMASK']; BMASK2=Z['BMASK2']
else:
    F=np.load('build/fall_2_reg.npy')
    FMASK=(_grab(F,FALL_POLY)&(L.GL>0)).astype(np.uint8)
    # trim the edit's own glass: keep what differs from its glass tone, plus a firm core (as the rider's halo)
    gl=F[(L.GL>0)&(FMASK==0)].mean(0) if ((L.GL>0)&(FMASK==0)).sum()>50 else F[L.GL>0].mean(0)
    dif=np.abs(cv2.GaussianBlur(F,(0,0),1.2)-gl).sum(2)
    core=cv2.erode(FMASK,np.ones((9,9),np.uint8))
    FMASK=(FMASK&((dif>55)|(core>0))).astype(np.uint8)
    FMASK=cv2.morphologyEx(FMASK,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    CMASK=_grab(F,CASE_POLY,5); BMASK2=_grab(F,BOWL_POLY,5)
    # tone to picture 1's rider (the same man, the same glass light)
    g=(L.P[L.RID>0.5].mean(0)/F[FMASK>0].mean(0)); FALLI=F*g
    np.savez_compressed(FCACHE,FALLI=FALLI.astype(np.float32),FMASK=FMASK,CMASK=CMASK,BMASK2=BMASK2)
def _spr(m,img):
    ys,xs=np.where(m>0); b=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
    return img[b[1]:b[3],b[0]:b[2]].copy(),cv2.GaussianBlur(m.astype(np.float32),(0,0),0.7)[b[1]:b[3],b[0]:b[2]],np.array([(b[0]+b[2])/2,(b[1]+b[3])/2])
FSPR,FA,FHOME=_spr(FMASK,FALLI); CSPR,CA,_=_spr(CMASK,FALLI); BSPR,BA,_=_spr(BMASK2,FALLI)
AXIS=(L.WAX1-L.WAX0)/np.linalg.norm(L.WAX1-L.WAX0)
def window_fall(img,s,s_jam,props):
    """the glass with him upside down: s along the cord (s_jam = the edit's own place); props = (case, bowler),
    each None or (x, y, angle) in master pixels, drawn inside the glass only."""
    out=img*(1-L.GL[...,None])+L.EMPTY*L.GL[...,None]
    off=(s-s_jam)/(L.S_WIN1-L.S_WIN0)*np.linalg.norm(L.WAX1-L.WAX0)
    c=FHOME+AXIS*off
    lay=np.zeros_like(out); al=np.zeros(out.shape[:2],np.float32)
    lay,al=L.paste(lay,FSPR,FA,c[0],c[1],1.0)
    for spr,a,p,sc in ((CSPR,CA,props[0],0.62),(BSPR,BA,props[1],0.75)):
        if p is None: continue
        l2,a2=L.paste(np.zeros_like(out),spr,a,p[0]+AXIS[0]*off,p[1]+AXIS[1]*off,sc,p[2])
        lay=lay*(1-a2[...,None])+l2*a2[...,None]; al=np.maximum(al,a2)
    al=al*cv2.GaussianBlur(L.GL,(0,0),1.0)
    return out*(1-al[...,None])+lay*al[...,None]

# ---------------- the hanging receiver swings on its hook when the salesman lands in the phone
RECV_POLY=[(238,1125),(310,1120),(318,1160),(300,1175),(302,1270),(340,1290),(345,1340),(325,1372),(220,1372),(198,1340),(200,1295),(245,1272),(250,1175),(236,1160)]
RPIV=np.array([275.,1128.])
RCACHE='build/recv.npz'
if os.path.exists(RCACHE) and os.path.getmtime(RCACHE)>os.path.getmtime(__file__):
    Z=np.load(RCACHE); RMASK=Z['RMASK']; RCLEAN=Z['RCLEAN']
else:
    RMASK=_grab(P,RECV_POLY,5)
    m=cv2.dilate(RMASK,np.ones((9,9),np.uint8))
    RCLEAN=cv2.inpaint(P.astype(np.uint8),m*255,13,cv2.INPAINT_TELEA).astype(np.float32)
    det=P-cv2.GaussianBlur(P,(0,0),5); RCLEAN=RCLEAN+np.roll(det,-170,axis=1)*0.7*cv2.GaussianBlur(m.astype(np.float32),(0,0),3)[...,None]
    np.savez_compressed(RCACHE,RMASK=RMASK,RCLEAN=RCLEAN.astype(np.float32))
def receiver(img,px):
    """px: swing at the earpiece cup (about 200 px below the hook)."""
    if abs(px)<0.05: return img
    ang=np.degrees(px/200.0)
    m=cv2.GaussianBlur(cv2.dilate(RMASK,np.ones((7,7),np.uint8)).astype(np.float32),(0,0),1.5)[...,None]
    out=img*(1-m)+RCLEAN*m
    M=cv2.getRotationMatrix2D((float(RPIV[0]),float(RPIV[1])),ang,1.0)
    s=cv2.warpAffine(P,M,(W,H)); a=cv2.warpAffine(cv2.GaussianBlur(RMASK.astype(np.float32),(0,0),0.7),M,(W,H))[...,None]
    return out*(1-a)+s*a

# ---------------- the giant's eyes: three painted poses, switched in one frame (a saccade)
# 0 left (the painting), 1 up (Gemini roll_2), 2 down-right (Gemini down_2); only the eye zones are used
EYEZ=np.zeros((H,W),np.float32)
cv2.ellipse(EYEZ,(645,661),(68,34),-6,0,360,1,-1); cv2.ellipse(EYEZ,(808,650),(58,31),-4,0,360,1,-1)
EYEZ=cv2.GaussianBlur(EYEZ,(0,0),6)
def _pose(name):
    E=np.load(f'build/{name}_reg.npy')
    ring=(cv2.GaussianBlur(EYEZ,(0,0),12)>0.05)&(EYEZ<0.2)
    g=P[ring].mean(0)/E[ring].mean(0)                       # tone to the painting's skin around the eyes
    return E*g
EPOSE=[P,_pose('roll_2'),_pose('down_2')]
def eye_pose(img,k):
    if k==0: return img
    return img*(1-EYEZ[...,None])+EPOSE[k]*EYEZ[...,None]

# ---------------- the hat: trimmed to the hat (its cut carried a sliver of forehead), and the mouth of the bell
HMASK=(HMASK&(cv2.GaussianBlur(P,(0,0),1.0).mean(2)<92)).astype(np.uint8)
HMASK=cv2.morphologyEx(HMASK,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
n_,lab_,st_,_=cv2.connectedComponentsWithStats(HMASK); HMASK=(lab_==1+np.argmax(st_[1:,4])).astype(np.uint8)
ys,xs=np.where(HMASK>0); HB=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
HSPR=HAT[HB[1]:HB[3],HB[0]:HB[2]]; HA=cv2.GaussianBlur(HMASK.astype(np.float32),(0,0),0.7)[HB[1]:HB[3],HB[0]:HB[2]]
HAT_C=np.array([(HB[0]+HB[2])/2,(HB[1]+HB[3])/2])
MOUTH=np.zeros((H,W),np.float32); cv2.ellipse(MOUTH,(735,1153),(72,170),0,0,360,1,-1)   # inside the rim only
def mouth(k):
    """the bell's opening, swollen with the horn (k)"""
    M=np.float32([[k,0,Q.PIVOT[0]*(1-k)],[0,k,Q.PIVOT[1]*(1-k)]])
    return cv2.GaussianBlur(cv2.warpAffine(MOUTH,M,(W,H)),(0,0),2)

# ---------------- the painting's top-hat, with his hat lifting off (the swallow's first frames)
HEAD_UNDER=P[1194:1204,778:796].reshape(-1,3).mean(0)*0.7     # under a lifted brim: his own hair (below the brim at the back), in shadow
def tophat_tipped(img,src,lean_px,hop_px,tip,g=1.0):
    """the painting's figure without its hat; the hat drawn by the caller. v04: his own hair from the no-hat edit."""
    if NH_BG is not None: return figure(img,lean_px,hop_px,None,g)
    clean=Q.no_man(img)
    w=np.clip((1470-yy)/330.0,0,1)**1.15
    mx=(xx+lean_px*w).astype(np.float32); my=(yy+hop_px*np.clip((1480-yy)/40,0,1)).astype(np.float32)
    body=(Q.MAN&(1-cv2.dilate(HMASK,np.ones((3,3),np.uint8)))).astype(np.float32)
    hair=np.zeros((H,W),np.float32); cv2.ellipse(hair,(int(HAT_C[0]+10),int(HB[3]-6)),(22,8),0,180,360,1,-1)   # the crown, at the back
    hair=cv2.GaussianBlur(hair*np.clip(tip*3,0,1),(0,0),2)
    s=src.copy(); s=s*(1-hair[...,None])+HEAD_UNDER*hair[...,None]
    a=np.maximum(body,hair)
    fig=cv2.remap(s,mx,my,cv2.INTER_LINEAR); fa=cv2.GaussianBlur(cv2.remap(a,mx,my,cv2.INTER_LINEAR),(0,0),0.8)[...,None]
    return clean*(1-fa)+fig*fa
