"""OVERTHINKER v2: everything as a function of the frame clock c (0..225, fractional for 60 fps).
225 frames = five bars of 3/4 at 120 BPM, 15 frames a beat.

0       frame 0: he stands at the top with his finger up at the thought ("But what if..." runs over the seam)
9-12    he leans in and pokes it (12: the touch; never on frame 0)
13-45   it rolls off along the rail, faster and faster, and slams into the bottom ring at 45 (a second of fall
        against three and a half of climbing); the skull jolts, dust, the big man winces (45-53)
13-70   he recoils, then hurries down the stairs after it; the big man's eye rolls up while it rumbles (16-45)
72-     he hugs it from behind (seen from the back) and hauls it out of the ring: heave 1 (80-92)
100,118 heave 2, heave 3: each strains with nothing moving, then gives; the ball goes up the riser and over the edge
133     it slips back a step and drives him down with it (133-139); he holds it, shaking (139-148)
148-163 one big heave, two steps at once; 166-178 he walks it across the top into the ring (178: clank, 181: a tiny bell)
184-213 fists up for a second: "Finally."  The big man's face lets go; the bead of sweat on his temple is gone.
214-    the finger comes up again.  Frame 225 = frame 0.
"""
import numpy as np
N=225; BEAT=15; BR=105.0
POKE=12; ROLL0=13; LAND=45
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
HEAVES=[(80,92,0,1),(100,110,1,2),(118,128,2,3),(133,139,3,2),(148,163,2,4),(166,178,4,5)]   # after the slip: one big heave, two steps at once
SLIP=(133,139); TOPPED=178; VICTORY=(184,214); STRAIN=0.42                    # the first 42 % of a heave is strain: nothing moves
def heave_t(t): return max(0.0,(t-STRAIN)/(1-STRAIN))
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
            if j==5: t=ease(t); return x0+(x1-x0)*t,y0+(y1-y0)*t-6*np.sin(np.pi*t)   # walked across the top
            u=heave_t(t)
            if u<=0: return x0+1.2*np.sin(c*2.6),y0                           # straining: it only trembles
            if j-i==2:                                                        # the big heave: over two edges without stopping
                k=min(1,int(u*2)); u=u*2-k; (x0,y0),(x1,y1)=S[i+k],S[i+k+1]
            fy=ease(min(1.0,u*1.7)); fx=ease(max(0.0,(u-0.25)/0.75))          # up the riser first, then over the edge
            return x0+(x1-x0)*fx,y0+(y1-y0)*fy-10*np.sin(np.pi*fx)
    x,y=pos
    if LAND<=c<LAND+10: y+=-7*np.exp(-(c-LAND)/3)*abs(np.sin(np.pi*(c-LAND)/5))      # it bounces in the bottom ring
    if SLIP[1]<=c<148: x+=1.5*np.sin(c*2.4)                                           # it trembles while he holds it
    return x,y
def jolt(c):
    """The skull's inside jolts (px) when the ball lands, when he catches the slip, and when it drops into the top ring."""
    j=0.0
    for c0,amp in ((LAND,3.2),(SLIP[1],1.6),(TOPPED,1.8)):
        if c0<=c<c0+9: j+=amp*np.exp(-(c-c0)/2.4)*np.cos(np.pi*(c-c0)/1.6)
    return j
def dust(c): return (c-LAND)/16.0 if LAND<=c<LAND+16 else None

def rock(c):
    """Seated in the top ring the ball rocks and settles (degrees); still by 222, so the seam finds it at rest."""
    return 16*np.exp(-(c-TOPPED)/15)*np.sin(2*np.pi*(c-TOPPED)/13)*min(1,(222-c)/10) if TOPPED<=c<222 else 0.0

def turn(c,_n=450):
    """How far the marble has turned (degrees): it rolls without slipping, so the turn is the travel in x over the radius."""
    cs=np.linspace(0,c,max(2,int(c*2)+1)); xs=np.array([ball(t)[0] for t in cs]); return (float(np.degrees((xs[-1]-xs[0])/BR)) if len(cs)<3 else float(np.degrees(np.sum(np.diff(xs))/BR)))+rock(c)

# while he pushes, his hands stay on the ball: per resting place of the ball, how far he is tipped back (degrees, the
# stairs' slope under his feet) and where on the ball his hands are (unit vector from its centre)
_g=lambda rot,th: (float(rot),(-float(np.cos(np.radians(th))),float(np.sin(np.radians(th)))))      # tip, and the grip's angle below level
GRIP=[_g(0,18),_g(2,65),_g(24,40),_g(16,45),_g(24,15),_g(0,-10)]   # searched so that both feet land on the treads (README)
def _grip(j): return GRIP[j]
def man(c):
    """('free', pose, feet x, feet y, in front of the ball) | ('hands', pose, tip, grip dx, grip dy)
    | ('plant', pose, step)  feet where he stands braced below the ball on that step | ('behind', lift)"""
    T=FEET[4]
    if c<9: return ('free','stand',T[0]+1.6*np.sin(2*np.pi*c/15),T[1],True)        # the finger hovers: he cannot leave it alone
    if c<ROLL0: return ('free','poke',T[0]+4*ramp(c,9,12),T[1],True)
    if c<22: return ('free','recoil',T[0]-10*ramp(c,13,17),T[1],True)
    if c<72:                                                    # down the stairs after it in a hurry: a tread every 11 frames
        k=min((c-22)/11.0,3.999); i=int(k); f=ease(min(1,(k-i)/0.6)); (x0,y0),(x1,y1)=FEET[4-i],FEET[3-i]
        if k>=3.999: x1,y1=FEET[0]; f=1
        return ('free','walk_a' if int(c//3)%2==0 else 'walk_b',x0+(x1-x0)*f,y0+(y1-y0)*f,c>=LAND+3)
    if c<HEAVES[0][1]: return ('behind',)                       # he hugs it from behind and hauls it out of the ring
    j=1
    for a,b,i,jj in HEAVES[1:]:
        if c>=b: j=jj; continue
        if c>=a:
            t=(c-a)/(b-a); (r0,(x0,y0)),(r1,(x1,y1))=GRIP[i],GRIP[jj]
            if (a,b)==SLIP: return ('hands','push_1',r0+(r1-r0)*t,x0+(x1-x0)*t,y0+(y1-y0)*t)   # it drives him back down, hands still on it
            if jj==5: f=ease(t); return ('free','push_4',340+118*f,566-44*f,True)             # across the top, walking it into the ring
            u=heave_t(t)
            if u<=0: return ('plant','push_1',i)                # straining low, feet planted, nothing moves
            if jj-i==2: k=min(1,int(u*2)); v=u*2-k; (r0,(x0,y0)),(r1,(x1,y1))=GRIP[i+k],GRIP[i+k+1]; return ('hands','push_3' if v<0.5 else 'push_4',r0+(r1-r0)*v,x0+(x1-x0)*v,y0+(y1-y0)*v)
            return ('hands','push_3' if u<0.5 else 'push_4',r0+(r1-r0)*u,x0+(x1-x0)*u,y0+(y1-y0)*u)   # it gives: he steps up with it
        break
    if c>=TOPPED:
        if c<VICTORY[0]: return ('free','push_4',T[0]-18*(1-ramp(c,TOPPED,TOPPED+5)),T[1],True)   # hands off, straightening
        if c<VICTORY[1]: v=c-VICTORY[0]; return ('free','victory',T[0]-6-34*ramp(v,0,26),T[1]-36*abs(np.sin(np.pi*v/10))*np.exp(-v/90),True)   # fists up, three real jumps that carry him back from the ball: "Finally."
        s=1-ramp(c,VICTORY[1],222); return ('free','stand',T[0]-40*s+1.6*np.sin(2*np.pi*c/15),T[1]-5*abs(np.sin(np.pi*(c-VICTORY[1])/4))*(s>0),True)   # he shuffles back to it, and the finger comes up again, hovering
    if SLIP[1]<=c<148: return ('plant','push_1',2)                                 # caught: braced low, shaking
    return ('plant','push_2',j)
def _flat(g): return (g[0],g[1][0],g[1][1])
# moments at which his pose and footing change at once; his feet are carried over 4 frames instead of jumping
SWITCH=sorted([a+STRAIN*(b-a) for a,b,i,j in HEAVES[1:-1] if (a,b)!=SLIP]+[b for a,b,i,j in HEAVES[1:-1]]+[SLIP[0]])
def bead(c):
    """The bead of sweat on the big man's temple: (x, y, size 0..1) or None. It gathers as the climb starts, runs down, and is gone by the victory."""
    a,b=HEAVES[0][0]+6,TOPPED+8
    if not a<=c<b: return None
    t=(c-a)/(b-a); run=ease(max(0.0,(t-0.25)/0.75))
    return 402-26*run+3*np.sin(run*9),806+190*run**1.3,min(1.0,t/0.2)*(1-ramp(c,TOPPED,b))

def face(c):
    if c<LAND or c>=218: return 'up'                 # he feels the doubt coming (from 218, over the seam) and watches it go
    if LAND<=c<LAND+8: return 'shut'                 # the wince at the impact
    if HEAVES[0][0]<=c<TOPPED+3: return 'shut'       # the whole climb
    return 'calm'

def check():
    assert ball(0)==TOP and np.allclose(ball(224.999),TOP) and man(0)[1]==man(224)[1]=='stand' and abs(man(225-1e-6)[2]-man(0)[2])<0.01 and face(0)==face(224)=='up'
    assert abs(turn(225))<0.5, turn(225)
    assert np.allclose(ball(LAND),BOT,atol=8) and POKE>0 and abs(jolt(224))<0.01 and dust(224) is None
    sp=[np.hypot(*(np.array(ball(c+0.5))-np.array(ball(c)))) for c in np.arange(0,225,0.5)]
    print('timeline ok | rail %.0f px | fastest ball %.1f px a half-frame at c=%.1f | turn at landing: %.0f deg, at 225: %.2f | fall %.1f s, climb %.1f s, victory %.1f s'%(RAIL_LEN,max(sp),np.argmax(sp)/2,turn(LAND),turn(225),(LAND-ROLL0)/30,(TOPPED-HEAVES[0][0])/30,(VICTORY[1]-VICTORY[0])/30))
if __name__=='__main__': check()
