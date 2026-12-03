# The maker's plate (docs/rules-loops.md): the same function as pain-loop, on the board under the shelf,
# where nothing moves and nothing covers it. Run from data/ -> plate.npz
import os, numpy as np, cv2
here=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(here,'..','..','pain-loop','src','rig.py')).read()
FONT=os.path.join(here,'..','..','..','fonts','Cinzel.ttf'); exec(src[src.index('def credit_plate('):src.index('if __name__ == "__main__":')])
bgr=np.load('src.npy')[0].astype(np.float32)[...,::-1].copy(); out=credit_plate(bgr.copy(),cx=540,cy=578)
ys,xs=np.where(np.abs(out-bgr).max(2)>0.5); a=np.zeros(bgr.shape[:2],np.float32); a[ys.min():ys.max()+1,xs.min():xs.max()+1]=1
np.savez_compressed('plate.npz',rgb=np.clip(out[...,::-1],0,255).astype(np.uint8),a=a)
