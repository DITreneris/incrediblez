"""First measurements: step between neighbours, the join, still areas, brightness, and where each frame differs."""
import numpy as np, cv2, glob
fs=sorted(glob.glob('sources/alarm_*.png')); F=[cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB).astype(np.float32) for f in fs]
print('sizes', set(a.shape for a in F))
sm=lambda a: cv2.resize(a,(266,266),interpolation=cv2.INTER_AREA)
S=[sm(a) for a in F]; N=len(S)
st=[np.abs(S[(i+1)%N]-S[i]).mean() for i in range(N)]
print('steps', ' '.join('%.1f'%x for x in st[:-1]), '| join 16->1 %.1f'%st[-1])
print('to frame 1', ' '.join('%.1f'%np.abs(s-S[0]).mean() for s in S))
med=np.median(np.stack(F),0)
zones={'wall (right)':(880,700,1040,1050),'velvet (lap)':(300,1650,800,1850),'face':(340,260,620,600),'arm+hand':(430,1140,800,1320),
       'horn L':(70,430,250,650),'horn R':(760,430,950,650),'bell+hammer':(380,600,580,790),'flags':(310,685,690,735),
       'bellows L':(190,770,345,1010),'bellows R':(675,770,825,1010),'guards':(335,860,680,1025),'heart':(430,800,580,960),
       'jar+tubes':(270,1030,750,1165),'spider':(780,1080,960,1175),'castle stone':(340,1025,440,1100)}
for n,(x0,y0,x1,y1) in zones.items():
    v=[np.abs(a[y0:y1,x0:x1]-med[y0:y1,x0:x1]).mean() for a in F]
    print('%-14s %s'%(n,' '.join('%4.1f'%x for x in v)))
print('brightness', ' '.join('%.1f'%a.mean() for a in F))
# global shift of each frame against frame 1 (phase correlation on the lap, which should stand still)
g=lambda a: cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
for name,(x0,y0,x1,y1) in {'lap':(200,1500,900,1900),'face':(300,230,650,620),'castle':(330,720,690,1040)}.items():
    r=[cv2.phaseCorrelate(g(F[0])[y0:y1,x0:x1],g(a)[y0:y1,x0:x1])[0] for a in F]
    print('shift %-7s'%name,' '.join('%+.1f,%+.1f'%p for p in r))
