"""Stage A cut-outs from picture 1: the rider on his trolley, the empty glass, the cord path."""
import numpy as np, cv2
import os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); os.chdir(ROOT)
from PIL import Image
P=np.asarray(Image.open('sources/phone_01.png').convert('RGB')).astype(np.float32)
H,W=P.shape[:2]
# ---- rider + trolley: GrabCut inside the glass
x0,y0,x1,y1=22,688,140,905
bgr=cv2.cvtColor(P.astype(np.uint8),cv2.COLOR_RGB2BGR)
Z=np.array([[150,268],[118,322],[122,358],[72,420],[60,540],[44,590],[52,668],[205,684],[228,640],[232,590],[243,530],[248,478],[222,420],[240,378],[244,330],[208,300],[192,266]],np.float32)
RPOLY=(Z/2+np.array([0,560])).astype(np.int32)
pm=np.zeros((H,W),np.uint8); cv2.fillPoly(pm,[RPOLY],1)
mask=np.full((H,W),cv2.GC_BGD,np.uint8)
mask[cv2.dilate(pm,np.ones((9,9),np.uint8))>0]=cv2.GC_PR_BGD
mask[pm>0]=cv2.GC_PR_FGD
mask[cv2.erode(pm,np.ones((11,11),np.uint8))>0]=cv2.GC_FGD
bg=np.zeros((1,65)); fg=np.zeros((1,65))
cv2.grabCut(bgr,mask,None,bg,fg,6,cv2.GC_INIT_WITH_MASK)
RID=((mask==1)|(mask==3)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(RID); k=1+np.argmax(st[1:,4]); RID=(lab==k).astype(np.uint8)
RID=cv2.morphologyEx(RID,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
ys,xs=np.where(RID); print('rider bbox',xs.min(),ys.min(),xs.max(),ys.max(),RID.sum())
# ---- glass interior (tilted ellipse-ish): hand polygon from the zoom
GL=np.zeros((H,W),np.uint8)
poly=np.array([[60,648],[110,644],[140,660],[146,700],[140,800],[132,880],[118,905],[40,905],[22,880],[20,800],[25,720],[38,665]],np.int32)
cv2.fillPoly(GL,[poly],1)
# ---- empty glass: inpaint the rider, then put back glass texture from the empty top rows
hole=cv2.dilate(RID,np.ones((9,9),np.uint8))&GL
E=cv2.inpaint(P.astype(np.uint8),hole*255,9,cv2.INPAINT_TELEA).astype(np.float32)
# texture: column profile of the empty upper glass (rows 652-690), sheared with the capsule's tilt
prof=P[652:690].mean(0)                         # (W,3)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
mapx=xx+(yy-670)*0.075; mapy=np.zeros_like(yy)
base=cv2.remap(prof[None].repeat(1,0).astype(np.float32),mapx,mapy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
low=cv2.GaussianBlur(base,(0,0),9); det=base-low
Eb=cv2.GaussianBlur(E,(0,0),9)
rng=np.random.default_rng(3); nz=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.2)*3
fill=Eb+det*0.6+nz[...,None]
hs=cv2.GaussianBlur(hole.astype(np.float32),(0,0),3)[...,None]
EMPTY=P*(1-hs)+fill*hs
np.savez_compressed('build/cut.npz',RID=RID,GL=GL,EMPTY=EMPTY.astype(np.float32))
Image.fromarray(np.clip(EMPTY[560:990,0:170],0,255).astype(np.uint8)).resize((340,860)).save('/tmp/empty.png')
sp=P.copy(); sp[RID==0]*=0.25
Image.fromarray(np.clip(sp[640:920,0:160],0,255).astype(np.uint8)).resize((320,560)).save('/tmp/rider.png')
