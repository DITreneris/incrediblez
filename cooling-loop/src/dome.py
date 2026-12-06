# Take the lookout's porthole out of the plate: skin copied from the scalp to its left along the window's lip, its holes filled first
import os, numpy as np, cv2
from PIL import Image
M=np.asarray(Image.open('sources/cool_01.png').convert('RGB')).astype(np.float32); H,W=M.shape[:2]
yy,xx=np.mgrid[:H,:W].astype(np.float32)
hol=np.load('src/holes.npy')
hm=np.zeros((H,W),np.uint8)
for x,y,r in hol: cv2.circle(hm,(int(x),int(y)),int(r+7),1,-1)

clean=cv2.inpaint(np.clip(M,0,255).astype(np.uint8),hm,6,cv2.INPAINT_TELEA).astype(np.float32)      # the scalp without its outlets
src=cv2.warpAffine(clean,np.float32([[1,0,-185],[0,1,-25]]),(W,H),borderMode=cv2.BORDER_REFLECT)    # from the right, along the lip
hole=np.zeros((H,W),np.uint8); cv2.ellipse(hole,(524,400),(90,82),0,0,360,1,-1); cv2.ellipse(hole,(524,462),(122,40),0,0,360,1,-1)
z=cv2.GaussianBlur(hole.astype(np.float32),(0,0),6)[...,None]
ring=((cv2.dilate(hole,np.ones((51,51),np.uint8))>0)&(hole==0)&(hm==0)).astype(np.float32)[...,None]
lo=lambda I: cv2.GaussianBlur(I*ring,(0,0),28)/(cv2.GaussianBlur(ring[...,0],(0,0),28)[...,None]+1e-4)
fill=src                                    # the skin to the right is the same skin; toning pulled the collar's shadow in
out=M*(1-z)+fill*z
os.makedirs('build',exist_ok=True); np.save('build/dome_fill.npy',np.concatenate([out,z],2).astype(np.float16))
os.makedirs('check',exist_ok=True); Image.fromarray(np.clip(out,0,255).astype(np.uint8)).crop((300,250,760,620)).save('check/dome_gone.png')
