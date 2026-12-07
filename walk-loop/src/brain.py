# AUTOPILOT brain: edit 4's side-view brain set into walk_01's tray, a clean wall behind where walk_01's brain was,
# the empty tray's inside from edit 4 squeezed to walk_01's tray. put(lift, squash) draws it.
import numpy as np, cv2
from PIL import Image
from paths import data, build
S0=np.load(build('src.npy'),mmap_mode='r')[0].astype(np.float32); E=np.load(data('brainlift.npz'))['c5afc8c2'].astype(np.float32); m=(np.asarray(Image.open(data('brain_mask.png')))>127).astype(np.float32)
H,W=1920,1080; yy,xx=np.mgrid[:H,:W].astype(np.float32); B=S0
below=np.zeros((H,W),bool); below[199:,372:598]=True; below[:, :372]=False
reg=np.zeros((H,W),np.float32); reg[104:206,380:592]=1; reg=cv2.GaussianBlur(reg,(0,0),9)
src=cv2.warpAffine(B,np.float32([[1,0,-248],[0,1,-142]]),(W,H),borderMode=cv2.BORDER_REFLECT)        # plain wall right of the face, x 620-848, y 240-354
ring=((cv2.dilate((reg>0.05).astype(np.uint8),np.ones((61,61),np.uint8))>0)&(reg<0.05)&(B.mean(2)<70)).astype(np.float32)   # bare wall only: the arch's carving is not the wall's tone
lowB=cv2.GaussianBlur(B*ring[...,None],(0,0),45)/(cv2.GaussianBlur(ring,(0,0),45)[...,None]+1e-4)
lowS=cv2.GaussianBlur(src*ring[...,None],(0,0),45)/(cv2.GaussianBlur(ring,(0,0),45)[...,None]+1e-4)
_ws=(src.mean(2)<70).astype(np.float32)
lowS=cv2.GaussianBlur(src*(ring*_ws)[...,None],(0,0),45)/(cv2.GaussianBlur(ring*_ws,(0,0),45)[...,None]+1e-4)
clean=B*(1-reg[...,None])+src*(lowB+2)/(lowS+2)*reg[...,None]
clean[below]=B[below]
# the empty bowl seen just over its front rim: the back rim's lip catches the light, the inside darkens toward us
inside=np.zeros((H,W),np.float32); cv2.ellipse(inside,(485,200),(108,10),0,180,360,1,-1); inside=cv2.GaussianBlur(inside,(0,0),0.7)*(yy<199.5)
v=np.clip((yy-190)/10,0,1); u=(xx-485)/108
bowl=np.array([92.,64.,34.])[None,None,:]*(0.95-0.45*v)[...,None]*(1-0.25*u**2)[...,None]
lip=np.exp(-((yy-(200-10*np.sqrt(np.clip(1-u**2,0,1))))/1.3)**2)*(np.abs(u)<1)
bowl=bowl+np.array([95.,72.,40.])[None,None,:]*(lip*(0.6+0.4*np.clip(u+0.5,0,1)))[...,None]
grain=cv2.GaussianBlur(np.random.default_rng(2).normal(0,1,(H,W)).astype(np.float32),(0,0),1.2)
bowl=bowl*(1+0.06*grain)[...,None]
clean=clean*(1-inside[...,None])+bowl*inside[...,None]
trace=((B.mean(2)>55)&(yy<92)&(xx>440)&(xx<560)).astype(np.float32); trace=cv2.GaussianBlur(trace,(0,0),1.0)
ma=cv2.GaussianBlur(m,(0,0),0.9); SC=0.86; BX,BY=500,203
def put(base,lift,squash=0.0,tilt=0.0,dx=0.0):
    """base: the frame with the plate's brain area already cleaned (use CLEAN there); lift px up; squash >0 flattens"""
    sx=SC*(1+0.6*squash); sy=SC*(1-squash)
    M=cv2.getRotationMatrix2D((BX,BY),tilt,1.0); M=np.float32([[sx*M[0,0],sx*M[0,1],0],[sy*M[1,0],sy*M[1,1],0]])
    M[0,2]=485+dx-(M[0,0]*BX+M[0,1]*BY); M[1,2]=(222-lift)-(M[1,0]*BX+M[1,1]*BY)
    br=cv2.warpAffine(E,M,(W,H),flags=cv2.INTER_LINEAR); a=cv2.warpAffine(ma,M,(W,H))*(~below)          # the brain flies in front of the arch
    sh=cv2.GaussianBlur(inside*np.exp(-((xx-485)/80)**2),(0,0),4)*float(np.clip(1-lift/80,0.55,1))   # its shadow stays on the empty tray
    o=base*(1-0.45*sh[...,None]); return o*(1-a[...,None])+br*a[...,None]
