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
    return base+0.07*np.sin(2*np.pi*15*c/N)+0.04*np.sin(2*np.pi*23*c/N+1.0)+0.16*np.sin(2*np.pi*pump_phase(c))   # brighter on each compression
def heat(c): return 0.35+0.65*ss(c/46)-0.65*ss((c-120)/70)+0.0*c        # hottest from the push until the sweat runs
def pose(c):
    """which crew drawing: 01 waiting, 02 reaching, 05 grip, m push, 09 thrown, r2/r4 recoil, d3/d2 dusting (palms apart/together)"""
    if c<8: return 1
    if c<11: return 2                                   # his hand comes down to the knob: source 02 is motion-blurred, so 3 frames only
    if c<25: return 5                                   # he braces
    if c<46: return 'm'                                 # and leans on a lever that fights back: 0.7 s under strain
    if c<66: return 9
    if c<69: return 'r2'
    if c<72: return 'r4'
    if c<DUST_END: return 'd2'                         # one drawing for his whole body; only his top hand moves (rub)
    return 1                                            # he sees the flood: the grin goes
CLAPS=(75,84,93); DUST_END=102                          # three brushes; he grins until the beads are plainly out
def rub(c):
    """px his top hand slides along his palm: out and back, three strokes, each a little smaller"""
    if not (72<=c<DUST_END): return 0.0
    k=[i for i,a in enumerate(CLAPS) if c>=a-3]; i=k[-1] if k else 0; u=(c-(CLAPS[i]-3))/9.0
    return float(14*(0.85**i)*np.sin(np.pi*np.clip(u,0,1))) if u<=1 else 0.0
# ---- the red cylinder pumps: faster as the heat builds, dead after the lever dumps the pressure, idling again by the end
def _pump_rate(c):
    if 158<=c<172: return 0.0                           # the machine stops while the eye is squeezed
    return (1/24+(1/9-1/24)*ss(c/44))*(1-ss((c-46)/4)) + (1/30)*ss((c-70)/30) + (1/24-1/30)*ss((c-190)/30)
_pc=np.arange(0,N+0.5,0.5); _pr=np.array([_pump_rate(c) for c in _pc])
_PP=np.concatenate([[0],np.cumsum((_pr[1:]+_pr[:-1])/2*0.5)]); PUMPS=max(1,round(_PP[-1])); _PP=_PP*PUMPS/_PP[-1]
def strain(c): return float(2.6*ss((c-25)/14)*(1-ss((c-45)/2))*np.sin(2*np.pi*c/3.7)) if 25<=c<47 else 0.0   # px, a tremble that grows through the push
PUMP_A=11.0                                             # px at 1080: about 3 px on a phone, in the brightest spot of the frame
def pump_phase(c): return float(np.interp(c%N,_pc,_PP))
def piston(c):
    jump=9*np.exp(-np.clip(c-46,0,None)/5)*np.sin(np.clip(c-46,0,None)*0.9+1.2) if c>=46 else 0.0
    return jump+PUMP_A*np.sin(2*np.pi*pump_phase(c))
FEAT=7                                                  # the stem under the first outlet (x 622)
def stem_lift(c,i,group):
    up=0.0
    if i==FEAT: up=max(up,11*win(c,46,49,170,180))
    if group>3: return up
    t0=80+5*group; up=max(up,9*win(c,t0,t0+3,162,176))
    return up
def nod(c): return 0.0                                   # the nod did not read at phone size: the dusting replaces it
T_OB=(44,54); GROW=10                                  # u=0.2 on frame 46: the bead clears the paint floor as the lever lands
BEAD_MIN=0.8                                           # pdrop discards anything this small or smaller
HSIZE_LO=0.55                                          # smallest stem scale (rig)
OB_R=18.5                                              # the outlet above the first stem
BEAD_K=0.92                                            # mute test: the flood read only from 3.5 s; beads read from the first row now
def bead_r(g,r,hsize,s2=0.0):
    """Radius a bead asks to be painted at. The 1.5 on the first bead is applied by the caller."""
    return r*BEAD_K*hsize*g*(1.0+0.22*s2)
def first_bead_g(c):
    g=grow(c,T_OB[0])
    return 0.0 if g<=0 else min(1.9,g*1.9)          # mute test: both viewers missed the single bead, so it is big
STEMX=[225,285,345,405,465,520,573,622,668,712,752,790,826,858,890,918,943]
def stem_group(x):
    """The lip turns down at column 905. The last two stems sit in that corner and stay."""
    return 0 if x<380 else 1 if x<600 else 2 if x<770 else 3 if x<905 else 99
FALL_F=5
def drip_y(c,t0,ly):
    """y of a lip drip after it lets go. Frame t0+16 is the arrival; every later frame sits on that same y."""
    if c<t0+11: return None
    f=min(c-(t0+11),FALL_F)
    return ly+18+9*f*f
EYE_OPEN=175
def tune_cut(fr):
    """0 through the shut eye. The three-frame return ends on EYE_OPEN, so that frame is already open."""
    back=EYE_OPEN-3
    return 1-np.clip((fr-157.9)/0.45,0,1)*(1-np.clip((fr-back)/3,0,1))
def group_start(g): return 83+5*g
def grow(c,t0): u=(c-t0)/GROW; return 0.0 if u<=0 else float(min(1.0,ss(u)*(1+0.12*np.sin(np.pi*np.clip(u,0,1)))))
def retract(c,delay=0.0):
    """Each bead dries where it sits, in its own time (delay 0-32 frames): mute test 2, both viewers saw them all vanish in one step."""
    return 1.0-ss((c-164-delay)/20)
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
    if c<EYE_OPEN: return 'half',0
    return 'open',0
def towel_sweat(c): return ss((c-60)/20)*(1-ss((c-176)/20))
# ---- breathing (grill: each his own rhythm, on the story; all hold their breath while the eye is shut)
def _rate(c,who):
    if 159<=c<EYE_OPEN: return 0.0                                 # shut from 159; breathing starts again on EYE_OPEN
    if who=='op':  return 1/45 + (1/15-1/45)*win(c,62,68,105,113)   # calm a bar a breath; panting after the push
    if who=='left': return 1/45
    return 1/36                                                    # the towel man: the hottest
_bc=np.arange(0,N+0.5,0.5)
def _phase_table(who):
    r=np.array([_rate(c,who) for c in _bc]); P=np.concatenate([[0],np.cumsum((r[1:]+r[:-1])/2*0.5)])
    K=max(1,round(P[-1])); return P*K/P[-1]                        # whole breaths per loop, so it closes
_PH={w:_phase_table(w) for w in ('op','left','towel')}
def breath(c,who):
    """chest rise as a fraction of the torso's height (0 = exhaled). 1.2 % calm, 2.5 % while he pants."""
    ph=float(np.interp(c%N,_bc,_PH[who])); amp=0.012
    if who=='op': amp=0.012+0.006*win(c,62,68,105,113)      # was 0.013: it squeezed his neck
    return amp*0.5*(1-np.cos(2*np.pi*ph))
if __name__=='__main__':
    import sys
    fails=[]
    clocks=(('beam',beam_k),('glow',glow),('heat',heat),('nod',nod),('piston',piston),('towel',towel_sweat))
    clocks+=tuple(('breath_'+w,(lambda w: (lambda c: breath(c,w)))(w)) for w in ('op','left','towel'))
    for name,fn in clocks:
        v=np.array([float(fn(c)) for c in range(N)])
        wrap=abs(float(v[0]-v[-1])); worst=float(np.abs(np.diff(v)).max()) if N>1 else 0.0
        if wrap>max(0.03,worst): fails.append('%s: seam step %.3f, busiest step %.3f'%(name,wrap,worst))
    for g in (0,1,2,3,99):
        for i in range(17):
            if stem_lift(N-1,i,g)>0.05: fails.append('stem %d group %s still up at the end'%(i,g))
    if eye_state(N-1)[0]!='open' or pose(N-1)!=pose(0): fails.append('eye or pose')
    if any(_rate(c,'op')==0 for c in range(EYE_OPEN,EYE_OPEN+11)): fails.append('breath still held after the eye opens')
    if any(_rate(c,'op')>0 for c in range(159,EYE_OPEN)): fails.append('breath during the shut eye')
    if bead_r(first_bead_g(46),OB_R,HSIZE_LO)<=BEAD_MIN: fails.append('bead still empty on the lever frame')
    if 160+11+FALL_F!=176: fails.append('first plink is not the arrival frame')
    i890=STEMX.index(890)
    if stem_group(890)!=3 or stem_lift(100,i890,stem_group(890))<8: fails.append('stem 890 stays down')
    if stem_group(918)!=99 or stem_group(943)!=99: fails.append('corner stems should stay')
    if stem_lift(100,STEMX.index(918),stem_group(918))>0.05: fails.append('a corner stem lifts')
    t0=160; hit=t0+11+FALL_F
    if drip_y(hit+1,t0,500)!=drip_y(hit,t0,500): fails.append('drip sits off the y it arrived on')
    if abs(drip_y(hit,t0,500)-drip_y(hit-1,t0,500))>81.01: fails.append('drip jump larger than the last fall step')
    if tune_cut(EYE_OPEN)<0.999: fails.append('tune still down on the frame the eye opens')
    if tune_cut(EYE_OPEN-3)>0.001: fails.append('tune returns before the eye starts to open')
    if tune_cut(160)>0.001: fails.append('tune plays through the shut eye')
    for f in fails: print('FAIL',f)
    print('NO SWEAT clock v03: %d frames'%N); sys.exit(1 if fails else 0)
