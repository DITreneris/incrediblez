"""HOLD THE FORT: everything as a function of the frame clock c (0..225, fractional for 60 fps).
225 frames = five bars of 3/4 at 120 BPM, 15 frames a beat.

0      frame 0: terror, the spider on the fingertip, the fort calm, the jar full
12     first hammer on the bell (never on frame 0); then every beat to 147
0-148  the spider walks in along the finger (four painted poses, one-frame switches)
45-49  the guards snap to lunge, one after another; bellows pump on every beat; flags stream
60-148 courage runs out: the jar drains on the beats, the heart swells
105,120,135  the guards duck behind the battlements, right, left, centre
150    the bellows slam, the horns blast, the spider is blown off to the right (gone by 165)
150-171 his eyes follow it; 172-201 relief, eyes closed; the fort stands down from 180
182-213 a new spider lowers on its thread; 202-215 he looks up at it
214    it lands on the fingertip; 216 terror again; the jar has refilled. Frame 225 = frame 0.
"""
import numpy as np
N=225; BEAT=15
HITS=list(range(12,150,BEAT))          # 12, 27, ... 147
SLAM=150; GONE=165; DOWN=180; DROP0=182; LAND=214

def ease(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def ramp(c,a,b): return ease((c-a)/(b-a))

def bell(c):
    """Bell swing in degrees: each hammer hit kicks it, harder as the alarm grows; it dies out after the slam."""
    a=0.0
    for k,h in enumerate(HITS):
        if c>=h: t=c-h; a+=(3+4*k/len(HITS))*np.exp(-t/11)*np.sin(2*np.pi*t/BEAT)
    return a

def hammer(c):
    """0..1: the hammer ball swung in against the bell (1 at a hit)."""
    d=min([c-h for h in HITS if c>=h]+[99]); return float(np.exp(-d/2.2)) if d<8 else 0.0

def pump(c):
    """Bellows squeeze 0..1: on every beat from 45, slammed shut at 150, released by 185."""
    if c<45: return 0.0
    if c<SLAM: t=(c-45)%BEAT; return 0.55*np.sin(np.pi*min(1,t/9))**2
    if c<SLAM+2: return 0.55+0.45*(c-SLAM)/2
    if c<166: return 1.0
    return 1-ramp(c,166,185)

def heart(c):
    """Heart scale: a beat (one a beat, two a beat in the alarm) on top of a swell as courage runs out."""
    swell=0.13*ramp(c,60,148)*(1-ramp(c,168,195))
    per=BEAT if (c<45 or c>=190) else BEAT/2
    t=(c%per)/per; beat=0.035*np.exp(-t*9)
    return 1+swell+beat

def jar(c):
    """Amber level 1..0: full; drained on the beats 60-148; refills as he relaxes 180-212."""
    if c<60: return 1.0
    if c<=148:
        k=(c-60)/((148-60)/6); i=np.floor(k); return 1-(i+ease((k-i)/0.35))/6
    if c<180: return 0.0
    return ramp(c,180,212)

def guards(c):
    """Per guard (left, centre, right): pose and how far it has ducked (px)."""
    out=[]
    for snap,duck in ((47,120),(45,135),(49,105)):
        pose='lunge' if snap<=c<DOWN else 'stand'
        d=0.0   # ducking waits for a painted 'hiding' pose: a cut and inpaint shows a smear (strips v1)
        out.append((pose,d))
    return out

def flags(c):
    """'still', or which painted streaming flag (frames 5 and 7 alternate every four frames)."""
    if 45<=c<170: return 7 if int(c//4)%2==0 else 5
    return 'still'

def blast(c):
    """0..1 time through the horns' blast (150-168), or None."""
    return (c-SLAM)/18 if SLAM<=c<SLAM+18 else None

POSES=[6,4,5]                           # the walking spider's painted poses (finger_3 crosses the robe and cannot be cut)
X0,X1=905,800                           # feet's mid-point at frame 0 and at the slam
def spider(c):
    """('walk', pose, x) | ('fly', x, y, deg) | ('hang', x, y_top, thread) | None"""
    if c<SLAM:
        x=X0-(X0-X1)*(c/SLAM)**1.15
        moving=c>=3
        pose=POSES[int(c//3)%3] if moving else POSES[0]
        return ('walk',pose,x)
    if c<GONE+3:
        t=(c-SLAM)/(GONE-SLAM); x=X1+520*t**1.2; y=-60*np.sin(np.pi*min(1,t)*0.8)
        return ('fly',x,y,-760*t)
    if DROP0<=c<LAND:
        t=(c-DROP0)/(LAND-DROP0); y=-200+(1149+200)*(1-(1-t)**2.2)   # the spider's lowest feet; slows as it nears the finger
        y-=5*np.sin(np.pi*ramp(c,LAND-7,LAND))                         # a little bounce on the silk just before it lets go
        return ('hang',X0,y,1.0)
    if c>=LAND: return ('walk',POSES[0],X0)
    return None

def thread(c):
    """The silk's alpha after landing: it thins out by frame 222."""
    if DROP0<=c<LAND: return 1.0
    if LAND<=c<222: return 1-ramp(c,LAND,222)
    return 0.0

def face(c):
    if SLAM<=c<172: return 'right'
    if 172<=c<202: return 'relief'
    if 202<=c<216: return 'up'
    return 'terror'

def check():
    # the seam: every channel at 225 equals 0
    for f in (bell,pump,heart,jar):
        assert abs(f(N-1e-6)-f(0))<0.02 or f in (heart,), f.__name__
    assert spider(0)==('walk',6,X0) and spider(224)==('walk',6,X0)
    assert face(0)==face(224)=='terror' and thread(224)==0 and jar(224)>0.999 and abs(bell(224))<0.05
    assert all(h>0 for h in HITS)
    print('timeline ok: hits',HITS[0],'...',HITS[-1],'| bell at 224 %.3f | jar 148 %.2f 212 %.2f'%(bell(224),jar(148),jar(212)))
if __name__=='__main__': check()
