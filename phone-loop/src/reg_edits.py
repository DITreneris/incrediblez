"""Register the Gemini bareheaded edits onto picture 1 and measure what else changed."""
import os, sys, glob, numpy as np, cv2
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.dirname(HERE))
M=np.asarray(Image.open('sources/phone_01.png').convert('RGB')).astype(np.float32); H,W=M.shape[:2]
g0=cv2.cvtColor(M.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
ZONES={'wall':(960,1500,1080,1560),'face':(560,620,860,860),'parlour':(380,240,900,540),'phone':(240,1100,460,1600),'horn':(450,980,700,1300),'window':(10,640,150,920),'table':(0,1560,1080,1720)}
HEAD=(700,1120,820,1230)          # his hat and head in picture 1
out=[]
for f in sorted(glob.glob(sys.argv[1] if len(sys.argv)>1 else 'sources/hat_edits/bare_*.jpg')):
    ext=os.path.splitext(f)[1]
    E=np.asarray(Image.open(f).convert('RGB')).astype(np.float32); h,w=E.shape[:2]
    E0=cv2.resize(E,(W,int(round(h*W/w))),interpolation=cv2.INTER_AREA)
    # pad/crop to master height centred, then ECC affine at quarter size
    pad=(E0.shape[0]-H)//2; E1=E0[pad:pad+H] if pad>=0 else cv2.copyMakeBorder(E0,-pad,H-E0.shape[0]+pad,0,0,cv2.BORDER_REPLICATE)
    a=cv2.resize(g0,(W//4,H//4)); b=cv2.resize(cv2.cvtColor(E1.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32),(W//4,H//4))
    Wm=np.eye(2,3,dtype=np.float32)
    _,Wm=cv2.findTransformECC(a,b,Wm,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-6),None,5)
    Wm[:,2]*=4
    R=cv2.warpAffine(E1,Wm,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    # tone match on the wall+face (gain per channel)
    zs=[ZONES[k] for k in ('wall','face','table')]
    num=sum(M[y0:y1,x0:x1].reshape(-1,3).mean(0) for x0,y0,x1,y1 in zs); den=sum(R[y0:y1,x0:x1].reshape(-1,3).mean(0) for x0,y0,x1,y1 in zs)
    R=R*(num/den)
    d={k:float(np.abs(M[y0:y1,x0:x1]-R[y0:y1,x0:x1]).mean()) for k,(x0,y0,x1,y1) in ZONES.items()}
    x0,y0,x1,y1=HEAD; dh=float(np.abs(M[y0:y1,x0:x1]-R[y0:y1,x0:x1]).mean())
    n=os.path.splitext(os.path.basename(f))[0]; np.save(f'build/{n}_reg.npy',R.astype(np.float32))
    print(n,(w,h),'scale %.3f'%np.sqrt(abs(np.linalg.det(Wm[:,:2]))),'zones',{k:round(v,1) for k,v in d.items()},'head %.1f'%dh)
