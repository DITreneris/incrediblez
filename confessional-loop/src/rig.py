"""FULL DISCLOSURE rig: every moving part posed from numbers, in master space (1080x1920, frame 05).
pose(...) -> float RGB image. Parts: lattice (slides right behind the iron ring), brain (E3, scales from its seat),
pointer hand (tips about its cuff) + rod (pushed up by the bladder), crank + fist (turn about the hub screw),
tap arms (turn about the hub), bladder (warped about its centre; glow), stream into the bowl."""
import cv2, numpy as np, os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..')
Z=np.load(os.path.join(ROOT,'build/stageA.npz'))
PL=Z['PL'].astype(np.float32); UNDER=Z['UNDER'].astype(np.float32); CELL=Z['CELL'].astype(np.float32)
BR,LAT,RING,HAND,ROD,CRANK,TAP,CELLR=(Z[k].astype(np.float32) for k in ('BR','LAT','RING','HAND','ROD','CRANK','TAP','CELLR'))
H,W=PL.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def rect(x0,y0,x1,y1): m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1; return m
def soft(m,s): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
def disc(c,r): return (((xx-c[0])**2+(yy-c[1])**2)<=r*r).astype(np.float32)
def over(b,c,a): return b*(1-a[...,None])+c*a[...,None]
def R(c,deg,s=1.0): return cv2.getRotationMatrix2D((float(c[0]),float(c[1])),deg,s)
def warp(im,M,inter=cv2.INTER_CUBIC): return cv2.warpAffine(im,M,(W,H),flags=inter,borderMode=cv2.BORDER_CONSTANT)
# the spout is cut short (grill 3): its mouth ends at y 1518, the bowl's back and the wall behind are rebuilt from 44 px to the left
def _short_spout(im):
    im=im.copy(); m=soft(rect(384,1519,448,1574),1.5)[...,None]
    src=np.roll(im,66,1)
    im=im*(1-m)+src*m
    mouth=np.exp(-(((xx-412)/11.0)**2+((yy-1518)/3.2)**2))[...,None]
    return im*(1-0.75*np.clip(mouth*1.6,0,1))+np.array([150,112,50],np.float32)*np.clip(np.exp(-(((xx-412)/13.0)**2+((yy-1515)/1.6)**2))[...,None],0,1)*0.5
PL=_short_spout(PL); UNDER=_short_spout(UNDER)
INN=rect(430,170,660,350); BRACK=np.maximum.reduce([rect(452,500,522,532),rect(452,640,522,672),rect(452,812,522,846)])
A=lambda m: soft(m,0.9)
SLAT,SBR,SHAND,SROD,SCRANK,STAP,SRING=A(LAT),A(BR),A(HAND),A(ROD),A(CRANK),A(TAP),A(RING)
HP=(494.,447.); BP=(560.,366.); PIV=(622.,1180.); TAPC=(412.,1441.)
# bladder: body mask from colour, its warp weight (1 inside, 0 at the brackets, the crank collar, the neck's brass)
Lm=PL.mean(2)
BLAD=((PL[...,0]>135)&(PL[...,0]-PL[...,2]>70)).astype(np.uint8)*rect(150,925,650,1345).astype(np.uint8)
cs,_=cv2.findContours(cv2.morphologyEx(BLAD,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
BLAD=np.zeros((H,W),np.uint8); cv2.drawContours(BLAD,[max(cs,key=cv2.contourArea)],-1,1,-1); BLAD=BLAD.astype(np.float32)
BC=(392.,1150.)
WB=soft(cv2.dilate(BLAD.astype(np.uint8),np.ones((41,41),np.uint8)),28)
for c,r in (((150,1045),34),((640,1045),34),((580,1140),45),((392,1380),42)): WB*=1-soft(disc(c,r),14)
WB*=np.clip((1365-yy)/40,0,1)                                                     # the neck meets the brass: fixed
GLOW=soft(BLAD,25)*np.exp(-(((xx-470)/190)**2+((yy-1160)/150)**2))
BTOP,BBOT=952.0,1318.0
BLS=soft(cv2.erode(BLAD.astype(np.uint8),np.ones((7,7),np.uint8)),3)
def liquid(img,fill,slosh,rip,t):
    """amber below a surface line, clearer glass above; the line tilts (slosh) and ripples (rip)"""
    ys=BBOT-(BBOT-BTOP)*fill+slosh*(xx-BC[0])/240.0+rip*np.sin(xx*0.09+t*40)*np.exp(-((xx-BC[0])/230)**2)
    below=1/(1+np.exp(np.clip(-(yy-ys)/2.5,-40,40))); m=BLS
    img=img*(1+(m*below)[...,None]*np.array([0.06,-0.10,-0.42],np.float32))            # deeper amber where it is full
    up=(m*(1-below))[...,None]; g=img.mean(2,keepdims=True)
    img=img*(1-up)+(img*0.68+g*0.32)*np.array([0.93,0.94,0.97],np.float32)*up           # emptier glass: paler, cooler
    men=m*np.exp(-((yy-ys)/2.2)**2); far=m*np.exp(-((yy-(ys-7))/3.5)**2)*0.35           # the surface: a bright line, its far edge
    return img+(men+far)[...,None]*np.array([95,70,30],np.float32)
def bladder(img,b,glow):
    """b>0 swollen, b<0 squeezed (fraction of size). Sampling p + b*(p-c)*w shrinks for b>0, so negate."""
    mx=(xx+(-b)*(xx-BC[0])*WB).astype(np.float32); my=(yy+(-b)*(yy-BC[1])*WB*1.15).astype(np.float32)
    img=cv2.remap(img,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    g=cv2.remap(GLOW,mx,my,cv2.INTER_LINEAR)
    return img*(1+glow*g[...,None]*np.array([0.55,0.30,0.02],np.float32))+glow*g[...,None]*np.array([30,12,0],np.float32)
def shadow(img,a,dx,dy,s,k):
    sh=soft(np.roll(np.roll(a,dy,0),dx,1),s); return img*(1-k*sh[...,None])
BWL=(((xx-425)/205)**2+((yy-1553)/22)**2<1).astype(np.float32)*(yy<1571-22*((xx-425)/215)**2).astype(np.float32)
BWL=soft(BWL,1.2)
def bowl(img,lvl,t,flow):
    if lvl<=0.005: return img
    cy=1565-9*lvl; a_=165+38*lvl; b_=5+11*lvl
    e=((xx-425)/a_)**2+((yy-cy)/b_)**2
    m=BWL*np.clip((1-e)*6,0,1)*min(lvl*8,1)
    col=np.array([196,118,30],np.float32)*(0.80+0.20*np.clip(1-e,0,1))[...,None]
    img=over(img,col,m*0.92)
    rp=np.sin(np.sqrt(((xx-412)/3.2)**2+((yy-cy)*3.0)**2)*0.9-t*90)*np.exp(-np.abs(xx-412)/90)*flow    # rings from where it lands
    img=img+(m*(0.5+0.5*rp)*0.30)[...,None]*np.array([50,36,12],np.float32)
    hl=m*np.exp(-((yy-(cy-b_*0.55))/1.8)**2)*0.5; img=img+hl[...,None]*np.array([55,44,24],np.float32)
    up=np.exp(-(((xx-425)/260)**2+((yy-1500)/90)**2))*lvl                              # its light on the tap and the wall above
    return img*(1+0.22*up[...,None])+up[...,None]*np.array([16,7,0],np.float32)
DHX=996.0; DY=np.clip((yy-712)/14,0,1)*np.clip((1446-yy)/14,0,1)
def door(img,k):
    """k>=1: the door swings a little further open; it only ever covers more wall"""
    if k<=1.0005: return img
    inside=((xx>DHX-140*k)&(xx<=DHX)).astype(np.float32)*DY
    mx=(xx*(1-inside)+(DHX-(DHX-xx)/k)*inside).astype(np.float32)
    return cv2.remap(img,mx,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def stream(img,flow,t=0.0,lvl=0.0,drops=()):
    ysurf=int(1566-9*lvl)
    for (yd,rd) in drops:                                                             # single last drops falling from the mouth
        if yd<ysurf: cv2.circle(img,(412,int(yd)),int(rd),(238,170,60),-1,cv2.LINE_AA); cv2.circle(img,(411,int(yd)-1),1,(255,235,190),-1,cv2.LINE_AA)
    if flow<=0.01: return img
    lay=np.zeros((H,W),np.float32); x0=412; w=6.0+9.0*flow
    for y in range(1520,ysurf):
        k_=(y-1520)/45.0; wob=(0.6+1.6*k_)*np.sin(y*0.5+t*2.3*N_); ww=w*(1-0.25*k_)
        cv2.line(lay,(int(round(x0+wob-ww/2)),y),(int(round(x0+wob+ww/2)),y),1.0,1)
    lay=soft(lay,0.9)*min(flow*1.6,1)
    col=np.array([238,166,48],np.float32); img=over(img,img*0.25+col*0.85,lay*0.92)
    hl=soft(np.roll(lay,-2,1)*(np.sin(yy*0.8+t*N_*1.3)>0.3),0.7); img=img+hl[...,None]*np.array([70,60,40],np.float32)
    bowl_=np.exp(-(((xx-412)/95)**2+((yy-1550)/16)**2))*flow; rim=np.exp(-(((xx-412)/170)**2+((yy-1575)/55)**2))*flow
    img=img*(1+0.45*bowl_[...,None]+0.30*rim[...,None])+bowl_[...,None]*np.array([40,18,0],np.float32)+rim[...,None]*np.array([20,9,0],np.float32)
    # the splash crown: drops thrown up and out from where it lands; ballistic, seeded per frame
    f=int(round(t*N_)); 
    for age in range(0,7):
        rr=np.random.default_rng(1000+(f-age)%N_)
        for k_ in range(int(7*flow)):
            a_=rr.uniform(-2.5,-0.64); v=rr.uniform(5,11)*(0.6+0.6*flow); s_=rr.integers(2,4)
            px=412+np.cos(a_)*v*age*1.5; py=ysurf+np.sin(a_)*v*age+0.9*age*age
            if py<ysurf+2 and age>0: cv2.circle(img,(int(px),int(py)),int(s_),(246,186,84),-1,cv2.LINE_AA)
    return img
N_=225
def pose(drops=(),lat=0.0,brain=1.0,bdx=0.0,bdy=0.0,hand=0.0,rod=0.0,crank=0.0,tap=0.0,blad=0.0,glow=0.0,flow=0.0,t=0.0,fill=None,slosh=0.0,rip=0.0,bowl_l=0.0,flush=0.0,door_k=1.0):
    img=UNDER.copy()
    # ---- the cell: brain from E3 on its seat, then the lattice, then the iron ring and the wood
    Mb=R(BP,0,brain); Mb[:,2]+=(bdx,bdy)
    ab=warp(SBR,Mb,cv2.INTER_LINEAR)*CELLR; bc=warp(CELL,Mb)
    if flush>0: bc=bc*(1+flush*np.array([0.10,-0.17,-0.20],np.float32))                  # flushed: blood in it
    if flush<0: g_=bc.mean(2,keepdims=True); bc=(bc*(1+0.22*flush)+g_*(-0.22*flush))*(1-0.05*flush)   # relief: pale
    img=over(img,bc,ab)
    Ml=np.float32([[1,0,lat],[0,1,0]]); al=warp(SLAT,Ml,cv2.INTER_LINEAR)*INN
    img=shadow(img,al*CELLR,3,4,2.5,0.45)
    img=over(img,warp(PL,Ml),al)
    img=over(img,PL,SRING)
    # ---- the bladder (and the tubes and wall around it, stretched a little)
    if fill is not None: img=liquid(img,fill,slosh,rip,t)
    img=bladder(img,blad,glow)
    img=door(img,door_k)
    # ---- rod pushed up, the brackets over it, the hand on its cuff
    Mr=np.float32([[1,0,0],[0,1,-rod]]); ar=warp(SROD,Mr,cv2.INTER_LINEAR); img=over(img,warp(PL,Mr),ar)
    img=over(img,PL,soft(BRACK,0.8)*0+BRACK*(ar>0.01)+0)            # brackets in front of the rod
    Mh=R(HP,hand); Mh[1,2]-=rod*0.5; ah=warp(SHAND,Mh,cv2.INTER_LINEAR)
    img=shadow(img,ah,-3,7,3,0.40); img=over(img,warp(PL,Mh),ah)
    # ---- tap arms, stream
    Mt=R(TAPC,tap); at=warp(STAP,Mt,cv2.INTER_LINEAR); img=shadow(img,at,-2,6,2.5,0.35); img=over(img,warp(PL,Mt),at)
    HUB=soft(disc(TAPC,23),1.0); img=over(img,PL,HUB)                   # the knob in front of its arms
    img=bowl(img,bowl_l,t,flow)
    img=stream(img,flow,t,bowl_l,drops)
    # ---- crank and fist
    Mc=R(PIV,crank); ac=warp(SCRANK,Mc,cv2.INTER_LINEAR); img=shadow(img,ac,-12,16,7,0.42); img=over(img,warp(PL,Mc),ac)
    return np.clip(img,0,255)
