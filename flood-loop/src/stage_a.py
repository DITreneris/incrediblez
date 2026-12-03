"""WATERWORKS stage A: register the 16 frames onto frame 14 (calm), the static plate, cached in build/."""
import os, numpy as np, cv2
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REF=14
L=lambda i: np.asarray(Image.open(f'sources/flood_{i:02d}.png').convert('RGB')).astype(np.float32)
B=L(REF); H,W=B.shape[:2]; g0=cv2.resize(cv2.cvtColor(B.astype(np.uint8),cv2.COLOR_RGB2GRAY),(W//2,H//2)).astype(np.float32)
# register on what does not move: wall, velvet, ruff (masked)
m=np.zeros((H//2,W//2),np.uint8); m[:]=1; m[50:290,140:420]=0; m[300:620,30:430]=0; m[440:620,10:140]=0   # dome, face+basin, cavalier
os.makedirs('build/reg',exist_ok=True)
for i in range(1,17):
    F=L(i); g=cv2.resize(cv2.cvtColor(F.astype(np.uint8),cv2.COLOR_RGB2GRAY),(W//2,H//2)).astype(np.float32)
    Wm=np.eye(2,3,dtype=np.float32)
    _,Wm=cv2.findTransformECC(g0,g,Wm,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6),m,5)
    Wm[:,2]*=2
    R=cv2.warpAffine(F,Wm,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    Image.fromarray(np.clip(R,0,255).astype(np.uint8)).save(f'build/reg/r{i:02d}.png')
    print(i,'dx %.1f dy %.1f'%(Wm[0,2],Wm[1,2]))
