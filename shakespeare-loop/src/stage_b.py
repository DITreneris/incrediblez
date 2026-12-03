"""SELF-MADE MAN, stage B: the 225 frames (five bars of 3/4 at 120 BPM, 45 frames a bar).
   python3 stage_b.py OUT_DIR WAKE.jpg frame_01.png ... frame_16.png [--from A --to B]
Everything that moves is a function of the frame clock c (0..224):
  arm, bowl, lips      the 16 cut-outs, DIS-flow between like poses, hard pose changes where he changes pose
  the swallow          frame 04's lying figure slides into the mouth (c 15-23), clipped at the lips
  the next one         frame 13's figure rises from behind the rim (c 180-190)
  in the glass         frame 07's figure moved down the tube, frame 08's through the bend into the boiler
  gears, crank         one big gear (3 turns back per loop); the small gear and crank rock 22 degrees each way, once a bar
  he wakes             head and chest from the wake image, bar 4
  camera               1.5x, drifting 70 px down and back; 1.9x on the glass in bars 2-3
  v02                  the head dips on the swallow (c 20-30), steam from the mouth on the boom, light on the downbeats"""
import os, sys, numpy as np, cv2
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fonts", "Cinzel.ttf")
from PIL import Image, ImageDraw, ImageFilter, ImageFont
args=sys.argv[1:]; lo,hi=0,225
if "--from" in args: i=args.index("--from"); lo=int(args[i+1]); hi=int(args[i+3]); args=args[:i]
OUT,WAKE,P=args[0],args[1],args[2:]
N=225; BAR=45
F=[np.asarray(Image.open(p).convert("RGB"),np.float32) for p in P]
H,W=F[0].shape[:2]
plate0=np.median(np.stack([F[i] for i in (8,9,10,11)]),0)
STILL=[(220,1350,880,1800),(640,480,1000,900),(60,1100,300,1700)]
def gain(f): return float(np.median([np.median(plate0[y0:y1,x0:x1])/max(np.median(f[y0:y1,x0:x1]),1) for x0,y0,x1,y1 in STILL]))
F=[np.clip(f*gain(f),0,255) for f in F]
med16=np.median(np.stack(F),0)
def poly(pts,v=255):
    z=np.zeros((H,W),np.uint8); cv2.fillPoly(z,[np.array(pts,np.int32)],v); return z
def soft(m,s): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)

# ---------- plate polish (same as stage A)
def polish(a):
    a=a.copy()
    mm=Image.new("L",(W,H),0); ImageDraw.Draw(mm).ellipse((462,268,540,352),fill=255)
    mm=np.asarray(mm.filter(ImageFilter.GaussianBlur(7)),np.float32)/255
    dark=np.clip((95-a.mean(axis=2))/45,0,1); a*=(1-0.22*mm*dark)[...,None]
    gm=soft(poly([(505,400),(615,400),(628,790),(492,790)],1),9)[...,None]
    grey=a.mean(axis=2,keepdims=True); cool=(grey+(a-grey)*0.80)*np.array([0.985,1.0,1.03],np.float32); cool=(cool-128)*1.08+128
    return np.clip(a*(1-gm*0.7)+cool*gm*0.7,0,255)
plate=polish(plate0)
wake=np.asarray(Image.open(WAKE).convert("RGB").resize((W,H),Image.LANCZOS),np.float32); wake=polish(wake)

# ---------- the maker's plate: oxidised brass, engraved Roman capitals, two rivets, riveted to the boiler
def maker_plate(img,box=(435,908,605,952),text="PROMPT ANATOMY",glow=0.0):
    """One asset for every frame. glow=1 draws the same plate lit by the boiler: only the light differs."""
    S=4; x0,y0,x1,y1=box; w,h=(x1-x0)*S,(y1-y0)*S; r=np.random.default_rng(31)
    yy_,xx_=np.mgrid[0:h,0:w].astype(np.float32)
    base=np.array([106,80,40],np.float32)*(0.80+0.34*(1-yy_/h))[...,None]             # dark aged brass, lit from above
    tex=cv2.GaussianBlur(r.uniform(0,1,(h,w)).astype(np.float32),(0,0),S*1.4); tex=(tex-tex.min())/(tex.max()-tex.min())
    base*=(0.80+0.40*tex)[...,None]
    pat=cv2.GaussianBlur(r.uniform(0,1,(h,w)).astype(np.float32),(0,0),S*5); pat=np.clip((pat-pat.mean())*11,0,1)
    edge_d=np.minimum.reduce([xx_,yy_,w-1-xx_,h-1-yy_])/float(S); pat=np.clip(pat+np.clip(1-edge_d/7,0,1)*0.55,0,1)[...,None]   # oxidation gathers at the edges
    base=base*(1-0.42*pat)+np.array([58,70,54],np.float32)*0.42*pat
    P=Image.fromarray(base.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(P)
    for _ in range(26):                                                                # fine scratches
        sx,sy=r.uniform(0,w),r.uniform(0,h); ang=r.normal(0.15,0.5); L=r.uniform(8,46)*S; c=int(r.choice([178,60]))
        d.line([(sx,sy),(sx+L*np.cos(ang),sy+L*np.sin(ang))],fill=(c,int(c*0.8),int(c*0.45)),width=1)
    # worn bevel: light on the upper and left edge, dark on the lower and right
    d.rounded_rectangle((0,0,w-1,h-1),radius=3*S,outline=(34,24,10),width=S)
    d.line([(3*S,S*1.4),(w-3*S,S*1.4)],fill=(188,156,94),width=max(1,S//2)); d.line([(S*1.4,3*S),(S*1.4,h-3*S)],fill=(160,130,76),width=max(1,S//2))
    d.rounded_rectangle((3.2*S,3.2*S,w-3.2*S-1,h-3.2*S-1),radius=2*S,outline=(52,37,16),width=max(1,S//2))
    for cx in (8*S,w-8*S):                                                             # two screws, slotted
        cy=h//2; d.ellipse((cx-3*S,cy-3*S,cx+3*S,cy+3*S),fill=(84,64,32),outline=(30,20,8)); d.ellipse((cx-2.2*S,cy-2.5*S,cx+1.0*S,cy+0.4*S),fill=(168,140,86))
        d.line([(cx-2.2*S,cy+1.2*S),(cx+2.2*S,cy-1.2*S)],fill=(30,20,8),width=max(1,S//2))
    f=ImageFont.truetype(FONT,int(10.8*S))
    try: f.set_variation_by_name("Bold")
    except Exception: pass
    TR=1.17; adv=lambda ch: d.textlength('N',font=f)*0.95 if ch==' ' else d.textlength(ch,font=f)*TR
    tw=sum(adv(ch) for ch in text); x=(w-tw)/2+S; ty=h/2-7.4*S
    def word(dx,dy,col):
        xx2=x
        for ch in text: d.text((xx2+dx,ty+dy),ch,font=f,fill=col); xx2+=adv(ch)
    lip=(232,150,60) if glow>0 else (190,160,100)                                      # the lower lip of each cut catches the light
    word(S*0.8,S*0.8,lip); word(-S*0.5,-S*0.5,(20,13,5)); word(0,0,(38,26,11))          # recessed: shadow under the upper edge, light on the lower
    p=np.asarray(P.resize((x1-x0,y1-y0),Image.LANCZOS),np.float32)
    if glow>0:                                                                         # the boiler's light: amber, strongest toward the seam above
        gy=np.linspace(1.0,0.55,y1-y0,dtype=np.float32)[:,None,None]
        p=np.clip(p*(1+glow*np.array([0.62,0.26,-0.08],np.float32)*gy)+glow*np.array([26,9,0],np.float32)*gy,0,255)
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),radius=3*S,fill=255)
    m=(np.asarray(m.resize((x1-x0,y1-y0),Image.LANCZOS),np.float32)/255)[...,None]
    out=img.copy()
    sh=np.zeros(img.shape[:2],np.float32); sh[y0+3:y1+4,x0+2:x1+3]=1; sh=cv2.GaussianBlur(sh,(0,0),3)[...,None]*0.42
    out*=(1-sh); out[y0:y1,x0:x1]=out[y0:y1,x0:x1]*(1-m)+p*m
    return out
plate=maker_plate(plate); wake=maker_plate(wake,glow=1.0)

# ---------- the small man's size: frame 14 drew him a fifth shorter than 13 and 15 (85 px against 107 and 96)
def _blob(d,zone,thr,k,minarea,close,dil=3):
    m=((cv2.GaussianBlur(d,(0,0),1.2)>thr)&(zone>0)).astype(np.uint8)
    m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((k,k),np.uint8)),cv2.MORPH_CLOSE,np.ones((close,close),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m,8); keep=np.zeros_like(m)
    for q in range(1,n):
        if st[q,4]>=minarea: keep[lab==q]=1
    return soft(cv2.dilate(keep,np.ones((dil,dil),np.uint8)),1.3)
_BOWL=poly([(200,200),(480,200),(480,400),(200,400)],1)
def scale_about(img,cx,cy,sx,sy,border=cv2.BORDER_CONSTANT):
    M=np.float32([[sx,0,cx*(1-sx)],[0,sy,cy*(1-sy)]]); return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=border)
_p14=_blob(np.abs(F[13]-F[11]).max(axis=2),_BOWL,26,5,600,13)
_ys,_xs=np.where(_p14>0.5); _cx,_bot=float(_xs.mean()),float(_ys.max()); _k=96.0/85.0
_hole=soft(cv2.dilate((_p14>0.3).astype(np.uint8),np.ones((9,9),np.uint8)),2.0)
_f=F[13]*(1-_hole[...,None])+F[11]*_hole[...,None]                         # him taken out (frame 12 is the empty bowl)
_a=np.clip(scale_about(_p14,_cx,_bot,_k,_k),0,1)
F[13]=_f*(1-_a[...,None])+scale_about(F[13],_cx,_bot,_k,_k,cv2.BORDER_REPLICATE)*_a[...,None]

# ---------- arm layer: alpha of arm, bowl, passenger in the bowl, lips
ZA=np.maximum(poly([(20,200),(335,200),(335,700),(20,700)]),poly([(200,200),(548,200),(548,372),(430,430),(200,430)]))
def alpha(f):
    d=cv2.GaussianBlur(np.abs(f-plate0).max(axis=2),(0,0),2.0)
    m=((d>17)&(ZA>0)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m,8); keep=np.zeros_like(m)
    for k in range(1,n):
        if st[k,4]>=260: keep[lab==k]=1
    keep=cv2.dilate(cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)),np.ones((7,7),np.uint8))
    return soft(keep,2.2)
A=[alpha(f) for f in F]
BX=(0,180,640,720)                      # the action crop for flow
def crop(a): return a[BX[1]:BX[3],BX[0]:BX[2]]
L=[crop(plate0*(1-a[...,None])+f*a[...,None]) for f,a in zip(F,A)]     # layer on the plate, for flow
Lc=[crop(f) for f in F]; Ac=[crop(a) for a in A]
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def gray(a): return cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2GRAY)
yy,xx=np.mgrid[0:BX[3]-BX[1],0:BX[2]-BX[0]].astype(np.float32)
flows={}
def flow(i,j):
    if (i,j) not in flows: flows[(i,j)]=dis.calc(gray(L[i]),gray(L[j]),None)
    return flows[(i,j)]
def warp(img,fl,t): return cv2.remap(img,xx-t*fl[...,0],yy-t*fl[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def layer(i,j,t):
    """colour and alpha of the arm layer between source frames i and j (0-based), t in 0..1"""
    if t<=0 or i==j: return Lc[i],Ac[i]
    if t>=1: return Lc[j],Ac[j]
    fa,fb=flow(i,j),flow(j,i)
    c=(1-t)*warp(Lc[i],fa,t)+t*warp(Lc[j],fb,1-t); a=(1-t)*warp(Ac[i],fa,t)+t*warp(Ac[j],fb,1-t)
    return c,a
def ss(x): x=min(max(x,0.0),1.0); return x*x*(3-2*x)
# source timeline: (c0, c1, i, j): between c0 and c1 go from source i to j; i==j is a held pose under other motion
SEG=[(0,5,0,1),(5,8,1,2),(8,11,2,2),(11,15,3,3),(15,24,4,4),(24,45,5,5),(45,75,5,6),(75,105,6,7),(105,135,7,8),
     (135,150,8,9),(150,165,9,10),(165,180,10,11),(180,200,11,11),(200,210,13,14),(210,218,14,15),(218,225,15,0)]
HALF="--half" in sys.argv
# 60 fps only: before each change of drawing the old drawing travels toward the new one's place (fraction t of the
# shape-on-shape affine); the drawing itself changes on one frame.
#   clock: (i, j, t, dissolve)
MOVES={9.5:(2,3,0.0,0),10.0:(2,3,0.33,0),10.5:(2,3,0.67,0),
       13.5:(3,4,0.25,0),14.0:(3,4,0.5,0),14.5:(3,4,0.75,0),
       22.5:(4,5,0.25,0),23.0:(4,5,0.5,0),23.5:(4,5,0.75,0)} if HALF else {}
# (a 50/50 dissolve on the swap was tried and dropped: one affine cannot line up a two-segment arm, so it showed two bowls)
HALFCUT=MOVES                                          # the lean (8-11) rides the same move
_ly,_lx=np.mgrid[0:BX[3]-BX[1],0:BX[2]-BX[0]].astype(np.float32)
LIPZ=cv2.GaussianBlur(((((_lx-492)/72)**2+((_ly-122)/80)**2)<1).astype(np.float32),(0,0),10)   # the lips stay where they are
_ft={}
def full_T(i,j):
    """affine (dst -> src) carrying arm layer i onto layer j, by ECC on their alpha masks, lips excluded"""
    if (i,j) not in _ft:
        M=np.eye(2,3,dtype=np.float32)
        a_=cv2.GaussianBlur(Ac[i].astype(np.float32)*(1-LIPZ),(0,0),3); b_=cv2.GaussianBlur(Ac[j].astype(np.float32)*(1-LIPZ),(0,0),3)
        try: _,M=cv2.findTransformECC(b_,a_,M,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,400,1e-7),None,5)
        except cv2.error: pass
        _ft[(i,j)]=M; print("move",i,j,"shift %.1f %.1f"%(M[0,2],M[1,2]),flush=True)
    return _ft[(i,j)]
def T_at(i,j,t): I=np.eye(2,3,dtype=np.float32); return I+t*(full_T(i,j)-I)
def half_T(i,j,t=None):                                 # used by the lean: the move at this clock
    return T_at(i,j,t if t is not None else 0.5)
def keepz(i,j):
    L_=Lc[i]; brass=((L_[...,0]-L_[...,2]>45)&(L_[...,1]-L_[...,2]>28)&(L_[...,1]>0.62*L_[...,0])).astype(np.float32)
    k=LIPZ*(1-cv2.GaussianBlur(cv2.dilate(brass,np.ones((5,5),np.uint8)),(0,0),2))      # the lips stay; the bowl's brass travels
    if (i,j)==(3,4):                                    # the figure slides on as its own sprite from 15: it does not move
        k=np.maximum(k,cv2.GaussianBlur(crop(p04[...,None].repeat(3,2))[...,0],(0,0),4))
    return k
def arm(c):
    if c in MOVES:
        i,j,t,dz=MOVES[c]; M=T_at(i,j,t); h,w=Lc[i].shape[:2]; kz=keepz(i,j)
        f=lambda im: cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT)
        ai=Ac[i].astype(np.float32); col=f(Lc[i])*(1-kz[...,None])+Lc[i]*kz[...,None]; al=np.clip(f(ai)*(1-kz)+ai*kz,0,1)
        if dz:                                          # the swap: half old (now in place), half new
            aj=Ac[j].astype(np.float32); al2=0.5*al+0.5*aj
            col=(0.5*col*al[...,None]+0.5*Lc[j]*aj[...,None])/np.maximum(al2,1e-3)[...,None]; al=al2
        return col,al
    for c0,c1,i,j in SEG:
        if c0<=c<c1: return layer(i,j,(c-c0)/float(c1-c0) if i!=j else 0)
# ---------- sprites
def blob(d,zone,thr,k,minarea,close,dil=3):
    m=((cv2.GaussianBlur(d,(0,0),1.2)>thr)&(zone>0)).astype(np.uint8)
    m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((k,k),np.uint8)),cv2.MORPH_CLOSE,np.ones((close,close),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m,8); keep=np.zeros_like(m)
    for q in range(1,n):
        if st[q,4]>=minarea: keep[lab==q]=1
    return soft(cv2.dilate(keep,np.ones((dil,dil),np.uint8)),1.3)
TUBE=poly([(529,405),(590,405),(590,640),(575,690),(556,722),(556,778),(494,778),(494,722),(512,690),(529,640)],1)
TUBEs=soft(TUBE,1.5)
t07=blob(np.abs(F[6]-plate0).max(axis=2),TUBE,30,7,400,11)
t08=blob(np.abs(F[7]-plate0).max(axis=2),TUBE,30,7,400,11); t08[735:]=0
BOWL=poly([(200,200),(480,200),(480,400),(200,400)],1)
p04=blob(np.abs(F[3]-F[4]).max(axis=2),BOWL,26,5,600,13)
XX=np.mgrid[0:H,0:W][1].astype(np.float32); xx_full=XX-240; rim=(350-xx_full*(22/230.0))+4   # the rim under the lying figure
yy_full=np.mgrid[0:H,0:W][0].astype(np.float32)
p04*=np.clip((rim-yy_full)/3,0,1)*np.clip((xx_full+240-232)/3,0,1)
p13=blob(np.abs(F[12]-F[11]).max(axis=2),BOWL,26,5,600,13)
p03=blob(np.abs(F[2]-F[4]).max(axis=2),BOWL,26,5,600,13)*np.clip((324-yy_full)/4,0,1)   # above the hips
CR=poly([(660,865),(830,865),(830,1030),(660,1030)],1)
cr=blob(np.abs(F[0]-med16).max(axis=2),CR,24,5,500,13)
dsc=np.zeros((H,W),np.float32); cv2.circle(dsc,(683,900),37,1,-1); cr=np.maximum(cr,soft(dsc,1.3))
big=np.zeros((H,W),np.float32); cv2.circle(big,(668,787),66,1,-1); big=soft(big,1.2)
def shift(img,dx,dy):
    M=np.float32([[1,0,dx],[0,1,dy]]); return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def rot(img,cx,cy,deg):
    M=cv2.getRotationMatrix2D((cx,cy),deg,1.0); return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def over(base,col,a): return base*(1-a[...,None])+col*a[...,None]
# ---------- wake masks
hm=Image.new("L",(W,H),0); ImageDraw.Draw(hm).ellipse((440,95,790,440),fill=255)
HEAD=np.asarray(hm.filter(ImageFilter.GaussianBlur(26)),np.float32)/255
cm=Image.new("L",(W,H),0); ImageDraw.Draw(cm).ellipse((330,430,810,1110),fill=255); ImageDraw.Draw(cm).rectangle((596,640,860,1080),fill=0)
CHEST=np.asarray(cm.filter(ImageFilter.GaussianBlur(22)),np.float32)/255
def env(c,up0,up1,dn0,dn1): return ss((c-up0)/float(up1-up0))*(1-ss((c-dn0)/float(dn1-dn0)))
# ---------- look (stage A): zone map, crop, sharpen, grain, title
t=Image.new("L",(W,H),int(255*0.10)); d=ImageDraw.Draw(t)
d.polygon([(60,560),(330,470),(760,470),(1030,560),(1060,1920),(20,1920)],fill=int(255*0.35)); d.ellipse((440,95,790,440),fill=int(255*0.40))
d.polygon([(40,230),(330,230),(330,1010),(240,1010),(40,640)],fill=int(255*0.65)); d.ellipse((330,640,810,1110),fill=int(255*0.65))
d.polygon([(495,395),(625,395),(640,800),(480,800)],fill=int(255*0.60))
T=np.asarray(t.filter(ImageFilter.GaussianBlur(24)),np.float32)/255
rng=np.random.default_rng(7); G=cv2.GaussianBlur(rng.normal(0,1,(1920,1080)).astype(np.float32)*18,(0,0),0.7)
# ---------- the title: one transparent layer, the same pixels on every frame (anatomical atlas plate)
def font(size,w="Bold"):
    f=ImageFont.truetype(FONT,size)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
def tracked(d,xy,text,f,fill,track):
    x,y=xy
    for ch in text:
        d.text((x,y),ch,font=f,fill=fill); x+=d.textlength(ch,font=f)*(1+track) if ch!=" " else d.textlength("n",font=f)*0.7
    return x
def title_layer(variant):
    """gold: aged gold, full paint, engraved edge, the wall darkened behind. sepia: dark atlas ink."""
    X=70; ink=Image.new("L",(1080,1920),0); d=ImageDraw.Draw(ink)
    tracked(d,(X,160),"SELF-MADE",font(46,"Bold"),255,0.25)
    d.text((X-5,186),"MAN",font=font(130,"Black"),fill=255)
    y=340; w=262; d.line([(X,y),(X+w//2-13,y)],fill=255,width=3); d.line([(X+w//2+13,y),(X+w,y)],fill=255,width=3)
    cx=X+w//2; d.polygon([(cx-8,y),(cx,y-7),(cx+8,y),(cx,y+7)],outline=255,width=2); d.ellipse((cx-2,y-2,cx+2,y+2),fill=255)
    for ex in (X,X+w): d.line([(ex,y-5),(ex,y+5)],fill=255,width=3)
    I=np.asarray(ink,np.float32)/255
    r=np.random.default_rng(21); low=cv2.GaussianBlur(r.uniform(0,1,(1920,1080)).astype(np.float32),(0,0),9); low=(low-low.min())/(low.max()-low.min())
    fine=cv2.GaussianBlur(r.uniform(0,1,(1920,1080)).astype(np.float32),(0,0),1.3); fine=(fine-fine.min())/(fine.max()-fine.min())
    edge=cv2.GaussianBlur(I,(0,0),1.6)                                    # full paint inside, worn only at the edges and in a few specks
    a=np.clip(cv2.GaussianBlur(I,(0,0),0.5)*1.05-0.55*np.clip(fine-0.62,0,1)*(1.25-edge),0,1)
    sh=lambda dx,dy,s_: cv2.GaussianBlur(np.roll(np.roll(I,dy,0),dx,1),(0,0),s_)
    if variant=="sepia":
        col=np.array([44,28,16],np.float32)[None,None,:]*(0.9+0.2*low[...,None]); under=[(sh(0,0,5)*0.22,np.array([222,196,150],np.float32))]
        dark=None
    else:
        col=np.array([210,186,137],np.float32)[None,None,:]*(0.94+0.12*low[...,None])
        under=[(sh(3,3,1.3)*0.85,np.array([28,18,9],np.float32)),(sh(-1,-1,0.6)*0.55,np.array([240,224,184],np.float32))]   # the cut: dark below right, light above left
        blk=np.zeros((1920,1080),np.float32); blk[128:372,34:500]=1; dark=cv2.GaussianBlur(blk,(0,0),55)[...,None]*0.40       # the wall darker behind, no visible edge
    return a[...,None],col,[(m[...,None],c) for m,c in under],dark
import os
TA,TC,TU,TD=title_layer(os.environ.get("TITLE","gold"))
def put_title(o):
    if TD is not None: o=o*(1-TD)
    for m,c in TU: o=o*(1-m)+c*m
    return o*(1-TA)+TC*TA
def cam(a,k,interp=cv2.INTER_LANCZOS4):
    z,cx,cy=k; M=np.float32([[z,0,540-z*cx],[0,z,960-z*cy]]); return cv2.warpAffine(a,M,(1080,1920),flags=interp,borderMode=cv2.BORDER_REFLECT)
def camera(c):
    """1.5x drifting 70 px down and back; in bars 2-3 it pushes to 1.9x on the glass and follows him down"""
    y0=35*(1-np.cos(2*np.pi*c/N)); p=ss((c-34)/46.0)*(1-ss((c-96)/38.0))
    ty=598+10*min(max((c-45)/75.0,0),1)          # not further down: at 1.9x the empty bowl would slide up behind the title
    return (1.5+0.4*p, 450+(525-450)*p, (y0+640)*(1-p)+ty*p)
def look(comp,sharp_a,k):
    im=Image.fromarray(np.clip(cam(comp,k),0,255).astype(np.uint8))
    lo_=np.asarray(im.filter(ImageFilter.UnsharpMask(1.0,60,2)),np.float32); hi_=np.asarray(im.filter(ImageFilter.UnsharpMask(1.6,170,2)),np.float32)
    tt=np.maximum(cam(T,k,cv2.INTER_LINEAR),0.70*cam(sharp_a,k,cv2.INTER_LINEAR))[...,None]
    o=put_title(lo_*(1-tt)+hi_*tt)+G[...,None]*(0.30+0.15*tt)          # the grain lies over the title too: it sits in the canvas
    return Image.fromarray(o.clip(0,255).astype(np.uint8))
# ---------- v02: the throat, the steam, the light on the downbeats
def bulge(b,c):
    """c 20-30: the swallow. The throat is hidden by the beard and the collar (a lump there did not
    show), so the whole head dips 8 px and comes back: a gulp that reads at any size."""
    u=(c-20)/10.0
    if not 0<u<1: return b
    dy=8.0*np.sin(np.pi*u)**1.5
    return b*(1-HEAD[...,None])+shift(b,0,dy)*HEAD[...,None]
SP=np.random.default_rng(5); PUFF=[(SP.uniform(-1,1),SP.uniform(-1,1),SP.uniform(0.7,1.3),int(SP.integers(0,9))) for _ in range(11)]
WISP=cv2.GaussianBlur(np.random.default_rng(6).uniform(0,1,(H//4,W//4)).astype(np.float32),(0,0),5); WISP=cv2.resize((WISP-WISP.min())/(WISP.max()-WISP.min()),(W,H))
def steam(b,c):
    """c 136-172: he breathes out steam on the boom; it rises over the empty bowl"""
    if not 136<=c<172: return b
    m=np.zeros((H,W),np.float32)
    for ax,ay,sp,delay in PUFF:
        age=c-136-delay
        if age<0 or age>26: continue
        x=486-(5.2*sp+1.2*ax)*age**0.85*2.0; y=300+6*ay-(1.4+0.5*sp)*age-0.035*age*age
        a=0.55*min(age/3.0,1)*(1-age/26.0)**1.3
        cv2.circle(m,(int(x),int(y)),int(9+1.5*age),float(a),-1)
    m=np.clip(cv2.GaussianBlur(m,(0,0),10)*1.5,0,0.62)*(0.55+0.9*WISP)
    m=np.clip(m,0,0.7)[...,None]
    return b*(1-m)+np.array([236,228,214],np.float32)*m
sp_=Image.new("L",(W,H),0); ImageDraw.Draw(sp_).ellipse((250,120,870,1120),fill=255)
SPOT=(np.asarray(sp_.filter(ImageFilter.GaussianBlur(90)),np.float32)/255)[...,None]
def beat_light(b,c):
    """a swell of light on every downbeat (c % 45), stronger and warmer on the boom"""
    d_=c%BAR; k=min(max(np.exp(-d_/7.0),(d_-40)/4.0 if d_>40 else 0.0),1.0)   # capped: at 60 fps the half frame before the bar line would overshoot      # it swells in over the last 4 frames of the bar: no jump of light on the bar line, so none at the join
    amp=0.10 if 135<=c<180 else 0.05
    if 131<=c<135: amp=0.05+0.05*(c-130)/4.0
    tint=np.array([1.0,0.97,0.90],np.float32) if 135<=c<180 else np.array([1.0,1.0,1.0],np.float32)
    return np.clip(b*(1+amp*k*SPOT*tint),0,255)

def frame(c):
    b=plate.copy(); sa=np.zeros((H,W),np.float32)
    # gears: the big one 3 turns back per loop
    b=over(b,rot(med16,668,787,-3*360.0*c/N),big)
    # he wakes (bar 4): the glow first, the eyes with it
    g=env(c,135,141,150,177); e=env(c,134,138,163,174)
    if g>0: b=over(b,wake,CHEST*g)
    if e>0: b=over(b,wake,HEAD*e)
    # the passenger in the glass
    if 26<=c<100:
        u=ss((c-26)/49.0) if c<75 else 1+0.45*ss((c-75)/25.0)            # 0..1 down to his own place, then on to the bend
        dx,dy=(-9*(1-u),-236*(1-u)) if u<=1 else (0,(u-1)*110)
        a=shift(t07,dx,dy)*TUBEs*(1-ss((c-93)/7.0)); b=over(b,shift(F[6],dx,dy),a); sa=np.maximum(sa,a)
    if 93<=c<128:
        u=ss((c-100)/26.0); dx,dy=-17*u,95*u
        a=shift(t08,dx,dy)*TUBEs*ss((c-93)/7.0); b=over(b,shift(F[7],dx,dy),a); sa=np.maximum(sa,a)
    if 26<=c<128:                                                         # the glass in front of him
        hl=np.clip(plate.mean(axis=2)-150,0,255)*0.55*TUBEs; b=np.clip(b+(hl*(sa>0.05))[...,None],0,255)
    # small gear + crank
    ang=22.0*np.sin(2*np.pi*c/BAR)      # rocks 22 degrees each way, once a bar: a full turn swept over the boiler and hid the passenger
    a=rot(cr,683,900,ang); b=over(b,rot(F[0],683,900,ang),a); sa=np.maximum(sa,a)
    # arm, bowl, lips
    col,al=arm(c); full_c=b.copy(); full_a=np.zeros((H,W),np.float32)
    full_a[BX[1]:BX[3],BX[0]:BX[2]]=al; full_c[BX[1]:BX[3],BX[0]:BX[2]]=col
    b=over(b,full_c,full_a); sa=np.maximum(sa,full_a)
    # the swallow: frame 04's lying figure slides along the rim into the mouth
    if 15<=c<24:
        u=((c-15)/8.0)**1.6; dx=265*u; dy=-0.096*dx
        a=shift(p04,dx,dy)*np.clip((486-xx_full-240)/5,0,1); b=over(b,shift(F[3],dx,dy),a); sa=np.maximum(sa,a)
    # he leans to the mouth before he lies down (c 8-10): frame 03's upper body sheared forward about
    # the hips and pressed a little; hips, legs, hands and the bowl do not move, so nothing detaches
    if 8<=c<11:
        k=float(np.interp(c,[8,9,10],[0.12,0.25,0.38])); sy=float(np.interp(c,[8,9,10],[0.97,0.93,0.88]))   # blends, so half frames work at 60 fps
        M=np.float32([[1,-k,k*322.0],[0,sy,322.0*(1-sy)]])
        wa=lambda im,bm=cv2.BORDER_CONSTANT: cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=bm)
        hole=soft(cv2.dilate((p03>0.3).astype(np.uint8),np.ones((7,7),np.uint8)),1.6)*np.clip((322-yy_full)/3,0,1)
        b=over(b,plate,hole)                                                # behind his back is the wall
        if c in HALFCUT:                                                # at 60 fps the lean rides the arm's move
            Fc=np.vstack([cv2.invertAffineTransform(T_at(*HALFCUT[c][:3])),[0,0,1]])        # forward move, crop space
            To=np.array([[1,0,BX[0]],[0,1,BX[1]],[0,0,1]],np.float64); Ff=To@Fc@np.linalg.inv(To)   # in full-frame space
            M=(Ff@np.vstack([M,[0,0,1]]))[:2].astype(np.float32)
        a=np.clip(wa(p03),0,1); b=over(b,wa(F[2],cv2.BORDER_REPLICATE),a); sa=np.maximum(sa,a)
    # the next one rises from behind the rim (c 180-193, slowing), stands, then presses down to the
    # crouch's height (c 197-199) so the change of drawing at 200 has no jump in his size
    if 180<=c<200:
        u=min((c-180)/13.0,1.0); dy=78*(1-u)**2.4
        sq=float(np.interp(c,[195,196,197,198,199],[1.0,1.0,0.965,0.93,0.90])) if c<200 else 1.0
        spr=shift(p13,0,dy)*np.clip((349-yy_full)/2.5,0,1); col=shift(F[12],0,dy)
        if sq<1: spr=np.clip(scale_about(spr,360,347,1+(1-sq)*0.5,sq),0,1); col=scale_about(col,360,347,1+(1-sq)*0.5,sq,cv2.BORDER_REPLICATE)
        b=over(b,col,spr); sa=np.maximum(sa,spr)
    b=steam(bulge(b,c),c); b=beat_light(b,c)
    return look(b,sa,camera(c))
if __name__=="__main__":
    import os; os.makedirs(OUT,exist_ok=True)
    HALF="--half" in sys.argv                       # 60 fps: frame k is clock time k/2 on the same 225-frame clock
    for k in range(lo,hi):
        c=k/2.0 if HALF else k
        frame(c).save(OUT+"/f_%03d.png"%k,compress_level=1)
        if k%15==0: print("frame",k,flush=True)
