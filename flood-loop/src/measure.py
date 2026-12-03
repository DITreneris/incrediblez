"""THE FLOOD: measurements of the 16 generated frames before any plan (rules-loops §7)."""
import os, numpy as np, cv2
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F=[np.asarray(Image.open(f'sources/flood_{i:02d}.png').convert('RGB')).astype(np.float32) for i in range(1,17)]
sm=lambda a: cv2.resize(a,(266,473),interpolation=cv2.INTER_AREA)
S=[sm(f) for f in F]; d=lambda a,b: float(np.abs(a-b).mean())
print('steps', [round(d(S[i],S[i+1]),2) for i in range(15)], ' join 16->1', round(d(S[15],S[0]),2))
print('brightness', [round(f.mean(),1) for f in F])
print('palindrome k vs 17-k', [round(d(S[k-1],S[16-k]),2) for k in range(1,9)])
M=np.median(np.stack(F),0)
Z={'wall_tl':(20,40,200,300),'wall_r':(960,300,1070,800),'velvet':(300,1500,800,1900),'face':(380,820,700,1080),
   'dome+brain':(280,150,800,560),'eyes':(340,620,760,760),'tears/cheeks':(340,760,760,1120),'basin':(160,1120,860,1260),
   'little_man':(60,900,260,1200),'tube':(880,560,960,1000),'pump':(840,1000,1080,1300),'ball_arm':(480,200,840,360)}
for k,(x0,y0,x1,y1) in Z.items():
    v=[float(np.abs(F[i][y0:y1,x0:x1]-M[y0:y1,x0:x1]).mean()) for i in range(16)]
    print('%-12s mean %.1f  ' % (k,np.mean(v)), [round(x,1) for x in v])
