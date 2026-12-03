# blackout at any moment c (30 fps clock, fractional allowed): every stage of the 30 fps pipeline, run in memory.
# rig -> fix_tube -> tube_pulse -> link -> shutter (+post, hits). Run from blackout-loop/:
#   python3 src/frames.py build/out60 60 48 0 1 2 ...   (frame k of a FPS render that starts at picture frame START)
import numpy as np, cv2, sys, os, types
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
from PIL import Image
argv=sys.argv; sys.argv=['x']
import rig
src=open(os.path.join(HERE,'fix_tube.py')).read().split("os.makedirs('build/out3b'")[0]; FT=types.ModuleType('ft'); exec(src,FT.__dict__)
TPs=open(os.path.join(HERE,'tube_pulse.py')).read().split("if __name__=='__main__':")[0]; TP=types.ModuleType('tp'); exec(TPs,TP.__dict__)
import link, shutter as S2, post
H,W=1920,1080; N=225; yy,xx=TP.yy,TP.xx
_cache={}
def seg(c):
    for (ka,ta),(kb,tb) in zip(rig.T,rig.T[1:]):
        if ta<=c<tb: return ka,ta,kb,tb
def rig_frame(c):
    ka,ta,kb,tb=seg(c); a,b=rig.K[ka],rig.K[kb]
    if (ka,ta) not in _cache: _cache.clear(); _cache[(ka,ta)]=(rig.flow(a,b),rig.flow(b,a))
    fab,fba=_cache[(ka,ta)]; t=(c-ta)/(tb-ta)
    base=a if t==0 else rig.morph(a,b,fab,fba,t)
    return np.clip(rig.frame(c,base),0,255).astype(np.uint8).astype(np.float32)   # each stage saved 8-bit PNGs
def fix_tube(f,c):
    L=(FT.low(f)+3)/(FT.L1+3); o=f*(1-FT.TB3)+FT.I1*L*FT.TB3
    return np.clip(FT.brain(o,c),0,255).astype(np.uint8)
def tube_pulse(f,c):
    w=np.sin(2*np.pi*(5*c/N+TP.s_all/TP.LAM)); d=TP.amp*TP.A*w
    o=cv2.remap(f,xx-TP.ux*d,yy-TP.uy*d,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    gl=(1+0.07*np.clip(w,0,1)*TP.env*np.clip(TP.sd/6,0,1))[...,None]
    return np.clip(o.astype(np.float32)*gl,0,255).astype(np.uint8)
def frame(c):
    f=rig_frame(c); f=fix_tube(f,c); f=tube_pulse(f,c)
    f=np.clip(link.apply(f.astype(np.float32),c),0,255).astype(np.uint8).astype(np.float32)
    f=S2.push_eye(f,c); f,_=S2.draw(f,c); f=S2.flinch(f,c)
    o=post.post(np.clip(f,0,255).astype(np.uint8),c)
    o=np.clip(o,0,255)
    ci=int(np.floor(c+1e-6))
    if c-ci<1e-6 or ci not in S2.SHAKE: return np.clip(S2.after_post(o,c),0,255)
    return np.clip(S2.after_post(o,float(ci)),0,255)      # the shake steps on the 30 fps beat: each offset held two frames at 60
if __name__=='__main__':
    out=argv[1]; fps=float(argv[2]); st=float(argv[3]); os.makedirs(out,exist_ok=True)
    for k in [int(x) for x in argv[4:]]:
        c=(st+k*30.0/fps)%N
        Image.fromarray(frame(c).astype(np.uint8)).save(f'{out}/f{k:03d}.png')
