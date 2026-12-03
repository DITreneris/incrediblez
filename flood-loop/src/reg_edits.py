"""Register Gemini edits onto a chosen frame (ECC affine at quarter size, tone gain) and save build/<name>_reg.npy.
Usage: reg_edits.py BASE_PNG 'GLOB'"""
import os, sys, glob, numpy as np, cv2
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
M=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); H,W=M.shape[:2]
g0=cv2.cvtColor(M.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
Z={'wall':(20,40,200,300),'velvet':(300,1500,800,1900),'brain':(330,250,750,520),'eyes':(340,620,760,760),'nose_mouth':(420,760,680,960),'man':(60,900,260,1200)}
for f in sorted(glob.glob(sys.argv[2])):
    E=np.asarray(Image.open(f).convert('RGB')).astype(np.float32); h,w=E.shape[:2]
    E0=cv2.resize(E,(W,int(round(h*W/w))),interpolation=cv2.INTER_AREA)
    pad=(E0.shape[0]-H)//2; E1=E0[pad:pad+H] if pad>=0 else cv2.copyMakeBorder(E0,-pad,H-E0.shape[0]+pad,0,0,cv2.BORDER_REPLICATE)
    a=cv2.resize(g0,(W//4,H//4)); b=cv2.resize(cv2.cvtColor(np.clip(E1,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32),(W//4,H//4))
    Wm=np.eye(2,3,dtype=np.float32)
    _,Wm=cv2.findTransformECC(a,b,Wm,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-6),None,5)
    Wm[:,2]*=4
    R=cv2.warpAffine(E1,Wm,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    R=R*(M[200:1500].reshape(-1,3).mean(0)/R[200:1500].reshape(-1,3).mean(0))
    n=os.path.splitext(os.path.basename(f))[0]; np.save(f'build/{n}_reg.npy',R.astype(np.float32))
    print(n,(w,h),'scale %.3f'%np.sqrt(abs(np.linalg.det(Wm[:,:2]))),{k:round(float(np.abs(M[y0:y1,x0:x1]-R[y0:y1,x0:x1]).mean()),1) for k,(x0,y0,x1,y1) in Z.items()})
