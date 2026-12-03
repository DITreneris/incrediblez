import sys, numpy as np, cv2
from PIL import Image
names=["master","empty_A","empty_B","pressed"]; P=sys.argv[1:5]; E1=sys.argv[5]
I=[np.asarray(Image.open(p).convert("RGB")) for p in P]
for n,i in zip(names,I): print("%-8s %dx%d"%(n,i.shape[1],i.shape[0]))
M=I[0]; H,W=M.shape[:2]; G=lambda a: cv2.cvtColor(a,cv2.COLOR_RGB2GRAY).astype(np.float32)/255
def ecc(src,mask):
    warp=np.eye(2,3,dtype=np.float32)
    try: _,warp=cv2.findTransformECC(G(M),G(src),warp,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6),mask,5)
    except cv2.error as e: print("ECC fail",e)
    return warp
def corr(a,b,box):
    x0,y0,x1,y1=box; a=G(a)[y0:y1,x0:x1]; b=G(b)[y0:y1,x0:x1]; a=a-a.mean(); b=b-b.mean(); return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()))
s=W/1080.0; sc=lambda b: tuple(int(v*s) for v in b)
Z={"cabinet top":(150,0,930,180),"left pillar":(0,300,110,1600),"ear":(260,80,700,560),"brain":(230,780,820,1060),"pulley":(840,440,1010,620),"base":(100,1700,980,1900)}
mask=np.zeros((H,W),np.uint8); mask[:]=255
for x0,y0,x1,y1 in [sc((280,640,1000,1700))]: mask[y0:y1,x0:x1]=0          # leave out the bell, rope, lever, linkage
for n,i in zip(names[1:],I[1:]):
    i=cv2.resize(i,(W,H),interpolation=cv2.INTER_LANCZOS4) if i.shape[:2]!=(H,W) else i
    raw={k:corr(M,i,sc(b)) for k,b in Z.items()}
    w=ecc(i,mask); al=cv2.warpAffine(i,w,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    alg={k:corr(M,al,sc(b)) for k,b in Z.items()}
    print("%-8s warp dx %.1f dy %.1f sx %.4f sy %.4f"%(n,w[0,2],w[1,2],w[0,0],w[1,1]))
    print("   raw   "+"  ".join("%s %.3f"%(k,v) for k,v in raw.items()))
    print("   align "+"  ".join("%s %.3f"%(k,v) for k,v in alg.items()))
    Image.fromarray(al).save("aligned_%s.png"%n)
# is the new master ear_01?
e1=np.asarray(Image.open(E1).convert("RGB")); m1=cv2.resize(M,(1080,1920),interpolation=cv2.INTER_AREA)
print("master vs ear_01 (1080): mean |diff| %.1f, corr cabinet top %.3f, ear %.3f"%(np.abs(m1.astype(float)-e1).mean(),corr(m1,e1,Z["cabinet top"]),corr(m1,e1,Z["ear"])))
