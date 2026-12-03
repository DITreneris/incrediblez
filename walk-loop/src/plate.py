# AUTOPILOT plate: walk_01 with the legs, the chain and the belt's top run taken out, the wall behind rebuilt along its grain.
import numpy as np, cv2
from PIL import Image
from paths import data, build
from PIL import Image
S=np.load(build('src.npy')); B=S[0].astype(np.float32); H,W=1920,1080; yy,xx=np.mgrid[:H,:W].astype(np.float32)
lum=B.mean(2)
# legs below the hem, with their ivory bars, brass knees and cuffs
zone=(yy>978)&(yy<1376)&(xx>80)&(xx<700)
legs=(cv2.GaussianBlur(lum,(0,0),1.5)>58)&zone
legs=cv2.morphologyEx(legs.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(legs); keep=[i for i in range(1,n) if st[i,4]>3000]; legs=np.isin(lab,keep).astype(np.uint8)
# the chain: a band along its curve from the drum down to the sprocket (fitted to its beads)
CP=np.load(data('chain_poly.npy')); cx=np.polyval(CP,yy)-6
chain=((np.abs(xx-cx)<17)&(yy>860)&(yy<1445)).astype(np.uint8)
# the ivory bars between the drum and the hem, with their top pins: they move, so they leave the tunic
bars=np.zeros((H,W),np.uint8)
cv2.line(bars,(339,860),(326,996),1,28); cv2.line(bars,(462,860),(515,996),1,28)
cv2.circle(bars,(339,868),16,1,-1); cv2.circle(bars,(463,870),16,1,-1)
tunic=cv2.inpaint(B.astype(np.uint8),bars,7,cv2.INPAINT_TELEA).astype(np.float32)
hole=cv2.dilate(np.maximum(legs,chain*(yy>995)),np.ones((15,15),np.uint8))
hole[1350:1405,40:830]=1                      # the belt's top run is rebuilt as a strip anyway
hole=(hole>0)&(yy>978)
# wall: vertical grain, copied in 130-px blocks from the plain wall right of the chain (x 700-830), toned to the wall around the hole
srcx0,srcx1=752,832
fill=B.copy()
rng=np.random.default_rng(5)
for bx in range(40,760,110):
    off=0; flip=rng.random()<0.5
    blk=np.tile(B[:,srcx0:srcx1],(1,2,1))[:,rng.integers(0,40):][:,:110].copy()
    if flip: blk=blk[:,::-1]
    w=min(110,760-bx); fill[:,bx:bx+w]=blk[:,:w]
vis=((~hole)&(yy>900)&(yy<1360)&(xx>40)&(xx<840)).astype(np.float32)
lowB=cv2.GaussianBlur(B*vis[...,None],(0,0),55)/(cv2.GaussianBlur(vis,(0,0),55)[...,None]+1e-4)
lowF=cv2.GaussianBlur(fill,(0,0),55)
wall=fill*(lowB+3)/(lowF+3)
hm=cv2.GaussianBlur(hole.astype(np.float32),(0,0),3)[...,None]
base=B.copy(); bm=cv2.GaussianBlur(bars.astype(np.float32),(0,0),1.5)[...,None]; base=base*(1-bm)+tunic*bm
chm=cv2.GaussianBlur((chain*(yy<=995)).astype(np.uint8).astype(np.float32),(0,0),2)[...,None]
chfill=cv2.inpaint(base.astype(np.uint8),(chain*(yy<=1000)).astype(np.uint8),9,cv2.INPAINT_TELEA).astype(np.float32); base=base*(1-chm)+chfill*chm
plate=base*(1-hm)+wall*hm
np.save(build('legs_mask.npy'),legs); np.save(build('bars_mask.npy'),bars); np.save(build('chain_mask.npy'),chain); np.save(build('hole.npy'),hole)
np.save(build('plate_raw.npy'),plate.astype(np.float16))
if __name__=='__main__':
    Image.fromarray(np.clip(plate,0,255).astype(np.uint8)).crop((0,680,1080,1700)).resize((540,510)).save(build('check/plate.png'))
    o=B.copy(); o[legs>0]=o[legs>0]*0.4+np.array([0,200,0])*0.6; o[chain>0]=o[chain>0]*0.4+np.array([200,0,200])*0.6
    Image.fromarray(o.astype(np.uint8)).crop((0,680,1080,1700)).resize((540,510)).save(build('check/masks.png'))
