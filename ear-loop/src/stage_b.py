"""ECHO CHAMBER stage B: the 225 frames. Rig in master space (1449x2576), then the layout to 1080x1920.
   python3 stage_b.py OUT --from A --to B
Layout (my pick, Tomas said "proceed" without choosing): the painting at 0.70, 30 px up, so the ear's top is not cut
and the bell's clapper clears the captions; the cabinet's sides and base are extended by mirroring. Title ECHO /
CHAMBER on the dark wall right of the ear (one layer, same pixels every frame). Maker's plate PROMPTANATOMY.APP on
the back wall left of the bell. Rings of sound rise from the bell to the ear each bar. Bar 4: the pan stalls."""
import sys, os, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from PIL import Image, ImageDraw, ImageFilter
import plate_title_lib as PT
import rig2, timeline as T
args=sys.argv[1:]; OUT=args[0]; lo,hi=0,T.N
if "--from" in args: i=args.index("--from"); lo=int(args[i+1]); hi=int(args[i+3])
H,W=rig2.H,rig2.W; N=T.N; BAR=T.BAR
# ---- the plate on the back wall (drawn once into every layer that shows the wall there)
PBOX=(150,1965,448,2017)
for name in ("UNDER","PL","M"):
    setattr(rig2,name,PT.maker_plate(getattr(rig2,name),box=PBOX,text="PROMPTANATOMY.APP"))
rig2.BM=PT.maker_plate(rig2.BM,box=PBOX,text="PROMPTANATOMY.APP")
# ---- v4 clock (grill, 1 Dec): the echo builds. LVL[b] is the loudness of the strike that opens bar b; the loudest is
# frame 0, released by the stall in the last bar. The rope only kicks the bell: it swings out on a slack rope, falls
# back, lands on the taut rope (a tug on the pan: beats 1.5 and 2.5), and bounces lower. One strike per bar.
LVL=[1.0,0.45,0.60,0.75,0.88]; AMP=12.0; STALL=4
PANK=[(0,-0.7),(7,0.0),(14,0.0),(26,0.0),(30,2.4),(35,2.6),(39,-2.0),(42,-1.4)]
PANS=[(0,-0.7),(7,0.0),(14,0.0),(26,0.0),(30,2.4),(35,2.7),(40,2.8),(42.6,-2.3),(44.2,-1.5)]
def bu(c): c=c%N; return int(c//BAR), c%BAR                  # works for half frames (60 fps)
def free(c):
    b,u=bu(c); L=LVL[b]; nx=LVL[(b+1)%5]
    if u<7.5: return AMP*L*np.cos(np.pi*u/15)
    if u<22.5: return AMP*L*0.45*np.cos(np.pi*(u-15)/15)
    if u<37.5: return AMP*L*0.20*np.cos(np.pi*(u-30)/15)
    if b==STALL: return 0.0 if u<40.5 else AMP*nx*np.sin(np.pi/2*(u-40.5)/4.5)
    return AMP*nx*np.cos(np.pi*(u-45)/15)
def tug(t,k): return k*np.exp(-t/4.0)*np.sin(np.pi*t/5.0) if t>=0 else 0.0
def pan(c):
    b,u=bu(c); base=T.cyc(PANS if b==STALL else PANK,u)
    hold=0.12*np.sin(u*2.6)*float(np.clip((u-30)/3.0,0,1)*np.clip((40-u)/1.5,0,1)) if b==STALL else 0.0   # the held breath trembles
    return base+0.9*LVL[b]*(tug(u-7.5,1.0)+tug(u-22.5,0.5))+hold
def clap(c):
    """the clapper against the bell: thrown back by the kick, reaches the wall (+10) on the downbeat, then rings down"""
    b,u=bu(c); k0=40.5 if b==STALL else 37.5
    ring=10*0.8*LVL[b]**0.5*np.cos(2*np.pi*u/16)*np.exp(-u/13.0) if u>0 else 10.0
    if u<k0-1.5: return float(ring)
    s=np.clip((u-k0)/(45-k0),0,1); thrown=-6*np.sin(np.pi*s)*(1-s)+10*s**3
    w=np.clip((u-(k0-1.5))/1.5,0,1); return float(ring*(1-w)+thrown*w)
def swell(c):
    b,u=bu(c); L=LVL[b]
    return 0.030*L*((u/2.0) if u<2 else np.exp(-(u-2)/7.0))+0.008*L*np.exp(-((u-11)/3.0)**2)
def flush(c):
    """the ear reddens as each ring arrives, more every bar; it holds red through the stall and lets go after frame 0"""
    b,u=bu(c); f=0.0
    if u>=21: f+=0.55*LVL[b]*min((u-21)/3.0,1)*np.exp(-max(u-24,0)/14.0)
    else: f+=0.55*LVL[(b-1)%5]*np.exp(-(u+21)/14.0)*(0 if b==0 else 1)
    if b==STALL: f=max(f,1.7*float(np.clip((u-26)/8.0,0,1)))
    if b==0: f=max(f,1.7*float(np.exp(-u/3.5)))
    return f
TH=np.array([rig2.bell_angle(pan(c))+free(c) for c in range(N)]); CL=np.array([clap(c) for c in range(N)])
# ---- ear and eardrum
M=rig2.M; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
EAR=((M[...,0]>140)&(M[...,1]<0.80*M[...,0])&(yy<820)&(xx>280)&(xx<960)).astype(np.float32); EAR=cv2.GaussianBlur(EAR,(0,0),6)
DRUM=cv2.GaussianBlur(rig2.disc((735,535),92).astype(np.float32),(0,0),8)
PINK=((M[...,0]>110)&(M[...,0]-M[...,1]>22)&(yy>1100)&(yy<1452)&(xx>330)&(xx<1060)).astype(np.float32)*rig2.SPR['PAN']
BRW=cv2.GaussianBlur(cv2.dilate(PINK,np.ones((25,25),np.uint8)),(0,0),14)
for q,sg in (((500,1130),80),(tuple(rig2.KP),70)): BRW=BRW*(1-np.exp(-((xx-q[0])**2+(yy-q[1])**2)/(2*sg*sg)))
rig2.BRW=BRW
GLOW=np.exp(-(((xx-690)/520)**2+((yy-1900)/620)**2))*(yy<2330)   # the bell's light on the brain's underside and the back wall
RIM=np.exp(-(((xx-684)/260)**2+((yy-2110)/150)**2))
def env(u,a,b,c,d): return float(np.clip((u-a)/(b-a),0,1)*np.clip((d-u)/(d-c),0,1))
# ---- rings of sound: three per strike, rising from the bell's mouth to the ear, growing and fading
SRC=np.array((684.,2120.)); DST=np.array((735.,560.))
def rings(img,c):
    lay=np.zeros((H,W),np.float32)
    for back in (0,1):                                    # the last bar's rings still travelling at the join
        b,u0=bu(c-back*BAR); u=u0+back*BAR; L=LVL[b]
        for k,t0 in enumerate((0.0,3.0,6.0)):
            age=u-t0
            if not 0<=age<=26: continue
            p=age/26.0; e=p*p*(3-2*p); cen=SRC+(DST-SRC)*e
            rx=(120+270*np.sin(np.pi*p*0.5)*(1-0.55*p))*(0.8+0.3*L); ry=rx*0.42
            a=min(age/2.0,1)*(1-p)**1.1*(1.0-0.22*k)*(0.45+0.6*L)
            cv2.ellipse(lay,(int(cen[0]),int(cen[1])),(int(rx),int(ry)),0,180,360,float(a),int(8+8*L),cv2.LINE_AA)
    glow=cv2.GaussianBlur(lay,(0,0),14)*1.3+cv2.GaussianBlur(lay,(0,0),3)
    gold=np.array([255,214,150],np.float32)
    return img+(gold-img*0.5)*np.clip(glow,0,0.95)[...,None]*0.9
def master_frame(c):
    b,u=bu(c); L=LVL[b]
    shv=9.0*L*np.exp(-((u-13)/5.0)**2)*np.sin(u*2.1)
    arr=env(u,21,24,26,31)*L                                   # the rings arrive: the eardrum is pushed in, the canal lights
    a_=pan(c); img,info=rig2.pose(a_,clap(c),press=max(float(np.clip(a_/3.5,0,1)),0.85*arr),free=free(c),swell=swell(c),shiver=shv)
    sh=env(u,20,23,26,30)*(0.5+0.5*np.sin(u*2.4))*(0.5+0.8*L)
    if sh>0: img=img*(1+0.10*sh*DRUM[...,None])
    fl=flush(c)
    if fl>0: img=img*(1-fl*EAR[...,None]*np.array([-0.12,0.09,0.09],np.float32))
    img=rings(img,c)
    if arr>0: img=img+(np.array([255,214,150],np.float32)-img*0.5)*(0.32*arr*DRUM)[...,None]
    if b==STALL:
        hold=float(np.clip((u-28)/8.0,0,1)*(1-np.clip((u-40)/4.5,0,1))); tr=0.5+0.5*np.sin(u*2.6)   # released fully into the bar line (was 40% left: a light jump at the join)
        img=img*(1-0.10*hold*(1-EAR[...,None]))*(1+0.06*hold*tr*DRUM[...,None])       # the niche dims, the eardrum trembles
    hit=L*float(np.interp(u,[0,1,2,3],[1.0,0.5,0.2,0.0])) if u<3 else 0.0     # the contact: the rim flashes (same values on whole frames)
    if hit: img=img*(1+0.55*hit*RIM[...,None])
    k=max(np.exp(-u/7.0)*L,((u-40)/5.0)*LVL[(b+1)%5] if u>40 else 0.0)
    img=np.clip(img*(1+0.04*k+0.30*k*GLOW[...,None]*np.array([1.0,0.78,0.48],np.float32)),0,255)
    d=7.0*L*np.exp(-u/2.5)                                                      # and the cabinet shakes
    if d>0.3:
        Mx=np.float32([[1,0,d*0.4*np.sin(u*2.6)],[0,1,d*np.sin(u*2.2+0.35)*(u/(u+0.5))]])   # zero on the strike frame: a shake starts on frame 1 (60 fps L1); img=cv2.warpAffine(img,Mx,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return img
# ---- layout to 1080x1920
S=0.70; OX=int(round((1080-W*S)/2)); OY=-30
def layout(img):
    small=cv2.resize(img,(int(round(W*S)),int(round(H*S))),interpolation=cv2.INTER_AREA)
    can=np.zeros((1920,1080,3),np.float32); h,w=small.shape[:2]
    y0=max(0,OY); sy0=y0-OY; hh=min(1920-y0,h-sy0)
    can[y0:y0+hh,OX:OX+w]=small[sy0:sy0+hh]
    can[:,:OX]=can[:,2*OX-1:OX-1:-1]; can[:,OX+w:]=can[:,OX+w-1:2*(OX+w)-1080-1:-1]      # the sides, mirrored
    b=y0+hh; can[b:]=can[2*b-1920-1:b-1][::-1] if 2*b-1920-1>0 else can[b-1]          # the base, mirrored
    return can
TITLE_X,TITLE_Y=688,172
def title_layer():
    ink=Image.new("L",(1080,1920),0); d=ImageDraw.Draw(ink)
    PT.tracked(d,(TITLE_X+4,TITLE_Y),"ECHO",PT.font(92,"Black"),255,0.12)
    PT.tracked(d,(TITLE_X,TITLE_Y+100),"CHAMBER",PT.font(56,"Bold"),255,0.07)
    I=np.asarray(ink,np.float32)/255
    r=np.random.default_rng(21); low=cv2.GaussianBlur(r.uniform(0,1,(1920,1080)).astype(np.float32),(0,0),9); low=(low-low.min())/(low.max()-low.min())
    fine=cv2.GaussianBlur(r.uniform(0,1,(1920,1080)).astype(np.float32),(0,0),1.3); fine=(fine-fine.min())/(fine.max()-fine.min())
    edge=cv2.GaussianBlur(I,(0,0),1.6); a=np.clip(cv2.GaussianBlur(I,(0,0),0.5)*1.05-0.55*np.clip(fine-0.62,0,1)*(1.25-edge),0,1)
    sh=lambda dx,dy,s_: cv2.GaussianBlur(np.roll(np.roll(I,dy,0),dx,1),(0,0),s_)
    col=np.array([210,186,137],np.float32)[None,None,:]*(0.94+0.12*low[...,None])
    under=[(sh(3,3,1.3)*0.85,np.array([28,18,9],np.float32)),(sh(-1,-1,0.6)*0.55,np.array([240,224,184],np.float32))]
    blk=np.zeros((1920,1080),np.float32); blk[TITLE_Y-20:TITLE_Y+180,TITLE_X-25:TITLE_X+372]=1; dark=cv2.GaussianBlur(blk,(0,0),40)[...,None]*0.40
    return a[...,None],col,under,dark
TA,TC,TU,TD=title_layer()
rng=np.random.default_rng(7); GR=cv2.GaussianBlur(rng.normal(0,1,(1920,1080)).astype(np.float32)*18,(0,0),0.7)
def finish(can):
    im=Image.fromarray(np.clip(can,0,255).astype(np.uint8)); o=np.asarray(im.filter(ImageFilter.UnsharpMask(1.1,90,2)),np.float32)
    o=o*(1-TD)
    for m,cc in TU: o=o*(1-m[...,None])+cc*m[...,None]
    o=o*(1-TA)+TC*TA+GR[...,None]*0.38
    return Image.fromarray(np.clip(o,0,255).astype(np.uint8))
if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True)
    HALF="--half" in sys.argv                                       # 60 fps: frame k is clock time k/2, same 225-frame clock
    for k in range(lo,hi):
        c=k/2.0 if HALF else k
        finish(layout(master_frame(c))).save(OUT+"/f_%03d.png"%k,compress_level=1)
        if k%15==0: print("frame",k,flush=True)
