"""NO SWEAT: register the Gemini edits to the master frames and build the closed eye.
Reads sources/cool_01.png .. cool_16.png and edits/ (eye_b.jpg; mid_4.jpg: halfway 05->09; rec_2.jpg, rec_4.jpg: 09->01; dust_2.png: the foreman dusts off his hands),
writes edits/*_reg.npy and check/closed_b.png. Affine ECC with the moving parts masked out of the fit."""
import os, numpy as np, cv2
from PIL import Image
os.makedirs('check',exist_ok=True)
L=lambda n: np.asarray(Image.open(f'sources/cool_{n:02d}.png').convert('RGB')).astype(np.float32)
g=lambda a: cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
def reg(path,M,mask):
    H,W=M.shape[:2]; E=np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    s=W/E.shape[1]; E0=cv2.resize(E,(W,int(round(E.shape[0]*s))),interpolation=cv2.INTER_AREA); Ep=np.zeros_like(M); h=min(H,E0.shape[0]); Ep[:h]=E0[:h]
    warp=np.eye(2,3,dtype=np.float32)
    cc,warp=cv2.findTransformECC(cv2.resize(g(M),(540,960)),cv2.resize(g(Ep),(540,960)),warp,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-6),cv2.resize(mask,(540,960)),5)
    warp[:,2]*=2; return cv2.warpAffine(Ep,warp,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP),cc
M1=L(1); H,W=M1.shape[:2]; yy,xx=np.mgrid[:H,:W]
m=np.ones((H,W),np.uint8); m[1150:1600,:]=0                                   # the eye left out of the fit
E,cc=reg('edits/eye_b.jpg',M1,m); print('eye_b',round(cc,3))
zone=cv2.GaussianBlur((((xx-560)/520.0)**2+((yy-1390)/215.0)**2<1).astype(np.float32),(0,0),18)[...,None]
ring=((cv2.GaussianBlur(zone[...,0],(0,0),30)>0.02)&(zone[...,0]<0.5)).astype(np.float32)[...,None]
lo=lambda I: cv2.GaussianBlur(I*ring,(0,0),40)/(cv2.GaussianBlur(ring[...,0],(0,0),40)[...,None]+1e-4)
C=M1*(1-zone)+E*(lo(M1)+1)/(lo(E)+1)*zone
Image.fromarray(np.clip(C,0,255).astype(np.uint8)).save('check/closed_b.png')
for name,ref,face_only in (('mid_4',5,False),('rec_2',9,True),('rec_4',9,True),('dust_2',1,True),('dust_3',1,True),('dust_apart','d2',True)):
    M=np.load('edits/dust_2_reg.npy').astype(np.float32) if ref=='d2' else L(ref)   # dust_apart is an edit of dust_2: register it to that m=np.ones((H,W),np.uint8); m[560:1110,:990]=0
    if face_only: m[:560]=0                                                     # one of them redrew the scalp with beads
    import glob; R,cc=reg(glob.glob(f'edits/{name}.*')[0],M,m); np.save(f'edits/{name}_reg.npy',R.astype(np.uint8)); print(name,round(cc,3))
