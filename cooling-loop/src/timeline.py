"""NO SWEAT clock v03: 225 frames = five bars of 3/4 at 120 BPM (45 a bar, 15 a beat). c may be fractional.
0.0  sun on the scalp; the red cylinder's glow and the skin's heat build (the alarm)
1.1  the foreman grips the knob; 1.53 s the lever lands: the piston jumps, ONE stem lifts, one bead swells above it
2.2  he lets go (the lever springs back) and nods: job done
2.67 the valve bank opens in four groups, left to right, 5 frames apart; beads grow above each group
3.6  two beads right of the window merge; the drop runs down past the window, catches under the brow (4.83 s),
     slides along it, touches the lashes with the eye still open (5.17 s)
5.27 half shut; 5.3 shut; 5.37 squeeze; the beads pull back; 5.8 reopening through half; the heat fades
the towel man sweats from 2 s on and keeps wiping"""
import numpy as np
N=225; BAR=45; BEAT=15
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def win(c,a,b,c2,d): return ss((c-a)/(b-a))*(1-ss((c-c2)/(d-c2)))
def beam_k(c): return 1.0-0.45*ss((c-95)/35)+0.45*ss((c-186)/36)
def glow(c):     # builds to the push, cools, dips, and starts building again into frame 0; a flicker with whole cycles per loop
    base=0.25+0.75*ss(c/46)*(1-ss((c-60)/60))-0.2*win(c,150,175,176,224)
    return base+0.07*np.sin(2*np.pi*15*c/N)+0.04*np.sin(2*np.pi*23*c/N+1.0)
def heat(c): return 0.35+0.65*ss(c/46)-0.65*ss((c-120)/70)+0.0*c        # hottest from the push until the sweat runs
def pose(c): return 1 if c<33 else 5 if c<41 else 'm' if c<46 else 9 if c<66 else 'r2' if c<69 else 'r4' if c<72 else 1
def piston(c): return 9*np.exp(-np.clip(c-46,0,None)/5)*np.sin(np.clip(c-46,0,None)*0.9+1.2) if c>=46 else 0.0
FEAT=7                                                  # the stem under the first outlet (x 622)
def stem_lift(c,i,group):
    up=0.0
    if i==FEAT: up=max(up,11*win(c,46,49,170,180))
    if group>3: return up
    t0=80+5*group; up=max(up,9*win(c,t0,t0+3,162,176))
    return up
def nod(c): return -8*win(c,73,78,84,92)
T_OB=(52,66); GROW=10
def group_start(g): return 83+5*g
def grow(c,t0): u=(c-t0)/GROW; return 0.0 if u<=0 else float(min(1.0,ss(u)*(1+0.12*np.sin(np.pi*np.clip(u,0,1)))))
def retract(c): return 1.0-ss((c-162)/20)          # grill 2: they dry where they sit (fade), no pulling back
T_MERGE=(108,114); T_RUN=(118,155)
U_BROW=0.744
def run(c):
    if c<T_RUN[0] or c>=159: return None
    if c<145: return float(U_BROW*((c-T_RUN[0])/(145-T_RUN[0]))**1.5)
    if c<149: return float(U_BROW+0.012*ss((c-145)/4))
    if c<155: return float(U_BROW+0.012+(1-U_BROW-0.012)*ss((c-149)/6))
    return 1.0
def eye_state(c):
    if c<158: return 'open',0
    if c<159: return 'half',0
    if c<161: return 'shut',0
    if c<169: return 'shut',ss((c-161)/2)*(1-ss((c-166)/3))          # squeeze 161-168: the lower lid rises
    if c<172: return 'shut',0
    if c<175: return 'half',0
    return 'open',0
def towel_sweat(c): return ss((c-60)/20)*(1-ss((c-176)/20))
if __name__=='__main__':
    import sys
    fails=[]
    for name,fn in (('beam',beam_k),('glow',glow),('heat',heat),('nod',nod),('piston',piston),('towel',towel_sweat)):
        a=float(fn(0)); b=float(fn(N-1e-6))
        if abs(a-b)>0.03: fails.append('%s: frame 0 %.3f, last %.3f'%(name,a,b))
    for i in range(17):
        if stem_lift(N-1,i,0)>0.05: fails.append('stem %d still up at the end'%i)
    if eye_state(N-1)[0]!='open' or pose(N-1)!=pose(0): fails.append('eye or pose')
    for f in fails: print('FAIL',f)
    print('NO SWEAT clock v03: %d frames'%N); sys.exit(1 if fails else 0)

# ---- breathing (grill: each his own rhythm, on the story; all hold their breath while the eye is shut)
def _rate(c,who):
    if 159<=c<186: return 0.0                                      # the drop is on the lashes: nobody breathes
    if who=='op':  return 1/45 + (1/15-1/45)*win(c,62,68,105,113)   # calm a bar a breath; panting after the push
    if who=='left': return 1/45
    return 1/36                                                    # the towel man: the hottest
_bc=np.arange(0,N+0.5,0.5)
def _phase_table(who):
    r=np.array([_rate(c,who) for c in _bc]); P=np.concatenate([[0],np.cumsum((r[1:]+r[:-1])/2*0.5)])
    K=max(1,round(P[-1])); return P*K/P[-1]                        # whole breaths per loop, so it closes
_PH={w:_phase_table(w) for w in ('op','left','towel')}
def breath(c,who):
    """chest rise as a fraction of the torso's height (0 = exhaled)"""
    ph=float(np.interp(c%N,_bc,_PH[who])); amp=0.012
    if who=='op': amp=0.012+0.013*win(c,62,68,105,113)
    return amp*0.5*(1-np.cos(2*np.pi*ph))
