"""SWEET TOOTH: the parts as functions (spoon, thread, lever, crystal), the title layer, the maker's plate, the finish.
Imported by the stills and the frames.  All coordinates are master pixels (1080 x 1920)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
import sys; sys.path.insert(0,HERE)
import plate_title_lib as PT
os.chdir(ROOT)
A=dict(np.load('build/stageA.npz'))
PL=A['PL']; UNDER=A['UNDER']; H,W=PL.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
HINGE=A['HINGE']; BOWLC=A['BOWLC']; ARM_EYE=A['ARM_EYE']; PUL1=A['PUL1']; PUL2=A['PUL2']; LEV_RING=A['LEV_RING']
def soft(m,s): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
def rect(x0,y0,x1,y1): m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1; return m
def over(b,c,a): return b*(1-a[...,None])+c*a[...,None]
def R(c,deg): return cv2.getRotationMatrix2D((float(c[0]),float(c[1])),deg,1.0)
def warp(im,M,inter=cv2.INTER_CUBIC): return cv2.warpAffine(im,M,(W,H),flags=inter,borderMode=cv2.BORDER_CONSTANT)
lum=lambda im: im@np.array([0.3,0.59,0.11],np.float32)
def tone(src,ref,m):
    ring=(cv2.dilate(m.astype(np.uint8),np.ones((41,41),np.uint8))-cv2.dilate(m.astype(np.uint8),np.ones((9,9),np.uint8)))>0
    a,b=src[ring],ref[ring]; return (src-a.mean(0))*(b.std(0)/(a.std(0)+1e-3))+b.mean(0)

# ---------------- the spoon: full (with the crystal) and empty
SPOON=A['SPOON']; CRYS=A['CRYS']
_bowl=np.zeros((H,W),np.uint8); cv2.ellipse(_bowl,(int(BOWLC[0]),int(BOWLC[1])+6),(64,26),-8,0,360,1,-1)
CRYS_OUT=CRYS*(1-_bowl)                                  # the part of the crystal above the bowl's rim
SP_FULL=PL.copy(); A_FULL=soft(SPOON,0.8)
_inp=cv2.inpaint(np.clip(PL,0,255).astype(np.uint8),cv2.dilate(CRYS.astype(np.uint8),np.ones((5,5),np.uint8)),7,cv2.INPAINT_TELEA).astype(np.float32)
# the empty bowl comes from edit C's empty spoon (same angle, same size, 32 px lower): its silver pixels, shifted up
_EC=cv2.cvtColor(cv2.imread('edits/curl_C_reg.png'),cv2.COLOR_BGR2RGB).astype(np.float32)
_CPOLY=[(572,1022),(583,1000),(623,988),(680,986),(707,985),(712,1000),(697,1017),(667,1035),(623,1040),(583,1032)]   # edit C's bowl, traced
_cb=np.zeros((H,W),np.uint8); cv2.fillPoly(_cb,[np.int32(_CPOLY)],1); _cbm=_cb.astype(np.float32)
_Ms=np.float32([[1,0,2],[0,1,-32]])
_cbS=warp(_EC,_Ms); _cbA=soft(warp(_cbm,_Ms,cv2.INTER_LINEAR),1.0)
SP_EMPTY=over(PL,_cbS,_cbA)
A_EMPTY=soft(np.maximum(SPOON*(1-cv2.dilate(CRYS.astype(np.uint8),np.ones((5,5),np.uint8))),_cbA),0.8)
def spoon(img,ang,full=True,front=None):
    """the spoon turned by ang degrees about its hinge (+ = the bowl goes down); front: alpha drawn over it (the bowl's rim)"""
    M=R(HINGE,ang); s=warp(SP_FULL if full else SP_EMPTY,M); a=warp(A_FULL if full else A_EMPTY,M,cv2.INTER_LINEAR)
    sh=soft(warp(SPOON,M,cv2.INTER_LINEAR),5); sh=np.roll(np.roll(sh,10,0),-4,1)*0.35   # its shadow on the wall
    near=float(np.clip((ang-1.5)/4.0,0,1))                    # close to the tongue: a softer, wider contact shadow on it
    sh2=soft(warp(SPOON,M,cv2.INTER_LINEAR),9); sh2=np.roll(np.roll(sh2,16,0),-6,1)*0.30*near*TONGUE
    img=img*(1-sh[...,None])*(1-sh2[...,None])
    if front is not None: a=a*(1-front)
    return over(img,s,a)
def spoon_bowl_at(ang):
    M=R(HINGE,ang); return M@np.array([BOWLC[0],BOWLC[1],1.0])

# ---------------- the plate's lever (it lifts when the tongue's weight leaves the plate) and the thread
LEV=((PL[...,0]>110)&(PL[...,0]-PL[...,2]>40)).astype(np.float32)*rect(214,1168,352,1226)
LEV=cv2.morphologyEx(LEV.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)).astype(np.float32)
LEV_PIV=np.array([395.,1232.])                           # the hinge under the tongue's left edge (plate edit 3)
def lever(img,ang):
    """ang > 0 lifts the ring end, degrees about the hinge. Drawn before the tongue (the tongue lies on it)."""
    if abs(ang)<0.05: return img,LEV_RING.copy()
    full=np.maximum(LEV,LEV3); spr=over(EP3_T,PL,LEV*(xx<345))                  # picture 1 where it shows, edit 3 under the tongue
    img=over(img,PLATE_CLEAN,soft(cv2.dilate(full.astype(np.uint8),np.ones((11,11),np.uint8)),1.5))
    M=R(LEV_PIV,-ang); img=over(img,warp(spr,M),warp(soft(full,0.8),M,cv2.INTER_LINEAR))
    return img,M@np.array([LEV_RING[0],LEV_RING[1],1.0])
def _bez(p0,p1,p2,n=40):
    t=np.linspace(0,1,n)[:,None]; return (1-t)**2*p0+2*(1-t)*t*p1+t*t*p2
def thread_eye(img,eye,ring,slack=0,pulse=None): return thread(img,ring,slack,eye,pulse)
def thread(img,ring,slack,eye=None,pulse=None):
    """the red cord: arm eye -> over the top pulley -> down past the lower pulley -> the lever's ring.
    slack in px: the last run bows out to the left as the ring rises (the cord has length to spare)"""
    r1=22.0; r2=20.0
    e=ARM_EYE if eye is None else np.array(eye)
    pts=[e,PUL1+[ 6,-r1+2]]
    a=np.linspace(-np.pi/2-0.25,-np.pi,8); pts+= [PUL1+[r1*np.cos(t),r1*np.sin(t)] for t in a]     # over the top pulley's left side
    seg=[PUL1+[-r1,0],PUL2+[-r2+1,-4]]
    p0=PUL2+[-r2+3,8]; p2=np.array(ring); mid=(p0+p2)/2+[-1.1*slack,0.15*slack]
    last=_bez(p0,mid,p2)
    path=np.vstack([np.array(pts),np.array(seg),last])
    lay=np.zeros((H,W),np.float32); hl=np.zeros((H,W),np.float32); dk=np.zeros((H,W),np.float32)
    P=np.int32(np.round(path*4))
    cv2.polylines(lay,[P],False,1.0,6,cv2.LINE_AA,shift=2)
    cv2.polylines(dk,[np.int32(np.round((path+[2,3])*4))],False,1.0,6,cv2.LINE_AA,shift=2)
    # the twist: short light ticks along the cord
    L=np.cumsum(np.r_[0,np.hypot(*np.diff(path,axis=0).T)])
    for s in np.arange(4,L[-1],7.0):
        i=np.searchsorted(L,s); i=min(max(i,1),len(path)-1); p=path[i]; d=path[i]-path[i-1]; d=d/(np.hypot(*d)+1e-6); n=np.array([-d[1],d[0]])
        q0=p+n*2.2-d*1.6; q1=p-n*2.2+d*1.6; cv2.line(hl,tuple(np.int32(q0*4)),tuple(np.int32(q1*4)),0.9,1,cv2.LINE_AA,shift=2)
    lay=soft(lay,0.6); hl=soft(hl,0.5)*lay; dk=soft(dk,2.0)*(1-lay)
    img=img*(1-0.35*dk[...,None])
    img=over(img,np.array([128,22,20],np.float32)+0*img,lay)
    img=img+hl[...,None]*np.array([95,40,32],np.float32)
    if pulse is not None and 0<=pulse<=1:                       # the signal: a warm bead running up the cord, ring -> eye
        s_=(1-pulse)*L[-1]; i=min(max(np.searchsorted(L,s_),1),len(path)-1); p=path[i]
        g=np.exp(-((xx-p[0])**2+(yy-p[1])**2)/(2*9.0**2)); g2=np.exp(-((xx-p[0])**2+(yy-p[1])**2)/(2*26.0**2))
        img=img+(g*1.0*lay+g2*0.35)[...,None]*np.array([255,190,110],np.float32)
    return img

# ---------------- the sugar bowl (edit 4, only the bowl)
E4=A['E4']; BOWL_A=A['BOWL_A']; SHB=A['SHB']
E4T=tone(E4,PL,BOWL_A>0.5)*0.5+E4*0.5
def bowl(img): return over(img*(1-0.25*SHB[...,None]),E4T,BOWL_A)

# ---------------- title SWEET / TOOTH: one layer, the same pixels on every frame, on the dark wall right of the crown
TX,TY=823,500                  # between the hanging crown (to x 637) and the gilt column (from x ~1000)
def title_layer(k=1.0):
    ink=Image.new("L",(W,H),0); d=ImageDraw.Draw(ink)
    f1=PT.font(int(round(74*k)),"Black")
    def width(t,f,tr): return sum(d.textlength(ch,font=f)*(1+tr) for ch in t)-d.textlength(t[-1],font=f)*tr
    w1=width("SWEET",f1,0.06); w2=width("TOOTH",f1,0.06)
    PT.tracked(d,(TX-w1/2,TY),"SWEET",f1,255,0.06); PT.tracked(d,(TX-w2/2,TY+86*k),"TOOTH",f1,255,0.06)
    I=np.asarray(ink,np.float32)/255
    r=np.random.default_rng(21); low=cv2.GaussianBlur(r.uniform(0,1,(H,W)).astype(np.float32),(0,0),9); low=(low-low.min())/(low.max()-low.min())
    fine=cv2.GaussianBlur(r.uniform(0,1,(H,W)).astype(np.float32),(0,0),1.3); fine=(fine-fine.min())/(fine.max()-fine.min())
    edge=cv2.GaussianBlur(I,(0,0),1.6); a=np.clip(cv2.GaussianBlur(I,(0,0),0.5)*1.05-0.55*np.clip(fine-0.62,0,1)*(1.25-edge),0,1)
    sh=lambda dx,dy,s_: cv2.GaussianBlur(np.roll(np.roll(I,dy,0),dx,1),(0,0),s_)
    col=np.array([216,190,138],np.float32)[None,None,:]*(0.94+0.12*low[...,None])
    under=[(sh(3,3,1.3)*0.85,np.array([28,18,9],np.float32)),(sh(-1,-1,0.6)*0.55,np.array([240,224,184],np.float32))]
    ys,xs=np.where(I>0.1); blk=np.zeros((H,W),np.float32); blk[ys.min()-20:ys.max()+22,xs.min()-26:xs.max()+26]=1
    dark=cv2.GaussianBlur(blk,(0,0),30)[...,None]*0.36
    return a[...,None],col,under,dark,(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max()))
TA,TC,TU,TD,TBOX=title_layer()
# ---------------- maker's plate on the shelf front, under the tongue's tip
PBOX=(438,1395,642,1419)
rng=np.random.default_rng(7); GR=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32)*18,(0,0),0.7)
def finish(img):
    img=PT.maker_plate(img,box=PBOX,text="PROMPTANATOMY.APP")
    im=Image.fromarray(np.clip(img,0,255).astype(np.uint8)); o=np.asarray(im.filter(ImageFilter.UnsharpMask(1.0,60,2)),np.float32)
    o=o*(1-TD)
    for m,cc in TU: o=o*(1-m[...,None])+cc*m[...,None]
    o=o*(1-TA)+TC*TA+GR[...,None]*0.30
    return np.clip(o,0,255).astype(np.uint8)

# =====================================================================================================
# v2 parts (2 Dec, after the review): crown in front/back layers around picture 1's brain, the arm tips and the
# rod slides through its sleeve, a separate crystal, the tongue deformed (one tongue, root fixed), the spring
# =====================================================================================================
CROWN=A['CROWN']; ROD_X=566
_wallish=((lum(PL)<52)&((PL.max(2)-PL.min(2))<40)).astype(np.float32)
CROWN=CROWN*(1-cv2.morphologyEx(_wallish.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))*((yy<522)|(yy>557)))   # not in the jewelled band: its dark gem is not wall
# ---- brain (picture 1)
_br=((PL[...,0]>150)&(PL[...,0]-PL[...,2]>35)).astype(np.uint8)*rect(400,600,645,752).astype(np.uint8)
_br=cv2.morphologyEx(_br,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); _n,_lb,_st,_=cv2.connectedComponentsWithStats(_br)
BRAIN=(_lb==1+int(np.argmax(_st[1:,4]))).astype(np.float32)
_cs,_=cv2.findContours(BRAIN.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); BRAIN=np.zeros((H,W),np.float32); cv2.drawContours(BRAIN,_cs,-1,1,-1)
BRAIN_A=soft(BRAIN,1.0)
BRAIN_PIV=np.array([526.,752.])                          # the brain sits in its collar: it swells from there
def brain(img,swell,glow):
    """picture 1's brain, swollen about its seat (swell 0..1) and warmed (glow 0..1)"""
    s=1+0.045*swell; M=np.float32([[s,0,BRAIN_PIV[0]*(1-s)],[0,1+0.07*swell,BRAIN_PIV[1]*(1-(1+0.07*swell))]])
    b=warp(PL,M); a=warp(BRAIN_A,M,cv2.INTER_LINEAR)*(yy<752)
    b=b*(1+a[...,None]*np.array([0.16,0.07,-0.06],np.float32)*glow)
    img=over(img,b,a)
    halo=soft(a,24)*glow*0.20*(1-a)
    return img+halo[...,None]*np.array([255,196,110],np.float32)
# ---- crown layers: the inside of the band (seen through the opening) goes behind the brain, the rest in front
# the band as an ellipse: its front is the 22 px above the lower arc; inside the ellipse above that is the back
_ecx,_ecy,_ea,_eb=529.0,572.0,101.0,18.0
_q=np.clip(1-((xx-_ecx)/_ea)**2,0,1); _ylow=_ecy+_eb*np.sqrt(_q)
_inside=(((xx-_ecx)/_ea)**2+((yy-_ecy)/_eb)**2)<=1.0
# the crown hangs above eye level: the ring under the jewelled band is the inside of the band's back, seen from below
CROWN_BACK=CROWN*(yy>557+7*np.sqrt(_q)).astype(np.float32); CROWN_FRONT=CROWN*(1-CROWN_BACK)
# ---- the arm tips about its pivot; the sleeve rides on its right end; the inner rod slides down through it
_arm=((PL[...,0]>100)&(PL[...,0]-PL[...,2]>40)).astype(np.uint8)*rect(283,335,603,392).astype(np.uint8)
ARM=np.maximum(cv2.morphologyEx(_arm,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)).astype(np.float32),rect(ROD_X-5,376,ROD_X+6,404))
ARM_PIV=A['ARM_PIV']
_am=cv2.dilate(ARM.astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32)
_keep=1-cv2.dilate(_am.astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32)
_Bw=cv2.GaussianBlur(UNDER*_keep[...,None],(0,0),25)/(cv2.GaussianBlur(_keep,(0,0),25)[...,None]+1e-3)
_src=cv2.remap(UNDER,xx,(yy+60).astype(np.float32),cv2.INTER_LINEAR); _Bs=cv2.GaussianBlur(_src,(0,0),25)
_arm_inp=UNDER*(1-_am[...,None])+(_src*(_Bw+4)/(_Bs+4))*_am[...,None]
def arm_and_crown(img,tilt,drop,swell,glow,shiver=0.0):
    """tilt: degrees, + lowers the rod end (raises the thread's eye). drop: px the crown has come down in all.
    Returns the image and the thread's eye position."""
    m=cv2.dilate(ARM.astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32)
    img=over(img,_arm_inp,soft(m,1.2))
    M=R(ARM_PIV,-tilt)
    eye=M@np.array([ARM_EYE[0],ARM_EYE[1],1.0]); top=M@np.array([ROD_X,404.0,1.0])       # the sleeve's lower end
    # the inner rod: from the sleeve down to the crown
    cy0=470.0+drop                                                                       # where the rod meets the crown
    strip=PL[404:470,ROD_X-5:ROD_X+6]; L=int(round(cy0-top[1]))
    if L>2:
        rod=cv2.resize(strip,(strip.shape[1],L),interpolation=cv2.INTER_LINEAR)
        x0=int(round(top[0]))-5; y0=int(round(top[1])); c=img.copy(); c[y0:y0+L,x0:x0+11]=rod
        mm=np.zeros((H,W),np.float32); mm[y0:y0+L,x0:x0+11]=1; img=over(img,c,soft(mm,0.6))
    T=np.float32([[1,0,top[0]-ROD_X+shiver],[0,1,drop]])
    img=over(img,warp(PL,T),warp(soft(CROWN_BACK,0.8),T,cv2.INTER_LINEAR))
    img=brain(img,swell,glow)                                                            # the brain over the band's inside
    img=over(img,warp(PL,T),warp(soft(CROWN_FRONT,0.8),T,cv2.INTER_LINEAR))
    img=over(img,warp(PL,M),warp(soft(ARM,0.8),M,cv2.INTER_LINEAR))                       # the arm and its sleeve
    return img,eye
# ---- the crystal: its own sprite, from picture 1's spoon
_CPTS=[(642,934),(655,940),(662,948),(668,958),(672,968),(675,978),(672,985),(650,987),(625,987),(615,983),(612,972),(618,960),(625,950),(632,942)]
_cz=np.zeros((H,W),np.uint8); cv2.fillPoly(_cz,[np.int32(_CPTS)],1); CRYS_SPR=_cz.astype(np.float32)   # traced: brightness took spoon glints and lost the darker facets
CRYS_A=soft(CRYS_SPR,0.7); _cy,_cx=np.where(CRYS_SPR>0); CRYS_C=np.array([_cx.mean(),_cy.mean()])
# the crystal's own pixels: the tongue-red reflections in it are replaced by its median white
_CR=PL.copy(); _sat=(PL.max(2)-PL.min(2)); _bad=(((PL[...,0]-PL[...,2])>55)&(CRYS_SPR>0)).astype(np.uint8); _bad=cv2.dilate(_bad,np.ones((3,3),np.uint8))
_CR=over(PL,cv2.inpaint(np.clip(PL,0,255).astype(np.uint8),_bad,3,cv2.INPAINT_TELEA).astype(np.float32),CRYS_SPR)
def crystal(img,pos,scale=1.0,rot=0.0,alpha=1.0,glint=0.0):
    M=cv2.getRotationMatrix2D((float(CRYS_C[0]),float(CRYS_C[1])),rot,scale); M[:,2]+=np.array(pos)-CRYS_C
    c=warp(_CR,M); a=warp(CRYS_A,M,cv2.INTER_LINEAR)*alpha
    g=lum(c)[...,None]; c=(c*0.7+g*0.3)*1.06+glint*40                                       # nearly white: the spoon's tongue-pink reflection out
    sh=np.roll(np.roll(soft(a,3),6,0),3,1)*0.35*alpha; img=img*(1-sh[...,None])
    return over(img,c,a)
# ---- the tongue: picture 1's tongue deformed; the root stays, the tip lifts and curls back, the sides scoop in
_pk=((PL[...,0]>120)&(PL[...,0]-PL[...,2]>45)&(PL[...,1]<150)).astype(np.uint8)*rect(320,1000,800,1400).astype(np.uint8)
_pk=cv2.morphologyEx(cv2.morphologyEx(_pk,cv2.MORPH_OPEN,np.ones((15,15),np.uint8)),cv2.MORPH_CLOSE,np.ones((21,21),np.uint8))
_n,_lb,_st,_=cv2.connectedComponentsWithStats(_pk); TONGUE=(_lb==1+int(np.argmax(_st[1:,4]))).astype(np.float32)
_cs,_=cv2.findContours(TONGUE.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); TONGUE=np.zeros((H,W),np.float32); cv2.drawContours(TONGUE,_cs,-1,1,-1)
T_ROOT=1040.0; T_TIP=1372.0; T_CX=512.0
# what lies under the tongue's lower half: plate and shelf, rebuilt (inpaint + the plate's own engraving)
_tz=cv2.dilate(TONGUE.astype(np.uint8),np.ones((9,9),np.uint8))*(yy>1150).astype(np.uint8)
# the plate under the tongue: plate edit 3 (picture 1 with the tongue removed), registered, tone-matched
EP3=cv2.cvtColor(cv2.imread('edits/plate_3_reg.png'),cv2.COLOR_BGR2RGB).astype(np.float32)
LEV3=((EP3[...,0]>105)&(EP3[...,0]-EP3[...,2]>38)).astype(np.uint8)*rect(214,1166,428,1252).astype(np.uint8)
LEV3=cv2.morphologyEx(cv2.morphologyEx(LEV3,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)).astype(np.float32)
_ep3c=cv2.inpaint(np.clip(EP3,0,255).astype(np.uint8),cv2.dilate(LEV3.astype(np.uint8),np.ones((11,11),np.uint8)),9,cv2.INPAINT_TELEA).astype(np.float32)
_pgr=EP3[1260:1330,600:860]-cv2.GaussianBlur(EP3[1260:1330,600:860],(0,0),3)
_lz=cv2.dilate(LEV3.astype(np.uint8),np.ones((11,11),np.uint8)).astype(np.float32)
PLATE_CLEAN=_ep3c+np.tile(_pgr,(H//70+1,W//260+1,1))[:H,:W]*0.8*_lz[...,None]          # plate with no tongue and no lever
_tzall=cv2.dilate(np.maximum(TONGUE,np.roll(TONGUE,14,0)).astype(np.uint8),np.ones((25,25),np.uint8)).astype(np.float32)   # the tongue and its shadow on the shelf
PLATE_CLEAN=tone(PLATE_CLEAN,UNDER,_tzall>0.5)
_fillT=PLATE_CLEAN
EP3_T=tone(EP3,PL,_tzall>0.5)
_tz=_tzall
_tzs=soft(_tz,5)[...,None]; UNDER_T=UNDER*(1-_tzs)+_fillT*_tzs
def tongue(img,k,crys=None):
    """k 0..1 the lick. crys: the crystal's rest position on the flat tongue (it rides the surface).
    Returns the image and where that point has gone."""
    # the background is UNDER_T (no tongue, no tongue shadow): the tongue is always drawn here, with its own shadow
    if k<1e-3:
        sh=soft(TONGUE,9); img=img*(1-0.30*np.roll(np.roll(sh,12,0),3,1)[...,None]*(1-TONGUE[...,None]))
        img=over(img,PL,soft(TONGUE,0.8)); return img,(None if crys is None else np.array(crys,float))
    Lh=T_TIP-T_ROOT
    # destination -> source.  v: 0 at the root, 1 at the tip (destination)
    v=np.clip((yy-T_ROOT)/Lh,0,1.3)
    fold=0.55                                                       # where the tip starts to lift
    sq=1+1.6*k                                                      # foreshortening of the lifted part
    vs=np.where(v<fold,v,fold+(v-fold)*sq)                          # beyond the fold the tongue is seen shorter
    retract=0.07*k*np.clip(vs,0,1)                                 # the whole tongue draws back a little toward the root
    vs=vs+retract
    w=1+0.30*k*np.clip((vs-0.5)/0.5,0,1)**1.5                       # the sides scoop in toward the tip
    sx=T_CX+(xx-T_CX)*w; sy=T_ROOT+vs*Lh
    above=yy<T_ROOT; sx=np.where(above,xx,sx); sy=np.where(above,yy,sy)
    t=cv2.remap(PL,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_LINEAR)
    a=cv2.remap(soft(TONGUE,0.8),sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_LINEAR)*(sy<=T_TIP+4)
    # light: the lifted part faces up to the light, the fold is a dark crease, the tip's underside a paler rim
    dv=v-fold; lifted=np.clip(dv/0.12,0,1)*k
    crease=np.exp(-(dv/0.035)**2)*k
    edge=np.clip((sy-(T_TIP-40))/40,0,1)*k
    t=t*(1+0.10*lifted[...,None])*(1-0.30*crease[...,None])+edge[...,None]*np.array([30,18,16],np.float32)
    sh=soft(a,9); img=img*(1-0.30*np.roll(np.roll(sh,12,0),3,1)[...,None]*(1-a[...,None]))   # its shadow, lower where the tip lifts
    img=over(img,t,a)
    out=None
    if crys is not None:
        cx,cy=crys; vv=(cy-T_ROOT)/Lh
        # forward map of a point: invert vs(v) on the row of the crystal
        vsrc=vv-0.07*k*vv
        vd=vsrc if vsrc<fold else fold+(vsrc-fold)/sq
        wd=1+0.30*k*np.clip((vsrc-0.5)/0.5,0,1)**1.5
        out=np.array([T_CX+(cx-T_CX)/wd, T_ROOT+vd*Lh])
    return img,out
# ---- the spring on the tongue's axle: it compresses as the tongue draws back
SPR=rect(712,1072,836,1118)
_spr_inp=cv2.inpaint(np.clip(UNDER,0,255).astype(np.uint8),cv2.dilate(SPR.astype(np.uint8),np.ones((5,5),np.uint8)),9,cv2.INPAINT_TELEA).astype(np.float32)
def spring(img,c):
    """c 0..1 compression: the coil shortens toward its post on the right"""
    if c<1e-3: return img
    x0,x1=712.0,836.0; L=x1-x0; nx0=x0+0.22*L*c
    sx=np.where((xx>=nx0)&(xx<=x1),x1-(x1-xx)*(L/(x1-nx0)),xx).astype(np.float32)
    s=cv2.remap(PL,sx,yy,cv2.INTER_LINEAR); a=soft(SPR*(xx>=nx0),0.8)
    img=over(img,_spr_inp,soft(SPR,0.8)); return over(img,s,a)

# =====================================================================================================
# v3 parts (motion v2, after the second review): the tongue bends toward the sugar (no crush), sugar as grains
# with a wet patch, the spring compresses on a collar that slides along the axle
# =====================================================================================================
def tongue_bend(img,k,lift=0.12,ang=17.0):
    """picture 1's tongue, its tip swung toward the sugar (to its right) and lifted a little toward us.
    The root stays; length, width and the central groove are kept. k 0..1."""
    sh0=soft(TONGUE,9)
    if k<1e-3:
        img=img*(1-0.30*np.roll(np.roll(sh0,12,0),3,1)[...,None]*(1-TONGUE[...,None]))
        return over(img,PL,soft(TONGUE,0.8))
    Lh=T_TIP-T_ROOT; dx=xx-T_CX; dy=yy-T_ROOT
    v=np.clip(dy/Lh,0,1.2); f=ss_(np.clip((v-0.28)/0.72,0,1))**1.6
    th=np.radians(ang)*k*f                                      # dest -> src; + swings the tip to its right, toward the sugar
    c,s_=np.cos(-th),np.sin(-th)
    sx=c*dx-s_*dy; sy=s_*dx+c*dy
    sy=np.where(dy>0,sy/(1-lift*k*f),sy)                         # the lifted tip is seen shorter
    above=yy<T_ROOT; sx=np.where(above,dx,sx); sy=np.where(above,dy,sy)
    mx=(T_CX+sx).astype(np.float32); my=(T_ROOT+sy).astype(np.float32)
    t=cv2.remap(PL,mx,my,cv2.INTER_LINEAR); a=cv2.remap(soft(TONGUE,0.8),mx,my,cv2.INTER_LINEAR)
    # light: the side turned toward the light brightens, the inside of the bend darkens a little
    shade=1+0.08*k*f*np.tanh(dx/80.0)
    t=t*shade[...,None]
    sh=soft(a,9); img=img*(1-0.30*np.roll(np.roll(sh,12+int(10*k),0),3,1)[...,None]*(1-a[...,None]))
    return over(img,t,a)
def ss_(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def grain(img,pos,scale,rot=0.0,alpha=1.0,melt=0.0):
    """one sugar grain: the crystal sprite, small; melting: smaller, glassier"""
    if scale<0.02 or alpha<0.02: return img
    M=cv2.getRotationMatrix2D((float(CRYS_C[0]),float(CRYS_C[1])),rot,scale); M[:,2]+=np.array(pos)-CRYS_C
    c=warp(_CR,M); a=warp(CRYS_A,M,cv2.INTER_LINEAR)*alpha
    g=lum(c)[...,None]; c=(c*0.7+g*0.3)*1.05
    under=img; c=c*(1-0.45*melt)+under*0.45*melt+melt*18                 # translucent as it melts
    sh=np.roll(np.roll(soft(a,2),3,0),2,1)*0.35; img=img*(1-sh[...,None])
    return over(img,c,a)
_HP=lum(PL)-cv2.GaussianBlur(lum(PL),(0,0),2.5)
def wet(img,center,size,amt):
    """a wet shine spreading on the tongue under the sugar"""
    if amt<0.02: return img
    m=np.exp(-(((xx-center[0])/(46*size))**2+((yy-center[1])/(22*size))**2))*amt
    spec=np.clip(_HP*2.2,0,40)*m
    return img*(1+0.05*m[...,None])+spec[...,None]*np.array([1.0,0.95,0.92],np.float32)+m[...,None]*np.array([10,8,8],np.float32)
# the spring: the coil between the bracket (left) and its post (right) sits on the axle; compressed, its left end
# rides on a collar that slides right along the axle, so both ends stay on something
SPR2=rect(712,1072,836,1118); AXLE_Y=1095.0
def spring2(img,c):
    if c<1e-3: return img
    x0,x1=716.0,834.0; Lsp=x1-x0; nx0=x0+0.22*Lsp*c
    img=over(img,_spr_inp,soft(SPR2,0.8))
    # the axle: a brass rod from the bracket to the post
    rod=np.exp(-((yy-AXLE_Y)/3.2)**2)*((xx>=708)&(xx<=838)); hl=np.exp(-((yy-AXLE_Y+1.5)/1.2)**2)*((xx>=708)&(xx<=838))
    img=over(img,np.array([120,88,40],np.float32)+0*img,rod*0.95); img=img+hl[...,None]*np.array([70,60,30],np.float32)
    sx=np.where((xx>=nx0)&(xx<=x1),x1-(x1-xx)*(Lsp/(x1-nx0)),xx).astype(np.float32)
    sp=cv2.remap(PL,sx,yy,cv2.INTER_LINEAR); a=soft(SPR2*(xx>=nx0),0.8)*((PL[...,0]-PL[...,2])>30)[...,None].squeeze()
    a=cv2.remap(a.astype(np.float32),sx,yy,cv2.INTER_LINEAR)
    img=over(img,sp,a)
    # the collar: a short brass sleeve at the coil's left end
    col=((np.abs(xx-(nx0-3))<4)&(np.abs(yy-AXLE_Y)<13)).astype(np.float32)
    shade=0.75+0.35*np.exp(-((yy-AXLE_Y+5)/6)**2)
    img=over(img,np.array([170,128,62],np.float32)*shade[...,None],soft(col,0.7))
    return img

# =====================================================================================================
# v4 parts (motion v3, grill 3): the crown presses the brain (squash -14 % / +9 %, bulge round the band, a dent at
# the band, contact shadow), the cushion gives, the brain glows while pressed
# =====================================================================================================
# the wall behind the brain, so a shorter brain does not leave its old top behind: rows from 150 px above, toned
_bm=cv2.dilate(BRAIN.astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32)*(yy<750)
_kp=1-cv2.dilate(_bm.astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32)
_Bw2=cv2.GaussianBlur(UNDER*_kp[...,None],(0,0),25)/(cv2.GaussianBlur(_kp,(0,0),25)[...,None]+1e-3)
_src2=cv2.remap(UNDER,xx,(yy-150).astype(np.float32),cv2.INTER_LINEAR); _Bs2=cv2.GaussianBlur(_src2,(0,0),25)
BRAIN_BG=_src2*(_Bw2+4)/(_Bs2+4)
SQY,SQX=0.14,0.09
def brain_press(img,p,glow,yb):
    """picture 1's brain pressed by the crown: p 0..1. yb: the crown band's lower edge (dest), where the dent is."""
    img=over(img,BRAIN_BG,soft(_bm,1.5))
    px,py=BRAIN_PIV
    if p<1e-3: b=PL; a=BRAIN_A
    else:
        sy=1-SQY*p
        dent=np.exp(-((yy-yb)/7.0)**2)
        mid=np.exp(-((yy-(py-55*sy))/45.0)**2)                          # bulges most at its middle
        wx=1+SQX*p*(0.55+0.45*mid)-0.05*p*dent                           # narrower right at the band: the dent
        mx=(px+(xx-px)/wx).astype(np.float32); my=(py+(yy-py)/sy).astype(np.float32)
        b=cv2.remap(PL,mx,my,cv2.INTER_LINEAR); a=cv2.remap(BRAIN_A,mx,my,cv2.INTER_LINEAR)*(yy<752)
        sh=np.exp(-((yy-(yb+5))/5.0)**2)*a*0.38*p                        # the band's contact shadow on the tissue
        b=b*(1-sh[...,None])
    b=b*(1+a[...,None]*np.array([0.16,0.07,-0.06],np.float32)*glow)
    img=over(img,b,a)
    halo=soft(a,24)*glow*0.20*(1-a)
    return img+halo[...,None]*np.array([255,196,110],np.float32)
def cushion(img,p):
    """the velvet gives under the load: everything on it (collar, brain, crown) sinks by up to 5 px"""
    if p<1e-3: return img
    D=9.0*p; y0,y1,yc=600.0,812.0,742.0                          # final: 9 px (5 was not seen on a phone)
    s=np.where(yy<y0,0,np.where(yy<640,(yy-y0)/40.0,np.where(yy<yc,1.0,np.clip((y1-yy)/(y1-yc),0,1))))
    m=soft(((xx>458)&(xx<698)).astype(np.float32),8)
    sy_=(yy-D*s*m).astype(np.float32)
    return cv2.remap(img,xx,sy_,cv2.INTER_LINEAR)
def arm_and_crown2(img,tilt,drop,press,glow,shiver=0.0):
    M=R(ARM_PIV,-tilt)
    m=cv2.dilate(ARM.astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32)
    img=over(img,_arm_inp,soft(m,1.2))
    eye=M@np.array([ARM_EYE[0],ARM_EYE[1],1.0]); top=M@np.array([ROD_X,404.0,1.0])
    cy0=470.0+drop; strip=PL[404:470,ROD_X-5:ROD_X+6]; L_=int(round(cy0-top[1]))
    if L_>2:
        rod=cv2.resize(strip,(strip.shape[1],L_),interpolation=cv2.INTER_LINEAR)
        x0=int(round(top[0]))-5; y0=int(round(top[1])); c=img.copy(); c[y0:y0+L_,x0:x0+11]=rod
        mm=np.zeros((H,W),np.float32); mm[y0:y0+L_,x0:x0+11]=1; img=over(img,c,soft(mm,0.6))
    T=np.float32([[1,0,top[0]-ROD_X+shiver],[0,1,drop]])
    img=over(img,warp(PL,T),warp(soft(CROWN_BACK,0.8),T,cv2.INTER_LINEAR))
    img=brain_press(img,press,glow,yb=560.0+drop)
    img=over(img,warp(PL,T),warp(soft(CROWN_FRONT,0.8),T,cv2.INTER_LINEAR))
    img=cushion(img,press)
    img=over(img,warp(PL,M),warp(soft(ARM,0.8),M,cv2.INTER_LINEAR))
    return img,eye
def dent(img,center,amt):
    """the tongue gives a little under the sugar: a soft darker ring round a lighter, wetter middle"""
    if amt<0.02: return img
    r=np.sqrt(((xx-center[0])/58.0)**2+((yy-center[1])/26.0)**2)
    ring=np.exp(-((r-1.0)/0.28)**2)*amt; mid=np.exp(-(r/0.7)**2)*amt
    return img*(1-0.10*ring[...,None])*(1+0.04*mid[...,None])
def spring_wind(img,c):
    """the torsion spring on the tongue's axle winds as the tongue turns: the coils bunch toward the bracket and
    travel along the axle; both ends stay where they are (no gap, nothing drawn in)"""
    if c<1e-3: return img
    x0,x1=716.0,834.0; Lsp=x1-x0; u=np.clip((xx-x0)/Lsp,0,1)
    sh=9.0*c*np.sin(np.pi*u)                                     # zero at both ends
    sx=(xx+sh).astype(np.float32)
    s=cv2.remap(img,sx,yy,cv2.INTER_LINEAR); m=soft(SPR2,1.0)
    return over(img,s,m)
