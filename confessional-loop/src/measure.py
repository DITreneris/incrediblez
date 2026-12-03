"""CONFESSIONAL: measure the 16 generated frames before planning (rules-loops.md section 7).
   python3 measure.py paths.txt      (paths of confessional_01..16, in order)"""
import sys, cv2, numpy as np
P=[l.strip() for l in open(sys.argv[1])]; I=[cv2.imread(p) for p in P]
S=[cv2.resize(i,(266,266),interpolation=cv2.INTER_AREA).astype(float) for i in I]
d=lambda a,b: np.abs(a-b).mean()
st=[d(S[i],S[i+1]) for i in range(len(S)-1)]
print('steps',np.round(st,2),'median',round(np.median(st),2),'join',round(d(S[-1],S[0]),2))
D=np.max(np.stack([np.abs(i.astype(np.int16)-I[0].astype(np.int16)).max(2) for i in I]),0)
print('pixels any frame changes (>12): %.1f %%'%(100*(D>12).mean()))
