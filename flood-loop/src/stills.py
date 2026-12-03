import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import look as L
def save(a,n): Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(n)
# frame 0: the flood at full gush (frame 8's water, shutters, lever, tube), the cavalier holding his mug (the plate's)
f0=L.P
for z in (L.Z_EYES,L.Z_FALL,L.Z_BASIN,L.Z_LEVER,L.Z_TUBE): f0=L.from_frame(f0,8,z)
save(L.finish(f0),'build/still_f0.png')
# the sniff on the calm face
save(L.finish(L.sniff(L.P,1.0)),'build/still_sniff.png')
# the cavalier: hold (14) and pour (7), as drawn
pour=L.from_frame(L.P,7,L.Z_MAN,thr=8)
save(pour,'build/still_pour.png')
