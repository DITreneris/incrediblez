"""SWEET TOOTH stills v2: frame 0 (the crowning) and the rest pose, full size and at phone width.  python3 src/stills.py"""
import os, sys, numpy as np, cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import look as L
CRYS_ON_TONGUE=np.array([600.,1075.])                # where the spoon leaves the crystal: the tongue's upper right
def frame(k_lick,tilt,drop,swell,glow,lever_ang,spoon_ang,spoon_full,crys_pos=None,spr=0.0):
    img=L.UNDER_T.copy()
    img=L.spring(img,spr)
    img,ring=L.lever(img,lever_ang)
    img,cpos=L.tongue(img,k_lick,crys_pos)
    img=L.bowl(img)
    img,eye=L.arm_and_crown(img,tilt,drop,swell,glow)
    img=L.thread_eye(img,eye,ring) if hasattr(L,'thread_eye') else L.thread(img,ring,0)
    if cpos is not None: img=L.crystal(img,cpos)
    img=L.spoon(img,spoon_ang,full=spoon_full)
    return L.finish(img)
def frame0():   # the lick at its height, the crown come down on the brain, which swells and glows
    return frame(1.0,8.0,104,1.0,1.0,7.0,7.0,False,CRYS_ON_TONGUE,0.8)
def rest():
    return frame(0.0,0.0,0,0.0,0.0,0.0,0.0,True,None,0.0)
if __name__=="__main__":
    os.makedirs('build/stills',exist_ok=True)
    for name,f in (('f0_crowning',frame0),('rest',rest)):
        im=f(); cv2.imwrite(f'build/stills/{name}_1080.png',cv2.cvtColor(im,cv2.COLOR_RGB2BGR))
        cv2.imwrite(f'build/stills/{name}_270.png',cv2.cvtColor(cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2BGR))
