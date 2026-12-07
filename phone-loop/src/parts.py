"""COLD CALL parts for the comedy beats (grill 2): horn, top-hat, irises, brochures, the lit salesman, the door leaf.
Cut once from picture 1 and cached in build/parts.npz."""
import os, sys, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import look as L
P=L.P; H,W=L.H,L.W; xx,yy=L.xx,L.yy

def _grab(poly,it=5):
    pm=np.zeros((H,W),np.uint8); cv2.fillPoly(pm,[np.array(poly,np.int32)],1)
    m=np.full((H,W),cv2.GC_BGD,np.uint8)
    m[cv2.dilate(pm,np.ones((11,11),np.uint8))>0]=cv2.GC_PR_BGD; m[pm>0]=cv2.GC_PR_FGD
    m[cv2.erode(pm,np.ones((13,13),np.uint8))>0]=cv2.GC_FGD
    bgr=cv2.cvtColor(P.astype(np.uint8),cv2.COLOR_RGB2BGR); a=np.zeros((1,65)); b=np.zeros((1,65))
    cv2.grabCut(bgr,m,None,a,b,it,cv2.GC_INIT_WITH_MASK)
    out=((m==1)|(m==3)).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(out); out=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
    return cv2.morphologyEx(out,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))

HORN_POLY=[(450,1100),(520,1080),(600,1040),(660,990),(700,972),(745,985),(785,1040),(808,1120),(812,1200),(800,1270),(770,1320),(720,1340),(680,1330),(640,1290),(570,1230),(510,1200),(450,1195)]
MAN_POLY=[(735,1185),(740,1140),(790,1135),(795,1185),(820,1210),(850,1260),(865,1300),(880,1330),(908,1442),(895,1447),(862,1365),(862,1470),(840,1482),(808,1470),(800,1405),(772,1470),(728,1470),(740,1420),(758,1360),(733,1340),(718,1300),(716,1260),(740,1240),(735,1215)]
EYE_POLY=[[(590,667),(615,650),(650,640),(685,647),(692,652),(670,672),(630,682),(600,680)],
          [(767,645),(790,632),(820,630),(847,637),(852,647),(835,655),(800,655),(775,652)]]
CACHE='build/parts.npz'
if os.path.exists(CACHE) and os.path.getmtime(CACHE)>os.path.getmtime(__file__):
    Z=np.load(CACHE); MAN=Z['MAN']; HORN=Z['HORN']; EYES=Z['EYES']; NOIRIS=Z['NOIRIS']; IRIS=Z['IRIS']
else:
    MAN=_grab(MAN_POLY)
    HORN=_grab(HORN_POLY)*(1-cv2.dilate(MAN,np.ones((3,3),np.uint8)))
    EYES=np.zeros((H,W),np.uint8)
    for p in EYE_POLY: cv2.fillPoly(EYES,[np.array(p,np.int32)],1)
    g=P.mean(2); IRIS=((g<105)&(EYES>0)).astype(np.uint8)
    IRIS=cv2.morphologyEx(IRIS,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); IRIS=cv2.dilate(IRIS,np.ones((5,5),np.uint8))&EYES
    NOIRIS=cv2.inpaint(P.astype(np.uint8),IRIS*255,7,cv2.INPAINT_TELEA).astype(np.float32)
    np.savez_compressed(CACHE,MAN=MAN,HORN=HORN,EYES=EYES,NOIRIS=NOIRIS,IRIS=IRIS)
EYEF=cv2.GaussianBlur(EYES.astype(np.float32),(0,0),0.8)

def eyes(img,dx,dy):
    if abs(dx)<0.05 and abs(dy)<0.05: return img
    out=img*(1-EYEF[...,None])+NOIRIS*EYEF[...,None]
    M=np.float32([[1,0,dx],[0,1,dy]])
    ir=cv2.warpAffine(P,M,(W,H)); ia=cv2.warpAffine(cv2.GaussianBlur(L.np.float32(IRIS),(0,0),0.7),M,(W,H))*EYEF
    out=out*(1-ia[...,None])+ir*ia[...,None]
    # the upper lid's shadow falls on whatever sits under it
    top=np.zeros((H,W),np.float32)
    for p in EYE_POLY:
        pa=np.array(p,np.float32); y0=pa[:,1].min()
        top+=np.clip(1-(yy-y0)/10,0,1)*EYES
    return out          # review: the lid shadow read as a squint, dropped

PIVOT=np.array([458.,1148.])
HORNFULL=None
def no_man(img):
    d=13 if os.path.exists('build/empty_reg_1.npy') else 5        # v04: with a real empty horn, take his soft edge too (it swelled out as an outline)
    m=cv2.GaussianBlur(cv2.dilate(MAN,np.ones((d,d),np.uint8)).astype(np.float32),(0,0),1.5)[...,None]
    return img*(1-m)+_behind(img)*m
def horn(img,k):
    """the horn swells about its throat; top-hat stays in front (drawn by lean())."""
    if abs(k-1)<1e-4: return img
    M=np.float32([[k,0,PIVOT[0]*(1-k)],[0,k,PIVOT[1]*(1-k)]])
    global HORNFULL
    if HORNFULL is None:
        pm=np.zeros((H,W),np.uint8); cv2.fillPoly(pm,[np.array(HORN_POLY,np.int32)],1)
        dm=cv2.dilate(MAN,np.ones((17,17),np.uint8)); full=np.maximum(HORN,pm&dm)
        if os.path.exists('build/empty_reg_1.npy'):              # v04: behind him, wherever the empty horn shows brass, it swells with the horn
            E=np.load('build/empty_reg_1.npy'); hsv=cv2.cvtColor(np.clip(E,0,255).astype(np.uint8),cv2.COLOR_RGB2HSV)
            brass=((hsv[...,2]>120)&(hsv[...,0]>=10)&(hsv[...,0]<=30)).astype(np.uint8)
            brass=cv2.morphologyEx(brass,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
            full=np.maximum(full,dm&brass)
        HORNFULL=cv2.GaussianBlur(full.astype(np.float32),(0,0),0.8)
    s=cv2.warpAffine(img,M,(W,H)); a=cv2.warpAffine(HORNFULL,M,(W,H))
    # a brighter swell: the brass stretches and catches more light
    s=s*(1+0.6*(k-1))
    return img*(1-a[...,None])+s*a[...,None]

def lean(img,src,amt,lift=0.0):
    """top-hat leaning into the horn: his body shears left about his feet. src: the picture he is taken from
    (drawn before the horn swelled, so his own pixels are not scaled)."""
    w=np.clip((1470-yy)/330.0,0,1)**1.15
    reg=cv2.GaussianBlur(cv2.dilate(MAN,np.ones((1,1),np.uint8)).astype(np.float32),(0,0),1)
    dx=-amt*w; dy=-lift*np.clip((1480-yy)/40,0,1)
    mx=(xx-dx).astype(np.float32); my=(yy-dy).astype(np.float32)
    man=cv2.remap(src,mx,my,cv2.INTER_LINEAR); ma=cv2.remap(MAN.astype(np.float32),mx,my,cv2.INTER_LINEAR)
    ma=cv2.GaussianBlur(ma,(0,0),0.8)
    # where he stood: the background behind him, taken from the clean wall to his right, mirrored in
    return img*(1-ma[...,None])+man*ma[...,None]

_BEH=None
def _behind(img):
    """the picture without top-hat: each row of the hole runs evenly from the colour at its left edge to the
    colour at its right edge (a few rows averaged), softened up and down, with fine grain. No borrowed
    texture: borrowed rows brought the stairs' edges and the cravat's folds into the horn."""
    global _BEH
    if _BEH is None and os.path.exists('build/empty_reg_1.npy'):  # v04: the painted horn and steps without him (Gemini empty_1, src/empty.py)
        m=cv2.GaussianBlur(cv2.dilate(MAN,np.ones((15,15),np.uint8)).astype(np.float32),(0,0),3.0)[...,None]
        _BEH=P*(1-m)+np.load('build/empty_reg_1.npy')*m
    if _BEH is None:
        m=cv2.dilate(MAN,np.ones((9,9),np.uint8)).astype(bool)
        src=cv2.GaussianBlur(P,(0,0),2.0); out=P.copy()
        ys,xs=np.where(m)
        for y in range(ys.min(),ys.max()+1):
            row=np.where(m[y])[0]
            if len(row)==0: continue
            # spans of the hole in this row
            cuts=np.where(np.diff(row)>1)[0]; starts=np.r_[row[0],row[cuts+1]]; ends=np.r_[row[cuts],row[-1]]
            for a,b in zip(starts,ends):
                l=src[max(y-2,0):y+3,max(a-4,0)].mean(0); r=src[max(y-2,0):y+3,min(b+4,W-1)].mean(0)
                t=np.linspace(0,1,b-a+1)[:,None]; out[y,a:b+1]=l*(1-t)+r*t
        out=np.where(m[...,None],cv2.GaussianBlur(out,(0,0),3.0),out)
        rng=np.random.default_rng(5); gr=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),0.8)*4.0
        _BEH=np.where(m[...,None],out+gr[...,None],P)
    return _BEH

# ---------------- the salesman in the parlour, lit by the room
def lit_salesman(img,x,yb,scale=0.55,lamp=1.0):
    spr=L.RSPR*np.array([1.06,0.94,0.80],np.float32)       # the lamp's warm light, not the glass's amber
    h,w=L.RA.shape
    # the fire on his right side
    g=np.linspace(0,1,w,dtype=np.float32)[None,:,None]**2
    spr=spr+np.array([70,30,0],np.float32)*g*0.6*lamp
    cy=yb-h*scale/2
    # contact shadow on the rug
    sh=np.exp(-(((xx-x)/(w*scale*0.55))**2+((yy-(yb-2))/7.0)**2)*1.0)
    img=img*(1-0.55*sh[...,None])
    out,a=L.paste(img,spr,L.RA,x,cy,scale)
    return out

# ---------------- brochures: cream leaflets with a red masthead and grey lines of print
def leaflet(size=46,seed=0):
    r=np.random.default_rng(seed); h=int(size*1.35); w=size
    s=np.zeros((h,w,3),np.float32)+np.array([236,226,200],np.float32)
    s[2:int(h*0.2),2:w-2]=np.array([168,36,30],np.float32)
    for k in range(6):
        y=int(h*0.28)+k*int(h*0.11); ln=r.uniform(0.5,0.9)*(w-8)
        s[y:y+2,4:4+int(ln)]=np.array([110,100,90],np.float32)
    s*=r.uniform(0.9,1.0)
    a=np.ones((h,w),np.float32); a[:1]=a[-1:]=0.5; a[:,:1]=a[:,-1:]=0.5
    return s,a
LEAF=[]
for k in range(8):
    sp,al=leaflet(36+5*(k%3),k)
    mott=cv2.GaussianBlur(np.random.default_rng(40+k).normal(0,1,sp.shape[:2]).astype(np.float32),(0,0),3)*10
    sp=cv2.GaussianBlur(sp,(0,0),0.9)+mott[...,None]; sp=sp*0.86+np.array([30,14,0],np.float32)   # the lamp's yellow, less white
    LEAF.append((sp,cv2.GaussianBlur(al,(0,0),0.6)))
CAV=(380,330,900,540)        # the parlour's cavity: leaflets stay inside it
def brochures(img,f,origin,c=0.0):
    """f 0..1: the fan out of the briefcase; each leaflet flies to its own place, turning and tilting."""
    if f<=0.001: return img
    r=np.random.default_rng(11)
    out=img
    tg=[(np.clip(origin[0]+r.uniform(40,330),CAV[0],CAV[2]),np.clip(origin[1]+r.uniform(-150,25),CAV[1],CAV[3])) for _ in LEAF]
    for k,(spr,a) in enumerate(LEAF):
        fk=np.clip(f*1.25-k*0.02,0,1)
        x=origin[0]+(tg[k][0]-origin[0])*fk; y=origin[1]+(tg[k][1]-origin[1])*fk-50*np.sin(np.pi*fk)
        ang=r.uniform(-180,180)*fk+12*np.sin(c*0.7+k)
        tilt=0.35+0.65*abs(np.cos(r.uniform(0,3)+fk*2.5))          # a leaflet seen turning: narrow, then full
        s2=cv2.resize(spr,(max(2,int(spr.shape[1]*tilt)),spr.shape[0])); a2=cv2.resize(a,(s2.shape[1],s2.shape[0]))
        shade=0.80+0.25*tilt
        sh=np.exp(-(((xx-x-6)/20)**2+((yy-y-8)/26)**2))*0.25*fk
        out=out*(1-sh[...,None])
        out,_=L.paste(out,s2*np.array([1.0,0.95,0.86],np.float32),a2,x,y,1.0,ang,shade=shade)
    return out
