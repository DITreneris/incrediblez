"""SWEET TOOTH (taste loop), stage A: the plate and the parts, from picture 1 (the master) and its edits.
  picture 1: everything; the spoon, the crystal, the crown, the rod and the thread are cut out and the plate rebuilt
  picture 8: the crowned brain (crown pressed on, brain bulging), only inside the crown/brain zone
  edit C   : the curled tongue with the crystal, only inside the tongue zone
  edit 4   : the sugar bowl, only the bowl
python3 src/stage_a.py   ->  build/stageA.npz, build/dbg_*.jpg"""
import os, sys, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); os.chdir(ROOT)
rd=lambda p: cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB).astype(np.float32)
PL=rd('in/taste_01.png'); H,W=PL.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def rect(x0,y0,x1,y1): m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1; return m
def soft(m,s): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
def disc(c,r): return (((xx-c[0])**2+(yy-c[1])**2)<=r*r).astype(np.float32)
def band(pts,w):
    m=np.zeros((H,W),np.uint8); cv2.polylines(m,[np.int32(pts)],False,1,int(w)); return m.astype(np.float32)
def big(m):
    n,lb,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8))
    if n<2: return m
    k=1+int(np.argmax(st[1:,4])); return (lb==k).astype(np.float32)
def fill(m):
    cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); o=np.zeros((H,W),np.uint8); cv2.drawContours(o,cs,-1,1,-1); return o.astype(np.float32)
def grab(img,core,region,it=6,keep_big=True):
    m=np.full((H,W),cv2.GC_BGD,np.uint8); m[region>0]=cv2.GC_PR_BGD
    m[cv2.dilate(core.astype(np.uint8),np.ones((7,7),np.uint8))>0]=cv2.GC_PR_FGD
    m[cv2.erode(core.astype(np.uint8),np.ones((3,3),np.uint8))>0]=cv2.GC_FGD; m[region==0]=cv2.GC_BGD
    ys,xs=np.where(region>0); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    sub=m[y0:y1,x0:x1].copy(); bg=np.zeros((1,65)); fg=np.zeros((1,65))
    cv2.grabCut(np.clip(img[y0:y1,x0:x1],0,255).astype(np.uint8),sub,None,bg,fg,it,cv2.GC_INIT_WITH_MASK)
    out=np.zeros((H,W),np.float32); out[y0:y1,x0:x1]=((sub==cv2.GC_FGD)|(sub==cv2.GC_PR_FGD))
    out=cv2.morphologyEx(out.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)).astype(np.float32)
    return big(fill(out)) if keep_big else out
lum=lambda im: im@np.array([0.3,0.59,0.11],np.float32)
def reg(path,ref=PL):
    """an edit registered to the master (ECC affine on blurred grey)"""
    e=cv2.cvtColor(cv2.imread(path),cv2.COLOR_BGR2RGB); e=cv2.resize(e,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
    g=lambda a: cv2.GaussianBlur(lum(a),(0,0),3); Wm=np.eye(2,3,dtype=np.float32)
    _,Wm=cv2.findTransformECC(g(ref),g(e),Wm,cv2.MOTION_AFFINE,(3,200,1e-6))
    return cv2.warpAffine(e,Wm,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
def tone(src,ref,m):
    """match mean and spread per channel of src to ref over the ring around mask m"""
    ring=(cv2.dilate(m.astype(np.uint8),np.ones((41,41),np.uint8))-cv2.dilate(m.astype(np.uint8),np.ones((9,9),np.uint8)))>0
    a,b=src[ring],ref[ring]; return (src-a.mean(0))*(b.std(0)/(a.std(0)+1e-3))+b.mean(0)

# ---------------- key points (master pixels)
HINGE=np.array([968.,862.])          # the spoon's pivot knob
BOWLC=np.array([642.,975.])          # centre of the spoon's bowl
ARM_EYE=np.array([296.,368.]); ARM_PIV=np.array([497.,358.]); ROD_X=566
PUL1=np.array([189.,557.]); PUL2=np.array([179.,883.]); LEV_RING=np.array([232.,1184.])
# ---------------- the spoon (with its crystal) and the crystal alone
sp_core=np.maximum(band([(955,866),(890,895),(800,925),(720,950)],5),disc(BOWLC,22))
sp_reg=np.maximum(band([(985,856),(890,892),(800,922),(700,950)],34),cv2.dilate(disc(BOWLC,58),np.ones((3,3),np.uint8)))*(1-rect(978,800,1030,930))
sp_band=np.maximum(band([(992,850),(900,872),(800,905),(700,945)],70),cv2.dilate(disc(BOWLC,66),np.ones((3,3),np.uint8)))*(1-rect(978,800,1030,930))*(yy<1018)
SPOON=(lum(PL)>72).astype(np.float32)*sp_band
SPOON=fill(big(cv2.morphologyEx(SPOON.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)).astype(np.float32)))
SPOON=np.maximum(SPOON,grab(PL,sp_core,sp_reg))
CRYS=((lum(PL)>150)&(PL[...,2]>140)).astype(np.float32)*rect(600,925,690,985); CRYS=big(cv2.morphologyEx(CRYS.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)))
SPOON=np.maximum(SPOON,CRYS)
# ---------------- the crown and the rod above it
gold=((PL[...,0]>110)&(PL[...,0]-PL[...,2]>45)).astype(np.float32)
cr_reg=rect(405,452,655,600); cr_core=gold*rect(425,470,635,590)
CROWN=grab(PL,cr_core,cr_reg)
crl=(lum(PL)>60).astype(np.float32)*cr_reg
CROWN=fill(big(cv2.morphologyEx(np.maximum(CROWN,crl).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)).astype(np.float32)))
ROD=rect(ROD_X-5,376,ROD_X+6,470)                          # the visible rod between the arm and the crown
# ---------------- the thread (red), over the wall, the pulleys and the column
red=((PL[...,0]-0.5*(PL[...,1]+PL[...,2]))>38).astype(np.float32)
th_reg=band([tuple(ARM_EYE),(240,460),tuple(PUL1+[-18,8]),(172,700),tuple(PUL2+[-6,0]),(205,1050),tuple(LEV_RING)],18)
THREAD=cv2.dilate((red*th_reg).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32)
# ---------------- the plate: the moving parts removed, rebuilt from the wall's own texture
def shadowed(m,dx,dy,k): return cv2.dilate(np.maximum(m,np.roll(np.roll(m,dy,0),dx,1)),np.ones((k,k),np.uint8)).astype(np.float32)
moving=np.maximum.reduce([shadowed(SPOON,-4,10,9),shadowed(CROWN,-3,8,9),cv2.dilate(ROD.astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32),THREAD])
moving=moving*(1-disc(HINGE,16))                         # the pivot knob stays
p8=np.clip(PL,0,255).astype(np.uint8)
inp=cv2.inpaint(p8,moving.astype(np.uint8),9,cv2.INPAINT_TELEA).astype(np.float32)
# the back wall's grain: high-pass from a clean patch of wall, tiled
# clean wall: no spoon, no crown (a patch with the spoon in it tiled a ghost handle)
patch=PL[600:840,690:920]; gr=patch-cv2.GaussianBlur(patch,(0,0),3)
reps=np.tile(gr,(H//gr.shape[0]+1,W//gr.shape[1]+1,1))[:H,:W]
UNDER=PL*(1-moving[...,None])+(inp+reps*0.9)*moving[...,None]
# the rod's top part stays (the sleeve of the telescope): restore it from the master
SLEEVE=rect(ROD_X-5,376,ROD_X+6,404)
UNDER=UNDER*(1-SLEEVE[...,None])+PL*SLEEVE[...,None]

# ---------------- picture 8: the crowned brain (zone), tone-matched
P8=rd('in/taste_08.png')
CZ=soft(np.maximum(rect(405,440,660,812),0)*(1-rect(ROD_X-7,0,ROD_X+8,404)),6)  # crown, brain, collar; not the arm
CROWNED=tone(P8,PL,CZ>0.5)
# ---------------- edit C: the curled tongue
EC=reg('edits/curl_C.jpg')
pink=((EC[...,0]>120)&(EC[...,0]-EC[...,2]>45)&(EC[...,1]<150)).astype(np.float32)
pinkM=((PL[...,0]>120)&(PL[...,0]-PL[...,2]>45)&(PL[...,1]<150)).astype(np.float32)
tz=rect(320,1000,800,1400)
def blob(m):
    m=cv2.morphologyEx((m*tz).astype(np.uint8),cv2.MORPH_OPEN,np.ones((15,15),np.uint8))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((21,21),np.uint8)); return fill(big(m.astype(np.float32)))
TONGUE_M=blob(pinkM); TONGUE_C=blob(pink)
TZ=soft(cv2.dilate(np.maximum(TONGUE_M,TONGUE_C).astype(np.uint8),np.ones((21,21),np.uint8)),6)
# the crystal of edit C rides inside the zone; the empty spoon of C is kept out (ours is drawn on top)
# edit C's own spoon rests on the tongue's top right: keep it out of the zone (ours is drawn on top)
csp=((lum(EC)>85)&(np.abs(EC[...,0]-EC[...,2])<70)).astype(np.float32)*rect(560,960,905,1052)
csp=cv2.dilate(cv2.morphologyEx(csp.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)),np.ones((11,11),np.uint8)).astype(np.float32)
TZ=TZ*(1-soft(csp,3))
CURL=tone(EC,PL,TZ>0.5)
# ---------------- edit 4: the sugar bowl
E4=reg('edits/bowl_4.jpg')
bw_reg=rect(680,1128,1008,1382); bw_core=((lum(E4)>120)&(np.abs(E4[...,0]-E4[...,2])<60)).astype(np.float32)*rect(745,1140,935,1365)
dd=cv2.GaussianBlur(np.abs(E4-PL).mean(2),(0,0),2)
pink4=((E4[...,0]>120)&(E4[...,0]-E4[...,2]>45)&(E4[...,1]<150)).astype(np.float32)
BOWL=fill(big(cv2.morphologyEx(((dd>22)*bw_reg*(1-pink4)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)).astype(np.float32)))
BOWL=grab(E4,cv2.erode(BOWL.astype(np.uint8),np.ones((15,15),np.uint8)).astype(np.float32),cv2.dilate(BOWL.astype(np.uint8),np.ones((25,25),np.uint8)).astype(np.float32)*bw_reg)
# silver bowl on a silver plate: colour and difference cannot separate them, so its outline is traced from the grid
BPOLY=[(760,1150),(800,1135),(870,1135),(920,1155),(928,1175),(995,1180),(1001,1212),(986,1270),(945,1300),(905,1320),(868,1334),
       (905,1346),(911,1373),(774,1373),(779,1346),(816,1334),(780,1320),(745,1300),(700,1266),(687,1206),(700,1186),(750,1175)]
_b=np.zeros((H,W),np.uint8); cv2.fillPoly(_b,[np.int32(BPOLY)],1); BOWL=_b.astype(np.float32)
BOWL_A=soft(BOWL,1.4)
# its shadow on the shelf: the darker band under it in the edit, kept with a soft edge
SHB=soft(rect(700,1355,1000,1392),6)*np.clip((lum(PL)-lum(E4))/40,0,1)
BOWL_FRONT=BOWL*(yy>1175)                                  # in front of the spoon when it dips in
np.savez_compressed('build/stageA.npz',PL=PL,UNDER=UNDER,SPOON=SPOON,CRYS=CRYS,CROWN=CROWN,ROD=ROD,THREAD=THREAD,
    CROWNED=CROWNED,CZ=CZ,CURL=CURL,TZ=TZ,E4=E4,BOWL_A=BOWL_A,BOWL_FRONT=BOWL_FRONT,SHB=SHB,
    HINGE=HINGE,BOWLC=BOWLC,ARM_EYE=ARM_EYE,ARM_PIV=ARM_PIV,PUL1=PUL1,PUL2=PUL2,LEV_RING=LEV_RING)
# ---------------- debug
dbg=PL.copy()
for m,c in ((SPOON,(0,255,255)),(CRYS,(255,255,255)),(CROWN,(255,0,255)),(ROD,(0,0,255)),(THREAD,(0,255,0)),(BOWL,(255,128,0)),(TONGUE_C,(255,0,0)),(TONGUE_M,(255,255,0))):
    e=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0; dbg[e]=c
cv2.imwrite('build/dbg_masks.jpg',cv2.cvtColor(np.clip(dbg[300:1420,100:1060],0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,88])
cv2.imwrite('build/dbg_under.jpg',cv2.cvtColor(np.clip(UNDER[300:1420,100:1060],0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,88])
print('spoon px',int(SPOON.sum()),'crystal',int(CRYS.sum()),'crown',int(CROWN.sum()),'thread',int(THREAD.sum()),'bowl',int(BOWL.sum()))
