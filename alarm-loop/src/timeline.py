"""HOLD THE FORT v2: everything as a function of the frame clock c (0..225, fractional for 60 fps).
225 frames = five bars of 3/4 at 120 BPM, 15 frames a beat.

Three surges, each the spider's step and the fort's bigger answer (the review: escalate, don't wait):
0      frame 0: terror, the spider standing on the fingertip, the fort calm, the jar full
4-16   step 1  -> 12, 20 two dings; 14-18 the guards snap to arms; the heart beats twice as fast
45-57  step 2  -> the bell rings every beat; the bellows pump; flags stream
90-102 step 3  -> 105, 110, 115 the guards hide one by one; the heart beats three times a beat; the jar drains to empty
135    the bellows slam, the horns blast along their axes, the spider is blown off right (gone by 150)
135-156 his eyes follow it; 157-188 relief, eyes closed, the fort winds down, the guards come back up
160-206 a new spider lowers on its silk, swaying (the viewer sees it before he does)
189-197 one eye opens; 198-209 both eyes up at it
207-211 it touches down (front legs on the fingertip, body tilted); 212 standing; silk thins by 220
210    terror again. Frame 225 = frame 0.
"""
import numpy as np
N=225; BEAT=15
SLAM=135; GONE=150; DROP0=160; TOUCH=207; STAND=212
HITS=[12,20]+list(range(52,135,BEAT))          # 12, 20, then 52, 67, ... 127
STEPS=[(4,16,905,882),(45,57,882,850),(90,102,850,812)]   # the spider's three steps: frames and feet x

def ease(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def ramp(c,a,b): return ease((c-a)/(b-a))

def bell(c):
    a=0.0
    for k,h in enumerate(HITS):
        if c>=h: t=c-h; a+=(3+4*k/len(HITS))*np.exp(-t/11)*np.sin(2*np.pi*t/BEAT)
    return a

def hammer(c):
    d=min([c-h for h in HITS if c>=h]+[99]); return float(np.exp(-d/2.2)) if d<8 else 0.0

def pump(c):
    """Bellows squeeze 0..1: on every beat from 52 (twice a beat after the third step), slammed at 135, released by 170."""
    if 12<=c<27: return 0.45*np.sin(np.pi*min(1,(c-12)/9))**2      # one gasp of the bellows on the first step
    if c<52: return 0.0
    if c<SLAM:
        per=BEAT if c<97 else BEAT/2; t=((c-52)%per)/per
        return (0.45 if per==BEAT else 0.6)*np.sin(np.pi*min(1,t/0.6))**2
    if c<SLAM+2: return 0.6+0.4*(c-SLAM)/2
    if c<150: return 1.0
    return 1-ramp(c,150,170)

def heart_rate(c):
    if 12<=c<90: return BEAT/2
    if 90<=c<157: return BEAT/3
    return BEAT
def heart(c):
    """Scale: a beat on top of a swell. Once a beat at rest, twice after step 1, three times after step 3."""
    swell=0.12*ramp(c,90,133)*(1-ramp(c,157,185))
    per=heart_rate(c); t=(c%per)/per
    return 1+swell+0.06*np.exp(-t*8)

def jar(c):
    """Amber 1..0: drains in five steps 97-133 (after step 3), refills as he relaxes 165-205."""
    if c<97: return 1.0
    if c<=133:
        k=(c-97)/(36/5); i=np.floor(k); return max(0.0,1-(i+ease((k-i)/0.35))/5)
    if c<165: return 0.0
    return ramp(c,165,205)

def guards(c):
    """Per guard (left, centre, right): 'stand', 'lunge' or 'hide'."""
    out=[]
    for snap,hide,back in ((16,110,178),(14,105,175),(18,115,181)):   # snap to arms on the first step
        if hide<=c<back: out.append('hide')
        elif snap<=c<hide: out.append('lunge')
        else: out.append('stand')
    return out

def flags(c):
    if 12<=c<32 or 52<=c<160: return 7 if int(c//4)%2==0 else 5
    return 'still'

def blast(c):
    return (c-SLAM)/16 if SLAM<=c<SLAM+16 else None

POSES=[6,4,5]
X0=905
def walk_x(c):
    x=X0
    for a,b,x0,x1 in STEPS:
        if c>=b: x=x1
        elif c>=a: return x0+(x1-x0)*ease((c-a)/(b-a)),True,a
    return x,False,0
def spider(c):
    """('walk', pose, x) | ('fly', x0, t) | ('hang', x, feet_y, deg) | ('touch', x, settle) | None"""
    if c<SLAM:
        x,moving,a=walk_x(c)
        pose=POSES[int((c-a)//3)%3] if moving else POSES[0]
        return ('walk',pose,x)
    if c<GONE+2: return ('fly',walk_x(SLAM)[0],(c-SLAM)/(GONE-SLAM))
    if DROP0<=c<TOUCH:
        t=(c-DROP0)/(TOUCH-DROP0); y=-180+(1150+180)*(1-(1-t)**2.0)     # feet; slows near the finger
        dmp=np.exp(-(c-DROP0)/26); ph=2*np.pi*(c-DROP0)/26
        x=X0+13*np.sin(ph)*dmp; deg=-6*np.sin(ph+0.6)*dmp                   # a damped pendulum on the silk
        return ('hang',x,y,deg)
    if TOUCH<=c<STAND: return ('touch',X0,2*ramp(c,TOUCH,STAND))           # front feet down, the body settles 2 px
    if c>=STAND: return ('walk',POSES[0],X0)
    return None

def silk(c):
    if DROP0<=c<STAND: return 1.0
    if STAND<=c<220: return 1-ramp(c,STAND,220)
    return 0.0

def shadow(c):
    """Contact shadow under the spider's feet: full while it stands; fades in as the hanging one nears."""
    sp=spider(c)
    if not sp or sp[0]=='fly': return 0.0
    if sp[0]=='hang': return ramp(c,TOUCH-6,TOUCH)
    return 1.0

def face(c):
    if SLAM<=c<157: return 'right'
    if 157<=c<189: return 'relief'
    if 189<=c<198: return 'oneeye'
    if 198<=c<210: return 'up'
    return 'terror'

def check():
    assert abs(bell(N-1e-6)-bell(0))<0.02 and pump(224)==0 and jar(224)>0.999
    assert abs(heart(225-1e-6)-heart(0))<0.07          # the beat restarts on the bar line, as at every beat
    assert spider(0)==('walk',6,X0) and spider(224)==('walk',6,X0) and silk(224)==0 and face(0)==face(224)=='terror'
    assert guards(0)==guards(224)==['stand']*3 and flags(0)==flags(224)=='still'
    assert min(HITS)>0 and spider(TOUCH-1)[2]>1140
    print('timeline v2 ok: steps at',[s[0] for s in STEPS],'| slam',SLAM,'| drop',DROP0,'touch',TOUCH,'stand',STAND,'| bell 224 %.3f'%bell(224))
if __name__=='__main__': check()
