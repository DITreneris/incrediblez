"""Motion strips: the whole loop at 10 fps (every third frame), and every frame of the blast and of the landing over the seam."""
import os,sys,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import frame as Fr
from PIL import Image
def sheet(frames,cols,crop,w,name):
    x0,y0,x1,y1=crop; t=[]
    for c in frames:
        a=cv2.resize(Fr.frame(c)[y0:y1,x0:x1],(w,int(w*(y1-y0)/(x1-x0))),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8).copy()
        cv2.putText(a,str(c),(4,18),0,.55,(255,255,255),2); t.append(a)
    while len(t)%cols: t.append(np.zeros_like(t[0]))
    Image.fromarray(np.vstack([np.hstack(t[i:i+cols]) for i in range(0,len(t),cols)])).save('build/'+name,quality=86)
which=sys.argv[1] if len(sys.argv)>1 else 'all'
if which in('all','loop'): sheet(range(0,225,3),15,(0,240,1080,1680),150,'strip_loop.jpg')
if which in('all','blast'): sheet(range(144,170),13,(60,380,1080,1260),190,'strip_blast.jpg')
if which in('all','land'): sheet(list(range(196,225))+[0,1,2,3,4,5],12,(560,380,1080,1260),150,'strip_land.jpg')
