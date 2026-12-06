"""OVERTHINKER: everything as a function of the frame clock c (0..225, fractional for 60 fps).
225 frames = five bars of 3/4 at 120 BPM, 15 frames a beat.

0       frame 0: he stands at the top pointing at the thought, which sits in the top ring
9-12    he leans in and pokes it (12: the touch; never on frame 0)
13-72   it rolls off along the rail, faster and faster, and clanks into the bottom ring at 72; he recoils (13-23)
        then walks down the stairs after it (24-92); the big man's eye rolls up, brow pinched (16-78)
96-     he gets behind it; the big man's eye squeezes shut for the whole climb (96-198)
105,120,135  heave, heave, heave: one step each, on the beat
150     it slips back a step and nearly flattens him (150-156); he catches it (156-164)
165,178 two fast heaves; 190-200 he shoves it across the top into the ring (200: clank)
202-211 he lets go and straightens: "There."  212- the finger comes up again: "But what if..."  Frame 225 = frame 0.
"""
import numpy as np
N=225; BEAT=15; BR=105.0
POKE=12; ROLL0=13; LAND=72
def ease(t): t=min(1.0,max(0.0,t)); return t*t*(3-2*t)
def ramp(c,a,b): return ease((c-a)/(b-a))

# ---- where things stand
TOP=(681.0,396.0); BOT=(225.0,640.0)                       # the ball at rest in the top ring and in the bottom ring
S=[BOT,(325.0,555.0),(392.0,508.0),(458.0,462.0),(560.0,415.0),TOP]   # the ball on each step going up (S[4] = on the platform)
FEET=[(178.0,742.0),(255.0,660.0),(322.0,615.0),(390.0,568.0),(500.0,517.0)]   # floor by the bottom ring, three treads, the platform

# ---- the rail: the ball's centre from the top ring round to the bottom ring (a Catmull-Rom curve, by arc length)
_W=np.array([TOP,(735,389),(800,391),(862,404),(908,436),(922,486),(894,536),(826,572),(746,591),(620,603),(483,613),(350,630),(268,640),BOT],float)
def _cr(P,n=40):
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            out.append(0.5*((2*Q[i])+(-Q[i-1]+Q[i+1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(-Q[i-1]+3*Q[i]-3*Q[i+1]+Q[i+2])*t**3))
    return np.array(out+[P[-1]])
RAIL=_cr(_W); _d=np.r_[0,np.cumsum(np.hypot(*np.diff(RAIL,axis=0).T))]; RAIL_LEN=_d[-1]
def rail(u):
    """Point at fraction u (0..1) of the rail's length."""
    s=u*RAIL_LEN; return np.interp(s,_d,RAIL[:,0]),np.interp(s,_d,RAIL[:,1])

# ---- the climb: (start frame, end frame, from step, to step)
HEAVES=[(105,115,0,1),(120,130,1,2),(135,145,2,3),(150,156,3,2),(165,174,2,3),(178,187,3,4),(190,200,4,5)]
SLIP=(150,156)
def ball(c):
    """Centre (x,y) of the ball."""
    if c<ROLL0: return TOP
    if c<LAND: return rail(((c-ROLL0)/(LAND-ROLL0))**1.9)            # gathers speed all the way down
    pos=S[0]
    for a,b,i,j in HEAVES:
        if c>=b: pos=S[j]
        elif c>=a:
            t=(c-a)/(b-a); (x0,y0),(x1,y1)=S[i],S[j]
            if (a,b)==SLIP: t=t*t; return x0+(x1-x0)*t,y0+(y1-y0)*t          # it drops back, accelerating
            t=ease(t); lift=14*np.sin(np.pi*t) if j<5 else 6*np.sin(np.pi*t)  # up and over the edge
            return x0+(x1-x0)*t,y0+(y1-y0)*t-lift
    x,y=pos
    if LAND<=c<LAND+10: y+=-5*np.exp(-(c-LAND)/3)*abs(np.sin(np.pi*(c-LAND)/5))      # a small bounce in the bottom ring
    if 156<=c<165: x+=1.5*np.sin(c*2.4)                                               # it trembles while he holds it
    return x,y

def turn(c,_n=450):
    """How far the marble has turned (degrees): it rolls without slipping, so the turn is the travel in x over the radius."""
    cs=np.linspace(0,c,max(2,int(c*2)+1)); xs=np.array([ball(t)[0] for t in cs]); return float(np.degrees((xs[-1]-xs[0])/BR)) if len(cs)<3 else float(np.degrees(np.sum(np.diff(xs))/BR))

# while he pushes, his hands stay on the ball: per resting place of the ball, how far he is tipped back (degrees, the
# stairs' slope under his feet) and where on the ball his hands are (unit vector from its centre)
_g=lambda rot,th: (float(rot),(-float(np.cos(np.radians(th))),float(np.sin(np.radians(th)))))      # tip, and the grip's angle below level
GRIP=[_g(0,18),_g(2,65),_g(24,40),_g(16,45),_g(24,15),_g(0,-10)]   # searched so that both feet land on the treads (README)
def _grip(j): return GRIP[j]
def man(c):
    """('free', pose, feet x, feet y, in front of the ball)  or  ('hands', pose, tip, grip dx, grip dy)"""
    T=FEET[4]
    if c<9: return ('free','stand',*T,True)
    if c<ROLL0: return ('free','poke',T[0]+4*ramp(c,9,12),T[1],True)
    if c<24: return ('free','recoil',T[0]-10*ramp(c,13,17),T[1],True)
    if c<94:                                                    # down the stairs after it, a tread every 17 frames
        k=min((c-24)/17.0,3.999); i=int(k); f=ease(min(1,(k-i)/0.55)); (x0,y0),(x1,y1)=FEET[4-i],FEET[3-i]
        return ('free','walk_a' if int(c//5)%2==0 else 'walk_b',x0+(x1-x0)*f,y0+(y1-y0)*f,c>=LAND+3)
    if c<105: return ('hands','push_1',*_flat(GRIP[0]))            # he gets behind it and sets his hands
    j=0
    for a,b,i,jj in HEAVES:
        if c>=b: j=jj; continue
        if c>=a:
            t=(c-a)/(b-a); (r0,(x0,y0)),(r1,(x1,y1))=GRIP[i],GRIP[jj]
            if (a,b)==SLIP: f=t*t; return ('free','recoil',292-64*f,660+55*f,True)          # it comes back at him: he is driven a tread down
            if jj==5: f=ease(t); return ('free','push_4',340+118*f,566-44*f,True)             # across the top, walking it into the ring
            pose=('push_1','push_2','push_3','push_4')[min(3,int(t*4))]
            return ('hands',pose,r0+(r1-r0)*t,x0+(x1-x0)*t,y0+(y1-y0)*t)
        break
    if c>=200:
        if c<212: return ('free','push_4',T[0]-18*(1-ramp(c,200,206)),T[1],True)   # hands off, straightening: "There."
        return ('free','stand',*T,True)                                            # and the finger comes up again
    if SLIP[1]<=c<165: return ('hands','push_1',*_flat(GRIP[2]))                   # caught: braced low
    return ('hands','push_2' if j<5 else 'push_4',*_flat(GRIP[j]))
def _flat(g): return (g[0],g[1][0],g[1][1])

def face(c):
    if 16<=c<78: return 'up'
    if 96<=c<198: return 'shut'
    return 'calm'

def check():
    assert ball(0)==TOP and np.allclose(ball(224.999),TOP) and man(0)==man(224)==('free','stand',*FEET[4],True) and face(0)==face(224)=='calm'
    assert abs(turn(225))<0.5, turn(225)
    assert np.allclose(ball(LAND),BOT,atol=6) and POKE>0
    sp=[np.hypot(*(np.array(ball(c+0.5))-np.array(ball(c)))) for c in np.arange(0,225,0.5)]
    print('timeline ok | rail %.0f px | fastest ball %.1f px a half-frame at c=%.1f | turn at 72: %.0f deg, at 225: %.2f'%(RAIL_LEN,max(sp),np.argmax(sp)/2,turn(72),turn(225)))
if __name__=='__main__': check()
