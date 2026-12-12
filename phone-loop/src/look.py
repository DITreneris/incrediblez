"""COLD CALL: parts as functions of the clock. Master pixels 1080x1920, picture 1 = plate."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); ROOT=os.path.dirname(HERE); os.chdir(ROOT)
import plate_title_lib as PT
P=np.asarray(Image.open('sources/phone_01.png').convert('RGB')).astype(np.float32)
H,W=P.shape[:2]
C=np.load('build/cut.npz'); GL=C['GL'].astype(np.float32); EMPTY=C['EMPTY']
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)

# ---------------- the rider on his trolley, trimmed against the empty glass (no amber halo)
_r=C['RID'].astype(np.uint8)
_d=np.abs(P-EMPTY).sum(2)
RID=(_r&((_d>38)|(cv2.erode(_r,np.ones((15,15),np.uint8))>0))).astype(np.uint8)
RID=cv2.morphologyEx(RID,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(RID); RID=(lab==1+np.argmax(st[1:,4])).astype(np.float32)
RID=cv2.GaussianBlur(RID,(0,0),0.8)
ys,xs=np.where(RID>0.05); RB=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
RSPR=P[RB[1]:RB[3],RB[0]:RB[2]].copy(); RA=RID[RB[1]:RB[3],RB[0]:RB[2]].copy()
RHOME=np.array([(RB[0]+RB[2])/2,(RB[1]+RB[3])/2])          # his place in the window in the painting

def paste(img,spr,a,cx,cy,scale=1.0,ang=0.0,flip=False,shade=1.0):
    """sprite centred at (cx,cy), scaled, turned ang degrees (counter-clockwise)."""
    h,w=a.shape
    M=cv2.getRotationMatrix2D((w/2,h/2),ang,scale); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2
    if flip: spr=spr[:,::-1]; a=a[:,::-1]
    s=cv2.warpAffine(spr,M,(W,H),flags=cv2.INTER_LINEAR); al=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR)[...,None]
    return img*(1-al)+s*shade*al, al[...,0]

# ---------------- the cord: centre line from the phone base (s=0) to the door fitting
_pts=np.array([[210,1488],[160,1460],[109,1410],[77,1350],[52,1290],[38,1230],[28,1170],[31,1110],[36,1060],[44,1020],[50,985],
               [60,965],[78,780],[96,592],
               [104,578],[112,562],[121,545],[132,515],[148,490],[165,472],[185,458],[205,446],[233,433]],np.float32)
def _resample(p,step=2.0):
    seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    s=np.arange(0,seg[-1],step); return np.c_[np.interp(s,seg,p[:,0]),np.interp(s,seg,p[:,1])],s
PATH,PS=_resample(cv2.GaussianBlur(_pts.reshape(-1,1,2),(1,5),0).reshape(-1,2) if False else _pts)
PLEN=PS[-1]
def at(s):
    s=float(np.clip(s,0,PLEN)); i=min(int(s/2.0),len(PATH)-2)
    p=PATH[i]; t=PATH[i+1]-PATH[i]; t=t/(np.linalg.norm(t)+1e-6); return p,t
# where along the path the window is, and the brass caps (no bulge there)
def s_of(pt): return PS[np.argmin(np.linalg.norm(PATH-np.array(pt,np.float32),axis=1))]
S_WIN0,S_WIN1=s_of((60,900)),s_of((92,652))       # glass interior, bottom and top
S_CAP=[(s_of((62,985)),s_of((92,905))),(s_of((92,652)),s_of((104,578))),(s_of((233,433))-14,PLEN),(0,s_of((185,1478)))]
CORDW=40.0

def lump(img,s,size=1.0):
    """the rider inside the cord: the braid stretched across around arclength s."""
    if size<=0.01: return img
    for a,b in S_CAP+[(S_CAP[0][0],S_CAP[1][1])]:
        if a-8<s<b+8: return img
    p,t=at(s); nrm=np.array([-t[1],t[0]])
    L=70*size; x0,x1=int(p[0]-L-60),int(p[0]+L+60); y0,y1=int(p[1]-L-60),int(p[1]+L+60)
    x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,W),min(y1,H)
    X=xx[y0:y1,x0:x1]-p[0]; Y=yy[y0:y1,x0:x1]-p[1]
    d=X*t[0]+Y*t[1]; e=X*nrm[0]+Y*nrm[1]
    k=0.86*size*np.exp(-(d/(0.75*L))**2)
    sg=1.75*CORDW
    f=1-k*np.exp(-(e/sg)**2)
    es=e*f
    mx=p[0]+d*t[0]+es*nrm[0]; my=p[1]+d*t[1]+es*nrm[1]
    src=img
    out=img.copy()
    warped=cv2.remap(src,(mx+0).astype(np.float32)-0,(my).astype(np.float32),cv2.INTER_LINEAR)
    # remap needs absolute coords over the full image: build per-window
    win=cv2.remap(src,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    # shading: the stretched braid darkens at its flanks, a sheen on the ridge
    lo=np.zeros_like(k); hi=np.full_like(k,6*CORDW)          # the swollen edge: where e*f(e) = CORDW/2, by bisection
    for _ in range(30):
        m=(lo+hi)/2; big=m*(1-k*np.exp(-(m/sg)**2))>CORDW/2; hi=np.where(big,m,hi); lo=np.where(big,lo,m)
    half=lo
    rim=np.exp(-((np.abs(e)-half*0.9)/6.0)**2)*k*1.4
    ridge=np.exp(-((e+half*0.35)/7.0)**2)*k*0.5
    win=win*(1-0.45*rim[...,None])+np.array([255,215,205],np.float32)*0.35*ridge[...,None]
    # contact shadow on the wall beside the swollen side
    out[y0:y1,x0:x1]=win
    return out

# ---------------- the window: empty glass, the rider drawn inside it along the capsule's axis
WAX0=np.array([61.,900.]); WAX1=np.array([92.,652.])
def window(img,u,show=True,ang=0.0):
    """u: 0 at the window's bottom, 1 at its top; the painting has him at u_home."""
    out=img*(1-GL[...,None])+EMPTY*GL[...,None]
    if not show: return out
    c=RHOME+(u-U_HOME)*(WAX1-WAX0)
    lay,al=paste(np.zeros_like(img),RSPR,RA,c[0],c[1],1.0,ang)
    al=al*cv2.GaussianBlur(GL,(0,0),1.0)
    return out*(1-al[...,None])+lay*al[...,None]/np.maximum(al[...,None],1e-4)*(al[...,None]>0)
U_HOME=float(np.dot(RHOME-WAX0,WAX1-WAX0)/np.dot(WAX1-WAX0,WAX1-WAX0))

# ---------------- the door in the brain wall: a revolving door about its vertical middle
DOOR=np.zeros((H,W),np.uint8)
cv2.rectangle(DOOR,(316,388),(367,511),1,-1); cv2.ellipse(DOOR,(341,389),(26,28),0,180,360,1,-1)
DOOR=DOOR.astype(np.float32); DC=341.0
ys,xs=np.where(DOOR>0); DB=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
DSPR=P[DB[1]:DB[3],DB[0]:DB[2]].copy()
# the doorway behind: warm dark (the parlour's light leaks round the jamb)
_dw=np.zeros_like(P); _g=np.clip((yy-388)/120,0,1)[...,None]
DOORWAY=np.array([30,16,10],np.float32)*(1-_g)+np.array([70,34,18],np.float32)*_g
DOORWAY=DOORWAY+np.array([90,50,20],np.float32)*np.exp(-((xx-366)/7)**2)[...,None]*0.6
def door(img,th):
    """th degrees of turn; 0 = shut as painted."""
    c=np.cos(np.radians(th)); s=np.sin(np.radians(th))
    if abs(c)>0.999 and c>0: return img
    D=cv2.GaussianBlur(DOOR,(0,0),0.7)[...,None]
    out=img*(1-D)+DOORWAY*D
    w=DB[2]-DB[0]; h=DB[3]-DB[1]
    sw=max(abs(c),0.04)
    spr=DSPR if c>0 else DSPR[:,::-1]*0.62
    a=DOOR[DB[1]:DB[3],DB[0]:DB[2]]
    nw=max(int(round(w*sw)),2)
    sp=cv2.resize(spr,(nw,h)); al=cv2.resize(a,(nw,h))
    x0=int(round(DC-nw/2))
    sh=0.80+0.20*abs(c)
    # the near edge a little taller: each column stretched about the door's middle height
    pers=0.07*abs(s)
    cols=np.linspace(-1,1,nw)*np.sign(s)*(1 if c>0 else -1)
    lay=np.zeros_like(out[DB[1]-8:DB[3]+8,x0:x0+nw]); la=np.zeros(lay.shape[:2],np.float32)
    hh=lay.shape[0]; my=(DB[3]-DB[1])/2+8
    for j in range(nw):
        k=1+pers*cols[j]; ys=(np.arange(hh)-my)/k+my-8
        ok=(ys>=0)&(ys<h-1); yi=np.clip(ys.astype(int),0,h-2)
        lay[ok,j]=sp[yi[ok],j]; la[ok,j]=al[yi[ok],j]
    seg=out[DB[1]-8:DB[3]+8,x0:x0+nw]
    out[DB[1]-8:DB[3]+8,x0:x0+nw]=seg*(1-la[...,None])+lay*sh*la[...,None]
    # the leaf's thickness: a gilt edge beside the face, as wide as the turn shows it (6 px of oak and brass)
    ew=int(round(7*abs(s)))
    if ew>=1:
        ex=x0+nw if (s>0)==(c>0) else x0-ew
        ex=int(np.clip(ex,0,W-ew))
        edge=np.array([120,78,34],np.float32)*(0.75+0.5*np.linspace(0,1,ew))[None,:,None]
        m=DOOR[DB[1]:DB[3],int(DC)][:,None]
        out[DB[1]:DB[3],ex:ex+ew]=out[DB[1]:DB[3],ex:ex+ew]*(1-m[...,None])+edge*m[...,None]
    return out

# ---------------- title: COLD CALL, one layer, gilt on the table front
TX,TY=540,1598
def title_layer(size=78):
    ink=Image.new("L",(W,H),0); d=ImageDraw.Draw(ink)
    f1=PT.font(size,"Black"); tr=0.08; t="COLD CALL"
    w=sum(d.textlength(ch,font=f1)*(1+tr) if ch!=" " else d.textlength("n",font=f1)*0.7 for ch in t)-d.textlength(t[-1],font=f1)*tr
    PT.tracked(d,(TX-w/2,TY),t,f1,255,tr)
    I=np.asarray(ink,np.float32)/255
    r=np.random.default_rng(21); low=cv2.GaussianBlur(r.uniform(0,1,(H,W)).astype(np.float32),(0,0),9); low=(low-low.min())/(low.max()-low.min())
    fine=cv2.GaussianBlur(r.uniform(0,1,(H,W)).astype(np.float32),(0,0),1.3); fine=(fine-fine.min())/(fine.max()-fine.min())
    edge=cv2.GaussianBlur(I,(0,0),1.6); a=np.clip(cv2.GaussianBlur(I,(0,0),0.5)*1.05-0.55*np.clip(fine-0.62,0,1)*(1.25-edge),0,1)
    sh=lambda dx,dy,s_: cv2.GaussianBlur(np.roll(np.roll(I,dy,0),dx,1),(0,0),s_)
    col=np.array([222,192,132],np.float32)[None,None,:]*(0.94+0.12*low[...,None])
    under=[(sh(3,3,1.3)*0.9,np.array([22,10,6],np.float32)),(sh(-1,-1,0.6)*0.55,np.array([244,226,186],np.float32))]
    ys,xs=np.where(I>0.1); blk=np.zeros((H,W),np.float32); blk[ys.min()-14:ys.max()+16,xs.min()-30:xs.max()+30]=1
    dark=cv2.GaussianBlur(blk,(0,0),22)[...,None]*0.45
    return a[...,None],col,under,dark,(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max()))
TA,TC,TU,TD,TBOX=title_layer(92)
PBOX=(680,1551,848,1576)            # the maker's plate on the steps' bottom box
rng=np.random.default_rng(7); GR=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32)*0,(0,0),0.7)
def finish(img):
    img=PT.maker_plate(img,box=PBOX,text="PROMPTANATOMY.APP",fit=True)
    o=img*(1-TD)
    for m,cc in TU: o=o*(1-m[...,None])+cc*m[...,None]
    o=o*(1-TA)+TC*TA
    return np.clip(o,0,255)
