"""SELF-MADE MAN, stage A: clean plate, cut-outs of what moves, the master look, 16 stills.
   python3 stage_a.py OUT_DIR frame_01.png ... frame_16.png
Look picked 1 Dec: sharpen B as master, applied by zone (A = 0 %, C = 100 %):
small man 75, bowl and mechanism 65, glass 60, big face 40, clothes 35, wall 10.
One static zone map for the whole film; cut-outs carry their own strength."""
import os, sys, numpy as np, cv2
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fonts", "Cinzel.ttf")
from PIL import Image, ImageDraw, ImageFilter, ImageFont
OUT=sys.argv[1]; P=sys.argv[2:]
F=[np.asarray(Image.open(p).convert("RGB"),np.float32) for p in P]
H,W=F[0].shape[:2]
plate=np.median(np.stack([F[i] for i in (8,9,10,11)]),0)

# ---- brightness match every frame to the plate on still areas (frame 05 is 8 % hot)
STILL=[(220,1350,880,1800),(640,480,1000,900),(60,1100,300,1700)]
def gain(f):
    r=[np.median(plate[y0:y1,x0:x1])/max(np.median(f[y0:y1,x0:x1]),1) for x0,y0,x1,y1 in STILL]
    return float(np.median(r))
G=[gain(f) for f in F]; F=[np.clip(f*g,0,255) for f,g in zip(F,G)]
print("gains:", " ".join("%.3f"%g for g in G))

# ---- alpha of what moves: difference to the plate, only inside the two action zones
def zone(i):
    z=np.zeros((H,W),np.uint8)
    cv2.fillPoly(z,[np.array([(20,200),(335,200),(335,700),(20,700)],np.int32)],255)        # the arm's linkage
    cv2.fillPoly(z,[np.array([(200,200),(548,200),(548,372),(430,430),(200,430)],np.int32)],255)  # bowl, passenger, lips
    cv2.fillPoly(z,[np.array([(612,650),(830,650),(830,1070),(612,1070)],np.int32)],255)   # gears and crank: they turn in the sources
    if 4<=i<=7:                                                                           # frames 05-08: the passenger in the glass
        cv2.fillPoly(z,[np.array([(480,385),(650,385),(665,840),(455,840)],np.int32)],255)
    return z
def alpha(f,i):
    ZONE=zone(i)
    d=np.abs(f-plate).max(axis=2); d=cv2.GaussianBlur(d,(0,0),2.0)
    m=((d>17)&(ZONE>0)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
    keep=np.zeros_like(m)
    for k in range(1,n):
        if st[k,4]>=260: keep[lab==k]=1
    keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
    keep=cv2.dilate(keep,np.ones((7,7),np.uint8))
    return cv2.GaussianBlur(keep.astype(np.float32),(0,0),2.2)
A=[alpha(f,i) for i,f in enumerate(F)]
print("cut-out area px:", " ".join("%d"%(a>0.5).sum() for a in A))

# ---- the static zone map of sharpen strength t (0 = A light, 1 = C strong)
t=Image.new("L",(W,H),int(255*0.10)); d=ImageDraw.Draw(t)
d.polygon([(60,560),(330,470),(760,470),(1030,560),(1060,1920),(20,1920)],fill=int(255*0.35))     # robe, chair, hands
d.ellipse((440,95,790,440),fill=int(255*0.40))                                                   # big face
d.polygon([(40,230),(330,230),(330,1010),(240,1010),(40,640)],fill=int(255*0.65))                 # arm and pipe
d.ellipse((330,640,810,1110),fill=int(255*0.65))                                                 # boiler, gears
d.polygon([(495,395),(625,395),(640,800),(480,800)],fill=int(255*0.60))                           # glass tube
T=np.asarray(t.filter(ImageFilter.GaussianBlur(24)),np.float32)/255

# ---- plate polish: mouth depth a little darker (dark reds only), glass a little cooler than brass
pl=plate.copy()
mm=Image.new("L",(W,H),0); ImageDraw.Draw(mm).ellipse((462,268,540,352),fill=255)
mm=np.asarray(mm.filter(ImageFilter.GaussianBlur(7)),np.float32)/255
luma=pl.mean(axis=2); dark=np.clip((95-luma)/45,0,1)
pl*= (1-0.22*mm*dark)[...,None]
gm=Image.new("L",(W,H),0); ImageDraw.Draw(gm).polygon([(505,400),(615,400),(628,790),(492,790)],fill=255)
gm=(np.asarray(gm.filter(ImageFilter.GaussianBlur(9)),np.float32)/255)[...,None]
grey=pl.mean(axis=2,keepdims=True); cool=(grey+(pl-grey)*0.80)*np.array([0.985,1.0,1.03],np.float32)
cool=(cool-128)*1.08+128
pl=np.clip(pl*(1-gm*0.7)+cool*gm*0.7,0,255)
np.save(OUT+"/plate.npy",pl.astype(np.uint8))

CROP=(90,0,810,1280)
rng=np.random.default_rng(7); g=rng.normal(0,1,(1920,1080)).astype(np.float32)
g=cv2.GaussianBlur(g*18,(0,0),0.7)
c1=ImageFont.truetype(FONT,40); c2=ImageFont.truetype(FONT,86); c3=ImageFont.truetype(FONT,22)
for f in (c1,c2,c3):
    try: f.set_variation_by_name("Bold")
    except Exception: pass
def up(a,mode=Image.LANCZOS):
    return Image.fromarray(a).crop(CROP).resize((1080,1920),mode)
Tup=np.asarray(up((T*255).astype(np.uint8),Image.BILINEAR),np.float32)/255
def look(comp,a):
    """comp: 1080x1920 source-space composite; a: its cut-out alpha (the small man and bowl get 0.70)."""
    im=up(comp.astype(np.uint8))
    lo=np.asarray(im.filter(ImageFilter.UnsharpMask(1.0,60,2)),np.float32)
    hi=np.asarray(im.filter(ImageFilter.UnsharpMask(1.6,170,2)),np.float32)
    aa=np.asarray(up((a*255).astype(np.uint8),Image.BILINEAR),np.float32)/255
    tt=np.maximum(Tup,0.70*aa)[...,None]
    o=lo*(1-tt)+hi*tt+g[...,None]*(0.30+0.15*tt)
    return Image.fromarray(o.clip(0,255).astype(np.uint8))
def title(im):
    d=ImageDraw.Draw(im)
    for s,f,y,col in (("SELF-MADE",c1,58,(214,178,104)),("MAN",c2,96,(214,178,104)),("PROMPTANATOMY.APP",c3,196,(190,165,120))):
        d.text((72,y+2),s,font=f,fill=(20,14,8)); d.text((70,y),s,font=f,fill=col)
    return im
stills=[]
for i,(f,a) in enumerate(zip(F,A)):
    comp=pl*(1-a[...,None])+f*a[...,None]
    np.save(OUT+"/alpha_%02d.npy"%(i+1),(a*255).astype(np.uint8))
    s=title(look(comp,a)); s.save(OUT+"/still_%02d.png"%(i+1)); stills.append(s)
# boards
fb=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",18)
tw,th=270,480; S=Image.new("RGB",(8*(tw+6)+6,2*(th+30)+6),(16,13,10)); dd=ImageDraw.Draw(S)
for i,s in enumerate(stills):
    x=6+(i%8)*(tw+6); y=6+(i//8)*(th+30); S.paste(s.resize((tw,th),Image.LANCZOS),(x,y+24)); dd.text((x+2,y+2),"%02d"%(i+1),font=fb,fill=(232,200,140))
S.save(OUT+"/board_16_stills_270.jpg",quality=90)
# what was cut: the alpha shown in red over each frame, action zone only
box=(20,190,700,860); M=Image.new("RGB",(8*346,2*341),(0,0,0))
for i,(f,a) in enumerate(zip(F,A)):
    v=f.copy(); v[...,0]=np.clip(v[...,0]+a*110,0,255); v[...,1]*= (1-0.35*a); v[...,2]*=(1-0.35*a)
    M.paste(Image.fromarray(v.astype(np.uint8)).crop(box).resize((340,335),Image.LANCZOS),((i%8)*346+3,(i//8)*341+3))
M.save(OUT+"/board_cutout_masks.jpg",quality=88)
# seam: 16 against 01, action zone at 100 %
z=(130,330,790,800); Z=Image.new("RGB",(660*2+10,470),(16,13,10)); Z.paste(stills[15].crop(z),(0,0)); Z.paste(stills[0].crop(z),(670,0)); Z.save(OUT+"/seam_16_vs_01_100.png")
# residual boil: still areas between neighbours after compositing
comps=[pl*(1-a[...,None])+f*a[...,None] for f,a in zip(F,A)]
r=[float(np.abs(comps[i+1][1350:1800,220:880]-comps[i][1350:1800,220:880]).mean()) for i in range(15)]
print("robe step after compositing: max %.3f (was 2.5 median before)"%max(r))
