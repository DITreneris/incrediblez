# v03c: gentle peristaltic pulse travelling down the tube, brain -> eye, 5 waves per loop (one per bar)
import numpy as np, cv2, sys, os
from scipy import ndimage as ndi
from PIL import Image
H,W=1920,1080; N=225
yy,xx=np.mgrid[:H,:W].astype(np.float32)
I1=np.load('data/keys.npz')['01'].astype(np.float32)
R_,G_,B_=I1[...,0],I1[...,1],I1[...,2]
m=(R_>62)&(B_/(R_+1)>0.44)&(xx>50)&(xx<480)&(yy>430)&(yy<890)&(np.hypot(xx-475,yy-796)>250)
m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(m); m=(lab==1+st[1:,4].argmax())
# arc length s: geodesic distance inside the tube from its top end
s=np.full((H,W),-1,np.float32); top=m&(yy<=yy[m].min()+3); front=top.copy(); s[front]=0; k=np.ones((3,3),np.uint8); i=0
while True:
    i+=1; nf=cv2.dilate(front.astype(np.uint8),k).astype(bool)&m&(s<0)
    if not nf.any(): break
    s[nf]=i; front=nf
smax=s.max()
din=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5); dout,idx=ndi.distance_transform_edt(~m,return_indices=True)
sd=cv2.GaussianBlur(din-dout.astype(np.float32),(0,0),3)
gx=cv2.Sobel(sd,cv2.CV_32F,1,0,ksize=5); gy=cv2.Sobel(sd,cv2.CV_32F,0,1,ksize=5); g=np.hypot(gx,gy)+1e-4
ux,uy=-gx/g,-gy/g                                   # unit vector pointing away from the centreline
Rr=float(np.percentile(din[m],97)); r=np.clip(Rr-sd,0,None)
s_all=cv2.GaussianBlur(s[idx[0],idx[1]],(0,0),4)    # arc length extended to nearby background
fall=np.clip(1-(r-Rr)/(1.3*Rr),0,1); fall=fall*fall*(3-2*fall)
env=np.clip(s_all/40,0,1)*np.clip((smax-s_all)/110,0,1); env=env*env*(3-2*env)   # no pulse at the brain joint or the brass fitting
amp=np.minimum(r,Rr)*fall*env
LAM=260.0; A=0.14
print('tube px',int(m.sum()),'length',int(smax),'radius %.1f'%Rr,'max shift px %.2f'%(A*Rr))
if __name__=='__main__':
    if sys.argv[1]=='mask':
        v=I1[380:920,40:580].copy(); v[m[380:920,40:580]]=v[m[380:920,40:580]]*.5+np.array([0,255,0])*.5
        Image.fromarray(v.astype(np.uint8)).save('build/_tubemask.png'); sys.exit()
    os.makedirs('build/out3e',exist_ok=True)
    for c in [int(x) for x in sys.argv[1:]]:
        f=np.asarray(Image.open(f'build/out3b/f{c:03d}.png'))
        w=np.sin(2*np.pi*(5*c/N + s_all/LAM)); a=A*w   # bulge runs from the eye up to the brain; 5 whole cycles per loop
        d=amp*a
        o=cv2.remap(f,xx-ux*d,yy-uy*d,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        gl=(1+0.07*np.clip(w,0,1)*env*np.clip(sd/6,0,1))[...,None]   # the crest is a touch brighter: reads as energy moving up
        o=np.clip(o.astype(np.float32)*gl,0,255).astype(np.uint8)
        Image.fromarray(o).save(f'build/out3e/f{c:03d}.png')
