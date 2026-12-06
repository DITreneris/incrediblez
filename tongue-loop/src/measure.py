"""First measurements: step between neighbours, the join, still areas, brightness, and where each frame differs."""
import numpy as np, cv2, glob
fs=sorted(glob.glob('sources/tongue_*.png')); F=[cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB).astype(np.float32) for f in fs]
sm=lambda a: cv2.resize(a,(266,266),interpolation=cv2.INTER_AREA)
S=[sm(a) for a in F]; N=len(S)
st=[np.abs(S[(i+1)%N]-S[i]).mean() for i in range(N)]
print('steps', ' '.join('%.1f'%x for x in st[:-1]), '| join 16->1 %.1f'%st[-1])
med=np.median(np.stack(F),0)
zones={'wall (right, y1150-1500)':(830,1150,1060,1500),'velvet (y1800-1900)':(100,1800,600,1900),'face (nose, eye)':(650,300,950,600),
       'brain+operator':(110,190,650,580),'musicians':(80,710,600,980),'baton+tongue+lips':(600,690,960,1000),'larynx':(330,1080,600,1300),'bellows':(60,1260,780,1660)}
for n,(x0,y0,x1,y1) in zones.items():
    v=[np.abs(a[y0:y1,x0:x1]-med[y0:y1,x0:x1]).mean() for a in F]
    print('%-26s median diff per frame: %s'%(n,' '.join('%.1f'%x for x in v)))
print('brightness', ' '.join('%.1f'%a.mean() for a in F))
