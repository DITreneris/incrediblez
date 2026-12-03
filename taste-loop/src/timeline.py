"""SWEET TOOTH clock v2: 225 frames = five bars of 3/4 at 120 BPM (45 a bar, 15 a beat). c may be fractional (60 fps).
Bar 1 (0-44)    the crowning: the crown has landed on 0 and shivers; the tongue savours (rolls on each beat), the
                grains melt from the first beat on a spreading wet shine, the glow pulses; the empty spoon goes home.
Bar 2 (45-89)   the last grains go; the tongue straightens, its weight presses the lever, the thread pulls the arm
                back, the rod slides up and lifts the crown off; the brain sags and pales.
Bar 3 (90-134)  craving: the brain throbs; the spoon swings down into the sugar bowl and comes up with grains.
Bar 4 (135-179) a near-miss: the spoon comes over the tongue and stops short, the tongue twitches, the crown jerks.
Bar 5 (180-224) the delivery: the spoon tips 13 deg and holds, the grains slide off its lip onto the tongue, the
                tongue licks toward them (its tip swings to the sugar), the lever lifts, a warm pulse runs up the
                cord, then the crown falls and lands on 0."""
import os
import sys

import numpy as np

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from tools.seam import scalar_seam
N=225; BAR=45; BEAT=15
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def wrap(c): return c%N
DROP=104.0; PRESS=14.0; LEV_MAX=7.0; SP_DIP=49.0; SP_TONGUE=7.0; SP_POUR=16.0
HEAP=np.array([588.,1090.])                      # grill 3: further onto the tongue, off its right edge
# ---- the lick (0 flat .. 1 swung to the sugar)
def _sav(c): return 0.86+0.14*np.cos(2*np.pi*c/BEAT)            # savouring: rolls on each beat, 1.0 on the beat
def lick(c):
    c=wrap(c)
    if c<38: return _sav(c)
    if c<70: return _sav(38)*(1-ss((c-38)/32.0))
    if 148<=c<174: return 0.45*np.sin(np.pi*(c-148)/26.0)**1.3   # the tongue reaches for the spoon (final)
    if c>=199: return ss((c-199)/10.0)
    return 0.0
# ---- the grains: in the spoon from the dip, sliding off at the pour, on the tongue till they melt
rng=np.random.default_rng(5); NG=8                                          # grill 3: 8 grains, two big, spread wide
G_SPOON=np.c_[rng.uniform(-30,24,NG),rng.uniform(-22,-4,NG)]
G_LAND=HEAP+np.c_[np.linspace(-50,44,NG)[rng.permutation(NG)]+rng.uniform(-6,6,NG),np.linspace(-22,22,NG)[rng.permutation(NG)]]
G_SCALE=rng.uniform(0.45,0.60,NG); G_SCALE[[1,5]]=[0.85,0.75]; G_SCALE=G_SCALE*1.3; G_ROT=rng.uniform(-60,60,NG)   # final: 1.3x
G_LEAVE=193+np.sort(rng.uniform(0,4.5,NG))
G_MELT0=2+rng.uniform(0,16,NG); G_MELT1=G_MELT0+rng.uniform(24,40,NG)
G_MELT1[[1,5,6]]=np.array([66,76,82])                                      # the big ones and one more last into bar 2
def grains(c):
    """list of (state, pos or offset, scale, rot, alpha, melt) per grain; state in 'spoon','fall','tongue',None"""
    c=wrap(c); out=[]
    for i in range(NG):
        if 113<=c<G_LEAVE[i]: out.append(('spoon',G_SPOON[i],G_SCALE[i],G_ROT[i],1.0,0.0)); continue
        if G_LEAVE[i]<=c<G_LEAVE[i]+5: out.append(('fall',(c-G_LEAVE[i])/5.0,G_SCALE[i],G_ROT[i]-50*(c-G_LEAVE[i])/5.0,1.0,0.0)); continue
        if c>=G_LEAVE[i]+5 or c<G_MELT1[i]:
            if c>=G_LEAVE[i]+5:
                a_=c-G_LEAVE[i]-5; m=0.22*ss(a_/12.0); sc=G_SCALE[i]*(1-0.08*m)   # wet edges at once (it lands on a wet tongue)
                dy=-3*np.exp(-a_/1.2)*abs(np.sin(a_*1.7))+min(a_,20)*0.10
                toward=(HEAP-G_LAND[i])*0.10*ss(a_/20.0); dy=dy+toward[1]
            else:
                m=0.22+0.78*ss((c-G_MELT0[i])/(G_MELT1[i]-G_MELT0[i])); sc=G_SCALE[i]*(1-0.92*(m-0.22)/0.78-0.02); dy=2.0+3*m+((HEAP-G_LAND[i])*0.10)[1]
            if c<G_MELT1[i] or c>=G_LEAVE[i]+5:
                dx=((HEAP-G_LAND[i])*0.10)[0]*(1.0 if c<G_MELT1[i] and c<190 else ss((c-G_LEAVE[i]-5)/20.0))
                out.append(('tongue',G_LAND[i]+[dx,dy],sc,G_ROT[i]-50,1.0-0.5*m,m)); continue
        out.append((None,None,0,0,0,0))
    return out
def wet(c):
    c=wrap(c)
    if c>=199: return 0.5*ss((c-199)/12.0),0.6+0.4*ss((c-199)/26.0)
    if c<60: return 0.5+0.4*ss(c/30.0),1.0+0.5*ss(c/50.0)
    if c<90: return 0.9*(1-ss((c-60)/30.0)),1.5
    return 0.0,1.0
# ---- lever, arm, the pulse, the crown
def lever(c): return LEV_MAX*min(1.0,lick(c)/0.86) if wrap(c)<70 or wrap(c)>=199 else LEV_MAX*lick(c)
def arm_tilt(c):
    a=np.radians(lever(c)); return float(np.degrees(np.arcsin(np.clip(170.0*np.sin(a)/201.0,-1,1))))
def pulse(c):
    c=wrap(c); return (c-201)/8.0 if 201<=c<=209 else None
def _press_in(c): return 1-(1-np.clip((c-219)/6.0,0,1))**2             # 219 -> 225: contact, then pressed down
def crown_drop(c):
    """free fall 209-219, contact at 219 (sudden slowing), pressed 219 -> 0, held through bar 1, lifted in bar 2"""
    c=wrap(c)
    if c<48: return DROP+PRESS*(0.93+0.07*np.cos(2*np.pi*c/BEAT))   # held; it breathes on the beat (1.0 on 0, as at 225)
    if c<84: return (DROP+PRESS*0.93+PRESS*0.07)*(1-ss((c-48)/36.0))
    if 152<=c<170: return 10.0*np.sin(np.pi*(c-152)/18.0)
    if 209<=c<219: return DROP*((c-209)/10.0)**2
    if c>=219: return DROP+PRESS*_press_in(c)
    return 0.0
def press(c):
    """how hard the band presses the brain, 0..1; the tissue comes back 3 frames after the crown lifts"""
    c=wrap(c); cc=wrap(c-3) if 40<=c<100 else c
    return float(np.clip((crown_drop(cc)-DROP)/PRESS,0,1))
def shiver(c):
    a=wrap(c-219); return 2.0*np.sin(a*2.6)*np.exp(-a/2.5) if a<12 else 0.0
def swell(c):  # (v2, unused in v3)
    c=wrap(c)
    if c<4: return 0.75+0.25*np.sin(np.pi*c/4.0)
    if c<60: return (0.55+0.12*np.cos(2*np.pi*c/BEAT))*(1-ss((c-34)/26.0))+0.2*np.exp(-(c-4)/6.0)
    if 90<=c<180: return 0.10*(0.5+0.5*np.sin(2*np.pi*(c-90)/15.0))*ss((c-90)/20.0)
    if c>=218: return 0.6*ss((c-218)/7.0)
    return 0.0
def glow(c):
    """A: greedy pleasure. It warms while pressed and while there is sugar, pales when the crown lifts"""
    c=wrap(c)
    if c<50: return (1.0-0.20*ss((c-10)/40.0))*(0.88+0.12*np.cos(2*np.pi*c/BEAT))
    if c<90: return 0.80*(0.88+0.12*np.cos(2*np.pi*50/BEAT))*(1-ss((c-51)/36.0))
    if c>=213: return ss((c-213)/12.0)          # lands on glow(0), which is 1
    return 0.0
# ---- the spoon
def spoon_ang(c):
    c=wrap(c)
    keys=[(0,SP_TONGUE),(10,SP_TONGUE),(32,0.0),(98,0.0),(110,SP_DIP),(118,SP_DIP),(132,-2.0),(136,0.0),
          (146,5.5),(150,5.0),(155,5.5),(158,5.5),(163,-3.0),(170,-1.0),(178,0.0),(180,0.0),(188,SP_TONGUE),(190,SP_TONGUE),(193,SP_POUR),(199,SP_POUR),(207,SP_TONGUE),(225,SP_TONGUE)]
    us=[k[0] for k in keys]; vs=[k[1] for k in keys]
    i=max(j for j in range(len(us)) if us[j]<=c); j=min(i+1,len(us)-1)
    if us[j]==us[i]: return vs[i]
    t=ss((c-us[i])/(us[j]-us[i])); v=vs[i]+(vs[j]-vs[i])*t
    a=c-207
    if 0<=a<14: v+=1.5*np.sin(a*0.9)*np.exp(-a/4.0)                       # it comes to rest with a little swing
    a=c-118
    if 0<=a<12: v+=1.2*np.sin(a*0.9)*np.exp(-a/4.0)
    return v
def spoon_in_bowl(c): c=wrap(c); return 100<=c<126
def spring(c): return 0.85*lick(c)


def check():
    fails = []
    if N % BAR or N % BEAT:
        fails.append("%d frames is not a whole number of bars and beats" % N)
    for name in ("lick", "lever", "crown_drop", "press", "spoon_ang", "glow", "swell"):
        for msg in scalar_seam(globals()[name], N, tol=1e-4):
            fails.append("%s: %s" % (name, msg))
    return fails


if __name__ == "__main__":
    import sys
    bad = check()
    for line in bad:
        print("FAIL", line)
    print("crown %.3f  spoon %.3f  lick %.3f" % (crown_drop(0), spoon_ang(0), lick(0)))
    sys.exit(1 if bad else 0)
