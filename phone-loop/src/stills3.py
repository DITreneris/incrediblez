import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from frame import frame
picks=[('f000_frame0',0),('f066_leaflet_landed',66),('f080_eyeroll',80),('f118_jam',118),('f146_hat_flight',146),('f197_hat_tips',197),('f202_hat_into_horn',202),('f212_page',212)]
for n,c in picks:
    Image.fromarray(np.clip(frame(c),0,255).astype(np.uint8)).save(f'build/{n}.png'); print(n)
