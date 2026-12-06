"""Register an edit of any crop or size onto a base frame by features (SIFT + RANSAC similarity), refine with ECC,
and save build/<name>_reg.npy. For edits that come back re-cropped (a 2:3 picture of a 9:16 frame).
Usage: reg_feat.py BASE_PNG EDIT [EDIT ...]"""
import os, sys, numpy as np, cv2
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
M=np.asarray(Image.open(sys.argv[1]).convert('RGB')); H,W=M.shape[:2]; g0=cv2.cvtColor(M,cv2.COLOR_RGB2GRAY)
sift=cv2.SIFT_create(6000); k0,d0=sift.detectAndCompute(g0,None)
for f in sys.argv[2:]:
    E=np.asarray(Image.open(f).convert('RGB')); g=cv2.cvtColor(E,cv2.COLOR_RGB2GRAY); k1,d1=sift.detectAndCompute(g,None)
    mt=[m for m,n in cv2.BFMatcher().knnMatch(d1,d0,k=2) if m.distance<0.7*n.distance]
    A,inl=cv2.estimateAffinePartial2D(np.float32([k1[m.queryIdx].pt for m in mt]),np.float32([k0[m.trainIdx].pt for m in mt]),method=cv2.RANSAC,ransacReprojThreshold=2.0)
    R=cv2.warpAffine(E,A,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    valid=cv2.warpAffine(np.ones(E.shape[:2],np.uint8),A,(W,H))
    try:
        w=np.eye(2,3,dtype=np.float32); s=4
        a=cv2.resize(g0,(W//s,H//s)).astype(np.float32); b=cv2.resize(cv2.cvtColor(R,cv2.COLOR_RGB2GRAY),(W//s,H//s)).astype(np.float32)
        _,w=cv2.findTransformECC(a,b,w,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6),cv2.resize(valid,(W//s,H//s)),5)
        w[:,2]*=s; R=cv2.warpAffine(R,w,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    except cv2.error as e: print('  ECC skipped',e)
    n=os.path.splitext(os.path.basename(f))[0]; np.save(f'build/{n}_reg.npy',R.astype(np.float32)); np.save(f'build/{n}_valid.npy',valid)
    sc=float(np.hypot(A[0,0],A[1,0])); d=np.abs(R.astype(np.float32)-M).mean(2)
    print(n,E.shape[:2],'scale %.3f shift (%.0f,%.0f) inliers %d/%d'%(sc,A[0,2],A[1,2],int(inl.sum()),len(mt)),'covers y %d-%d'%(np.where(valid.any(1))[0].min(),np.where(valid.any(1))[0].max()),
          '| diff: nose %.1f brain %.1f wall %.1f eye %.1f'%(d[480:600,800:960].mean(),d[200:400,150:600].mean(),d[900:1100,1000:1070].mean(),d[330:460,650:790].mean()))
