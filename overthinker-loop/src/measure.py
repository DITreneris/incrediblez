"""First measurements: step between neighbours, the join, still areas, brightness, drift; plus the empty plate and the master."""
import numpy as np, cv2, glob
rd=lambda f: cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB).astype(np.float32)
F=[rd(f) for f in sorted(glob.glob('sources/over_*.png'))]; N=len(F)
sm=lambda a: cv2.resize(a,(266,266),interpolation=cv2.INTER_AREA); S=[sm(a) for a in F]
st=[np.abs(S[(i+1)%N]-S[i]).mean() for i in range(N)]
print('steps', ' '.join('%.1f'%x for x in st[:-1]), '| join 16->1 %.1f'%st[-1])
med=np.median(np.stack(F),0)
Z={'face':(40,760,560,1300),'ear':(600,860,840,1120),'shirt':(300,1500,1000,1900),'bg green':(20,1350,300,1650),'hair top':(300,40,900,160),
   'cavity wall':(620,180,980,430),'stairs':(220,520,560,700),'rail':(600,560,1000,760),'top ring':(580,470,780,520),'bottom ring':(150,700,280,760)}
for n,(x0,y0,x1,y1) in Z.items(): print('%-12s %s'%(n,' '.join('%4.1f'%np.abs(a[y0:y1,x0:x1]-med[y0:y1,x0:x1]).mean() for a in F)))
g=lambda a: cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
for n,(x0,y0,x1,y1) in {'face':(40,760,560,1300),'stairs':(220,520,560,700),'shirt':(300,1500,1000,1900)}.items():
    print('shift %-6s'%n,' '.join('%+.1f,%+.1f'%cv2.phaseCorrelate(g(F[0])[y0:y1,x0:x1],g(a)[y0:y1,x0:x1])[0] for a in F))
print('brightness',' '.join('%.1f'%a.mean() for a in F))
