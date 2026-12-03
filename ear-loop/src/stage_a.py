"""ECHO CHAMBER, stage A (master space 1449x2576): plate, bell+lever sprite, static post+yoke, rope, pressed linkage.
   python3 stage_a.py MASTER EMPTY_A PRESSED OUTDIR"""
import sys, numpy as np, cv2
from PIL import Image
M=np.asarray(Image.open(sys.argv[1]).convert("RGB"),np.float32); H,W=M.shape[:2]
def load_aligned(p):
    a=np.asarray(Image.open(p).convert("RGB"))
    if a.shape[:2]!=(H,W): a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4)
    g=lambda x: cv2.cvtColor(x.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    m=np.full((H,W),255,np.uint8); m[850:2450,380:1320]=0
    w=np.eye(2,3,dtype=np.float32); _,w=cv2.findTransformECC(g(M),g(a),w,cv2.MOTION_AFFINE,(3,200,1e-6),m,5)
    return cv2.warpAffine(a,w,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
E=load_aligned(sys.argv[2]); Pp=load_aligned(sys.argv[3]); OUT=sys.argv[4]
def poly(pts):
    z=np.zeros((H,W),np.uint8); cv2.fillPoly(z,[np.array(pts,np.int32)],1); return z
soft=lambda m,s: cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
# tone match the edit to the master on the back wall around the bell
wall=poly([(300,1700),(440,1700),(440,2300),(300,2300)])|poly([(960,1950),(1140,1950),(1140,2300),(960,2300)])
for c in range(3):
    a=M[...,c][wall>0]; b=E[...,c][wall>0]; E[...,c]=(E[...,c]-b.mean())*(a.std()/max(b.std(),1))+a.mean()
d=cv2.GaussianBlur(np.abs(M-E).max(axis=2),(0,0),1.5)
def band(p0,p1,w):
    z=np.zeros((H,W),np.uint8); cv2.line(z,tuple(map(int,p0)),tuple(map(int,p1)),1,w); return z
KNOT_PAN=(1003,1462); PUL=(1213,722); PUL_R=46; KNOT_LEV=(1208,1832); AXLE=(690,1842); HUB=(925,1856)
ZR=band(KNOT_PAN,(PUL[0]-PUL_R,PUL[1]+8),60)|band((PUL[0]+PUL_R-6,PUL[1]+10),KNOT_LEV,56)
cv2.circle(ZR,PUL,PUL_R+22,1,-1); ZR[:PUL[1]-PUL_R-20]=0
ZB=poly([(430,1690),(1250,1690),(1250,1905),(930,1905),(930,2268),(430,2268)])
STATIC=poly([(640,1560),(745,1560),(745,1715),(905,1715),(905,1875),(845,1875),(845,1765),(535,1765),(535,1875),(455,1875),(455,1715),(640,1715)])
moving=((d>14)&((ZB>0)|(ZR>0))).astype(np.uint8)
moving=cv2.morphologyEx(moving,cv2.MORPH_CLOSE,np.ones((11,11),np.uint8)); moving=cv2.dilate(moving,np.ones((15,15),np.uint8))
pulley=np.zeros((H,W),np.uint8); cv2.circle(pulley,PUL,PUL_R-4,1,-1); moving[pulley>0]=0          # the pulley wheel stays from the master
# low-frequency correction: the edit is darker where the bell stood; carry the master's tone into the hole
lo=lambda x: cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),3),(W,H))
corr=lo(M)-lo(E); hs=cv2.resize(cv2.dilate(moving,np.ones((61,61),np.uint8)),(W//8,H//8),interpolation=cv2.INTER_NEAREST)
cs=cv2.resize(corr,(W//8,H//8),interpolation=cv2.INTER_AREA)
for c in range(3):
    ch=cs[...,c]; off=ch.min(); u8=np.clip((ch-off)*2,0,255).astype(np.uint8)
    cs[...,c]=cv2.inpaint(u8,hs,9,cv2.INPAINT_TELEA).astype(np.float32)/2+off
E2=E+cv2.GaussianBlur(cv2.resize(cs,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),12)
hole=soft(moving,5)[...,None]
plate=M*(1-hole)+E2*hole
st=soft(STATIC*(d>6),1.5)[...,None]; plate=plate*(1-st)+M*st
# bell sprite: the convex hull of the bell body, plus the lever by its difference
body=((d>14)&(poly([(440,1740),(930,1740),(930,2268),(440,2268)])>0)&(STATIC==0)).astype(np.uint8)
body=cv2.morphologyEx(body,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
n,lab,s_,_=cv2.connectedComponentsWithStats(body,8); k=1+int(np.argmax(s_[1:,4])); pts=np.column_stack(np.where(lab==k))[:,::-1]
rim=cv2.ellipse2Poly((684,2132),(224,30),0,0,360,8); pts=np.vstack([pts,rim])
hull=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(hull,cv2.convexHull(pts.astype(np.int32)),1)
lev=((d>14)&(poly([(880,1790),(1240,1790),(1240,1900),(880,1900)])>0)).astype(np.uint8)
lev=cv2.morphologyEx(lev,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
keep=np.maximum(hull,lev); keep[STATIC>0]=np.maximum(keep[STATIC>0],0)
bell_a=soft(keep,1.2)
clap=np.zeros((H,W),np.uint8); cv2.ellipse(clap,(684,2178),(34,48),0,0,360,1,-1); clap[:2128]=0
clap_a=soft(clap,1.2)
# pressed linkage: what changed in the linkage zone
ZL=poly([(430,520),(860,520),(860,700),(700,980),(640,1200),(420,1200)])
dl=cv2.GaussianBlur(np.abs(M-Pp).max(axis=2),(0,0),1.5); link=((dl>16)&(ZL>0)).astype(np.uint8)
link=cv2.dilate(cv2.morphologyEx(link,cv2.MORPH_CLOSE,np.ones((13,13),np.uint8)),np.ones((9,9),np.uint8)); link_a=soft(link,3)
np.savez_compressed(OUT+"/stageA.npz",static_a=(soft(STATIC,1.2)*255).astype(np.uint8),clap_a=(clap_a*255).astype(np.uint8),plate=plate.astype(np.uint8),bell=M.astype(np.uint8),bell_a=(bell_a*255).astype(np.uint8),pressed=Pp.astype(np.uint8),link_a=(link_a*255).astype(np.uint8),master=M.astype(np.uint8))
print("bell sprite px %d, linkage px %d"%((bell_a>0.5).sum(),(link_a>0.5).sum()))
