# Bring generated edits of the peak frame (IMG_08) onto the frame itself: resize, affine by ECC on everything
# outside the window, one gain per channel measured outside the edit. A local gain turns the edit grey.
# Run from data/:  python3 ../src/register.py states closed=a.jpg horns=b.jpg   ->  states.npz
import sys, numpy as np, cv2
from PIL import Image
H,W=1920,1080; yy,xx=np.mgrid[:H,:W].astype(np.float32)
B8=np.load('src.npy')[7].astype(np.float32); win=(xx>400)&(xx<690)&(yy>760)&(yy<1400)
g=lambda a: cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
out={}
for kv in sys.argv[2:]:
    k,path=kv.split('=',1)
    a=np.asarray(Image.open(path).convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32)
    ref=cv2.resize(g(B8),(270,480)); cur=cv2.resize(g(a),(270,480)); m=cv2.resize((~win).astype(np.uint8),(270,480)); w=np.eye(2,3,dtype=np.float32)
    _,w=cv2.findTransformECC(ref,cur,w,cv2.MOTION_AFFINE,(3,300,1e-6),m,5); w[:,2]*=4
    al=cv2.warpAffine(a,w,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    gain=np.array([B8[...,i][~win].mean()/al[...,i][~win].mean() for i in range(3)]); al=np.clip(al*gain,0,255)
    A=g(al)-cv2.GaussianBlur(g(al),(0,0),12); R=g(B8)-cv2.GaussianBlur(g(B8),(0,0),12)
    print('%-8s shift (%.1f,%.1f) scale %.3f  structure outside the window %.3f'%(k,w[0,2],w[1,2],np.hypot(w[0,0],w[1,0]),np.corrcoef(A[~win],R[~win])[0,1]))
    out[k]=al.astype(np.uint8)
np.savez_compressed(sys.argv[1]+'.npz',**out)
