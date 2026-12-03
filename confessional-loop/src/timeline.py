"""FULL DISCLOSURE clock: 225 frames = five bars of 3/4 at 120 BPM (45 frames a bar, 15 a beat).
Bar 1 (0-44)   the release: the lattice is open, the brain has lunged, the tap runs, the fist has wrung; the bladder
               empties, the brain sags in relief, the lattice slides shut and clacks on 45.
Bar 2 (45-89)  the refill: a drip down each tube on every beat, the bladder swells a step each time, glows more.
Bars 3, 4      false starts on 90 and 135: the rod lifts, the finger twitches up, the lattice rattles and holds,
               the brain presses at the bars, the fist cranks and springs back (harder in bar 4).
Bar 5 (180-224) it builds: the fist cranks, the finger rises, the lattice starts to give; it slams open on 0.
Everything is a function of the frame; periodic keys use a periodic Catmull-Rom over 225 frames."""
import os
import sys

import numpy as np

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from tools.seam import scalar_seam
N=225; BAR=45; BEAT=15
def cyc(keys,c,P=N):
    ks=sorted(keys); us=[k[0] for k in ks]; vs=[k[1] for k in ks]; n=len(ks); c=c%P
    U=us+[us[0]+P]; V=vs+[vs[0]]
    for i in range(n):
        if U[i]<=c<U[i+1] or (i==n-1):
            if not (U[i]<=c<U[i+1]): c2=c+P if c<U[0] else c
            else: c2=c
            t=(c2-U[i])/(U[i+1]-U[i]); p0=V[i-1]; p1=V[i]; p2=V[(i+1)%n]; p3=V[(i+2)%n]
            return 0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)
    return vs[0]
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def kick(c,t0,amp,decay=3.5,freq=1.9):
    """a struck spring: zero before t0 (periodic), rings down"""
    a=(c-t0)%N
    return amp*np.exp(-a/decay)*np.sin(a*freq) if a<40 else 0.0
def bump(c,t0,amp,up=2.5,down=6.0):
    a=(c-t0)%N
    if a>60: return 0.0
    return amp*(ss(a/up) if a<up else np.exp(-(a-up)/down))
# ---- v2 clock (grill 2, 1 Dec): the release runs two bars.
# Bars 1-2 (0-89): the pour. Lattice open, finger up, the fist keeps wringing, the level in the glass falls and the
#   bowl fills; the brain goes from flushed to pale and slumps, breathes out. Tap shuts 60-74, lattice 70-90 (clack 90).
# Bar 3 (90-134): fast refill, a drip down each tube twice a beat; the bowl seeps away.
# Bar 4 (135-179): one false start on 135. Bar 5: the build, the slam on 0.
DRIPS=[90+7.5*k for k in range(16)]                     # leave 90 .. 202.5
ARR=9
def fill(c):
    c=c%N
    if c<90: return 1.0-0.80*ss(c/46.0)**0.9-0.14*sum(w*ss((c-s0)/5.0) for s0,w in ((52,0.5),(64,0.3),(76,0.2)))
    return 0.06+0.94*sum(ss((c-(d+ARR))/5.0) for d in DRIPS)/len(DRIPS)
def blad(c):
    c=c%N; b=-0.12+0.22*fill(c)
    if c<90: b-=0.02*np.sin(np.pi*min(c,46)/46.0)+sum(bump(c,s0,a_,2,5) for s0,a_ in ((52,0.03),(64,0.022),(76,0.015)))   # the fist's wringing, three last squeezes
    return b
def glow(c):
    c=c%N; f=fill(c)
    pulse=0.10*f*f*(0.5+0.5*np.cos(2*np.pi*(c%BEAT)/BEAT))
    return 0.62*f**1.4+pulse
def rip(c):
    c=c%N; return sum(bump(c,d+ARR,3.0,1.5,5) for d in DRIPS)+(2.5*(1-ss((c-50)/12.0)) if c<62 else 0.0)
def slosh(c): return kick(c,135,16.0,9,0.55)+kick(c,1,12.0,8,0.6)+kick(c,90,5.0,7,0.6)
def bowl(c):
    c=c%N
    if c<90: return (1-fill(c))/0.94
    return 1.0-ss((c-90)/115.0)**0.8 if c<205 else 0.0
def jerk(c,t0,amp):
    a=(c-t0)%N
    if a>30: return 0.0
    if a<3: return amp*ss(a/3.0)
    if a<6: return amp
    if a<9: return amp*(1-ss((a-6)/3.0))
    return kick(c,t0+9,amp*0.08,2.5,2.2)
def lat(c):
    c=c%N
    if c<70: return 240.0
    if c<90: return 240.0*(1-ss((c-70)/20.0)**1.6)
    v=kick(c,90,3.0,2.5,2.2)+jerk(c,135,85.0)
    if c>=214: v+=240.0*ss((c-214)/10.0)          # open on the last frame, same as frame 0
    return max(v,0.0)
def brain(c):
    c=c%N
    if c<90: return 1.13-0.11*ss(c/50.0)+bump(c,0,0.02,1.5,3)+0.012*np.sin(2*np.pi*c/45.0)*ss(c/30.0)   # slumps, then breathes
    s=1.02-0.02*ss((c-90)/10.0)+bump(c,135,0.10,3,8)
    s+=0.012*(0.5-0.5*np.cos(2*np.pi*(c%BAR)/BAR))+0.03*ss((c-150)/50.0)*(0.5+0.5*np.sin(2*np.pi*c/7.5))*0.3
    if c>=200: s+=0.10*ss((c-200)/25.0)**1.5
    return s
def bdy(c):
    c=c%N; return (5.0*ss(c/45.0)+bump(c,54,1.5,2,30)+bump(c,66,1.5,2,30)+bump(c,78,1.5,2,30))*(1-ss((c-84)/12.0)) if c<98 else 0.0
def bdx(c):
    c=c%N; return -4.0*(1-ss(c/40.0)) if c<45 else (-4.0*ss((c-205)/20.0) if c>=205 else 0.0)
def flush(c):
    """+1 flushed with blood, -1 pale with relief"""
    c=c%N
    if c<30: return 1.0-2.0*ss(c/28.0)
    if c<92: return -1.0
    if c<120: return -1.0+ss((c-92)/28.0)
    f=0.85*ss((c-120)/90.0)+bump(c,135,0.5,3,10)
    f*=0.85+0.15*np.cos(2*np.pi*(c%BEAT)/BEAT)                       # throbs on the beat
    if c>=205: f=max(f,ss((c-205)/19.0))
    return float(np.clip(f,-1,1))
def rod(c): return 90.0*max(blad(c),0.0)+bump(c,135,3.0,2,5)
def hand(c):
    c=c%N; base=1.6*rod(c)
    if c<88: base=max(base,14.0*(1-ss((c-66)/20.0)))                   # points at the brain all through the confession
    base+=bump(c,135,16.0,2,7)
    if c>=205: base=max(base,14.0*ss((c-205)/20.0))
    return base
def crank(c):
    c=c%N; v=0.0
    if c<90: v=(-20.0+4.0*np.sin(2*np.pi*c/22.5))*(1-ss((c-36)/12.0))-bump(c,51,17.0,2,5)-bump(c,63,13.0,2,5)-bump(c,75,9.0,2,5)   # wrings it out, then three last wrings
    if c>=90: v+=-3.0*np.sin(np.pi*((c-90)%BEAT)/BEAT)**2
    v+=-bump(c,132,26.0,3,8)
    if c>=196: v+=-20.0*ss((c-196)/29.0)**1.3
    return v
def tap(c):
    c=c%N
    if c<82: return 25.0
    if c<90: return 25.0*(1-ss((c-82)/8.0))
    if c>=221: return 25.0*ss((c-221)/4.0)
    return 0.0
def flow(c):
    c=c%N
    if c<90: return max(1-ss((c-34)/14.0), spurt(c,52,0.75), spurt(c,64,0.52), spurt(c,76,0.32))
    if c>=221: return 0.75*ss((c-221)/3.5)
    return 0.0
def spurt(c,s0,a_):
    x=c-s0; return a_*ss(x/2.0)*(1-ss((x-4)/4.0)) if 0<=x<9 else 0.0
def drops(c):
    """single last drops from the mouth: (y, radius) in master px"""
    c=c%N; out=[]
    for s0 in (86,97,112):
        a=c-s0
        if -4<=a<0: out.append((1521+a*0+1.2*(a+4),2+0.4*(a+4)))          # it swells at the lip
        elif 0<=a<8: out.append((1524+1.1*a*a,3.5))
    return out
def light(c):
    c=c%N
    return 0.05*np.exp(-c/8.0) if c<60 else (0.05*ss((c-221)/4.0) if c>=221 else 0.0)
def drip_pos(c):
    c=c%N; out=[]
    for d in DRIPS:
        a=c-d
        if 0<=a<=ARR+2: out.append(min(a/ARR,1.0))
    return out
def kidney(c):
    c=c%N; return sum(bump(c,d-2,0.05,2,4) for d in DRIPS)
# ---- the room
def door(c):
    c=c%N; a=c-1
    k=0.055*(ss(a/3.0) if a<3 else np.exp(-(a-3)/16.0)*(0.5+0.5*np.cos((a-3)*0.42))) if 0<=a<80 else 0.0
    return 1.0+k+bump(c,136,0.012,2,8)
def jolt(c):
    """the cabinet's jump, in master px. It starts on frame 1, so the join is not the film's biggest step."""
    c=c%N; J={1:(1,3),2:(-1,-2),3:(0,1),91:(0,1),137:(1,2),138:(0,-1)}
    i=int(np.floor(c)); f=c-i; p=J.get(i,(0,0)); q=J.get((i+1)%N,(0,0))      # interpolated at half frames (60 fps)
    return (p[0]+(q[0]-p[0])*f, p[1]+(q[1]-p[1])*f)
def flare(c):
    c=c%N; return (-0.5*np.exp(-((c-2)/1.5)**2)+0.9*np.exp(-((c-8)/5.0)**2)) if c<40 else 0.0     # the flame ducks, then flares
def breath(c):
    c=c%N; return ss((c-10)/8.0)*(1-ss((c-34)/30.0)) if 8<c<70 else 0.0


def check():
    fails = []
    if N % BAR or N % BEAT:
        fails.append("%d frames is not a whole number of bars and beats" % N)
    for name in ("fill", "lat", "brain", "crank", "tap", "flow", "flush", "light", "hand", "rod"):
        for msg in scalar_seam(globals()[name], N, tol=1e-4):
            fails.append("%s: %s" % (name, msg))
    return fails


if __name__ == "__main__":
    import sys
    bad = check()
    for line in bad:
        print("FAIL", line)
    print("fill %.3f  lattice %.1f  crank %.2f" % (fill(0), lat(0), crank(0)))
    sys.exit(1 if bad else 0)
