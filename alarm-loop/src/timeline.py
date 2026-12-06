"""HOLD THE FORT v2: everything as a function of the frame clock c (0..225, fractional for 60 fps).
225 frames = five bars of 3/4 at 120 BPM, 15 frames a beat.

Three surges, each the spider's step and the fort's bigger answer (the review: escalate, don't wait):
0      frame 0: terror, the spider standing on the fingertip, the fort calm, the jar full
2-11   step 1 (a 50 px dash) -> 13 ding, the heart leaps to 125 %, the hammer swings hard; 21 ding; 17-21 the guards snap to arms; the heart beats twice as fast
45-57  step 2  -> the bell rings every beat; the bellows pump; flags stream
90-102 step 3  -> 98, 108, 118 the guards hide one by one (centre, left, right), each with its shout; the heart beats three times a beat; the jar drains to empty
135    the bellows slam, the horns blast along their axes, the spider is blown off right (gone by 150)
135-156 his eyes follow it; 157-188 relief, eyes closed, the fort winds down, the guards come back up
160-206 a new spider lowers on its silk, swaying (the viewer sees it before he does)
189-197 one eye opens; 198-209 both eyes up at it
203-206 the silk gives, the last 10 px fast; 207-211 it touches down (body sinks and springs); 212 standing; silk thins by 220
210    terror again. Frame 225 = frame 0.
"""
import numpy as np
N=225; BEAT=15
SLAM=135; GONE=150; DROP0=160; TOUCH=207; STAND=212
HITS=[13,21]+list(range(52,135,BEAT))          # 13, 21, then 52, 67, ... 127
STEPS=[(2,11,905,855),(45,57,855,830),(90,102,830,800)]   # the spider's three steps: a 50 px dash first, then two shorter

def ease(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def ramp(c,a,b): return ease((c-a)/(b-a))

def bell(c):
    a=0.0
    for k,h in enumerate(HITS):
        if c>=h: t=c-h; a+=(6+6*k/len(HITS))*np.exp(-t/11)*np.sin(2*np.pi*t/BEAT)     # free swing, up to about 12 degrees (rules: don't cap the bell)
    return a

def hammer(c):
    d=min([c-h for h in HITS if c>=h]+[99]); k=2.0 if HITS[0]<=c<HITS[1] else 1.0
    return k*float(np.exp(-d/2.2)) if d<8 else 0.0

def breath(c):
    """The bellows are his lungs: a slow breath every bar (45 frames, five a loop) whenever they are not pumping;
    a deep one in the relief."""
    A=0.45+0.3*np.exp(-((c-160)/14)**2)                                  # the breath at the relief (peak 157) is the deepest
    return A*np.sin(np.pi*(c%45)/45)**2
def pump(c):
    return max(_pump(c),breath(c))
def _pump(c):
    """Bellows squeeze 0..1: on every beat from 52 (twice a beat after the third step), slammed at 135, released by 170."""
    if 13<=c<28: return 0.45*np.sin(np.pi*min(1,(c-13)/9))**2      # one gasp of the bellows on the first ding
    if c<52: return 0.0
    if c<SLAM:
        per=BEAT if c<97 else BEAT/2; t=((c-52)%per)/per
        return (0.45 if per==BEAT else 0.6)*np.sin(np.pi*min(1,t/0.6))**2
    if c<SLAM+2: return 0.6+0.4*(c-SLAM)/2
    if c<150: return 1.0
    return 1-ramp(c,150,170)

def heart_rate(c):
    if c<13 or c>=210: return BEAT/2                                        # terror: racing from the moment he sees it, over the seam
    if 13<=c<90: return BEAT/2
    if 90<=c<157: return BEAT/3
    return BEAT
def heart(c):
    """Scale: a beat on top of a swell. Once a beat at rest, twice after step 1, three times after step 3."""
    swell=0.12*ramp(c,90,133)*(1-ramp(c,157,185))
    per=heart_rate(c); t=(c%per)/per
    leap=0.25*np.exp(-(c-13)/2.2) if 13<=c<24 else 0.0             # the first ding: the heart leaps to 125 %
    amp=0.10 if (c<13 or c>=210) else 0.06                                   # the racing heart of the terror pounds harder
    return 1+swell+amp*np.exp(-t*8)+leap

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
    for snap,hide,back in ((19,108,178),(17,98,175),(21,118,181)):   # hides spread 10 frames apart, so each one's shout is heard   # snap to arms right after the heart's leap
        if 211<=c<215: out.append('lunge'); continue                       # terror again: the garrison flinches
        if hide<=c<back: out.append('hide')
        elif snap<=c<hide: out.append('lunge')
        else: out.append('stand')
    return out

def flags(c):
    if c<33 or 52<=c<160 or c>=210: return 7 if int(c//4)%2==0 else 5     # terror: the flags stream again from 210, over the seam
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
        pose=POSES[int((c-a)//3)%3] if moving else (4 if int(c)%21 in (8,9,10) else POSES[0])   # a leg twitch while it waits
        return ('walk',pose,x)
    if c<GONE+2: return ('fly',walk_x(SLAM)[0],(c-SLAM)/(GONE-SLAM))
    if DROP0<=c<TOUCH:
        t=min(1,(c-DROP0)/(203-DROP0)); y=-180+(1140+180)*(1-(1-t)**2.0)   # feet; slows to 10 px above the finger by 203
        if c>=203: y=1140+10*((c-203)/(TOUCH-203))**1.5                   # then the silk gives: the last 10 px fast
        dmp=np.exp(-(c-DROP0)/26); ph=2*np.pi*(c-DROP0)/26
        x=X0+13*np.sin(ph)*dmp; deg=-6*np.sin(ph+0.6)*dmp                   # a damped pendulum on the silk
        return ('hang',x,y,deg)
    if TOUCH<=c<STAND: return ('touch',X0-27,[3,5,3,1,0][int(c-TOUCH)])     # front feet down, the body sinks and springs back;
    # its feet 27 px left of the walker's, so its body's centre sits between the hanging one's and the standing one's (7 and 8 px jumps, not 19 and 35)
    if c>=STAND: return ('walk',5 if 214<=c<217 else (4 if 218<=c<221 else POSES[0]),X0)   # it settles its legs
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
    assert abs(bell(N-1e-6)-bell(0))<0.02 and abs(pump(N-1e-6)-pump(0))<0.01 and jar(224)>0.999
    assert abs(heart(225-1e-6)-heart(0))<0.11          # a beat lands on the bar line, as on every beat inside
    assert spider(0)==('walk',6,X0) and spider(224)==('walk',6,X0) and silk(224)==0 and face(0)==face(224)=='terror'
    assert guards(0)==guards(224)==['stand']*3 and flags(0)!='still' and flags(224)!='still'
    assert min(HITS)>0 and spider(TOUCH-0.01)[2]>1148
    print('timeline v2 ok: steps at',[s[0] for s in STEPS],'| slam',SLAM,'| drop',DROP0,'touch',TOUCH,'stand',STAND,'| bell 224 %.3f'%bell(224))
if __name__=='__main__': check()
