"""NO SWEAT: find the brass sweat outlets on the scalp of cool_01 (dark centres darker than the skin round them).
Writes src/holes.npy (x, y, r); that file is tracked, so this only documents how it was made."""
import numpy as np, cv2
from PIL import Image
M=np.asarray(Image.open('sources/cool_01.png').convert('RGB')); H,W=M.shape[:2]
f=M.astype(int); teal=(f[...,1]>f[...,0]-5)&(f[...,2]>f[...,0]-10)
head=cv2.erode((~teal).astype(np.uint8),np.ones((25,25),np.uint8))
g=cv2.GaussianBlur(cv2.cvtColor(M,cv2.COLOR_RGB2GRAY),(0,0),1.5); loc=cv2.GaussianBlur(g.astype(np.float32),(0,0),12)
yy,xx=np.mgrid[:H,:W]; dark=((g<loc-28)&(head>0)).astype(np.uint8); dark[yy>=420]=0; dark[(xx>420)&(xx<600)&(yy>300)]=0
dark=cv2.morphologyEx(dark,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
n,lab,st,cen=cv2.connectedComponentsWithStats(dark)
np.save('src/holes.npy',np.array([(cx,cy,max(st[i,2],st[i,3])/2) for i,(cx,cy) in enumerate(cen) if i>0 and 12<st[i,4]<900]))
