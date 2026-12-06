"""Render frames k0..k1 (step) to build/frames/fNNN.png. Usage: render.py K0 K1 [STEP] [--half]"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from frame import frame
half='--half' in sys.argv; a=[x for x in sys.argv[1:] if not x.startswith('--')]
k0,k1=int(a[0]),int(a[1]); st=int(a[2]) if len(a)>2 else 1
out='build/frames60' if half else 'build/frames'; os.makedirs(out,exist_ok=True)
for k in range(k0,k1,st):
    c=k/2 if half else k
    Image.fromarray(np.clip(frame(c),0,255).astype(np.uint8)).save(f'{out}/f{k:03d}.png')
