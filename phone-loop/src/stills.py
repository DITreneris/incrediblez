import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); os.chdir(ROOT)
from PIL import Image
import look as L
def save(a,n): Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(n)
P=L.P
# 1: thumbnail = painting (rider in the window, rising), title and plate
s1=L.finish(L.window(P,L.U_HOME)); save(s1,'build/still1_frame0.png')
# 2: rider in the cord, low: empty window, lump on the lower cord
s2=L.finish(L.lump(L.window(P,0,show=False),L.s_of((30,1190)),1.0)); save(s2,'build/still2_lump.png')
# 3: door at 45 and 90 degrees, rider standing in the parlour
img=L.door(L.window(P,0,show=False),0)
img,_=L.paste(img,L.RSPR,L.RA,520,486,0.55); save(L.finish(img),'build/still3_inside.png')
img=L.door(L.window(P,0,show=False),90)
img,_=L.paste(img,L.RSPR,L.RA,341,452,0.6); save(L.finish(img),'build/still4_door90.png')
