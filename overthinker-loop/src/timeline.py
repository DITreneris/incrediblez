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
            if u<=0:                                                          # straining: it only trembles
                if (a,b)==SAG:                                                # once, it wins a little: sags back 5 px towards the step below, then he holds it
                    (px,py)=S[i-1]; n=np.hypot(x0-px,y0-py); s=5*np.sin(np.pi*min(1.0,t/STRAIN))
                    return x0+(px-x0)/n*s+1.2*np.sin(c*2.6),y0+(py-y0)/n*s
                return x0+1.2*np.sin(c*2.6),y0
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

def _rise(c):
    """Turn (degrees) from going straight up or down a riser: pressed against it, the ball rolls on it."""
    cs=np.arange(LAND,max(LAND,c)+0.25,0.5); 
    if len(cs)<2: return 0.0
    p=np.array([ball(t) for t in cs]); d=np.diff(p,axis=0); v=(np.abs(d[:,0])<0.5*np.abs(d[:,1]))
    return float(np.degrees(np.sum(-d[v,1])/BR))
RISE_ALL=None
def turn(c,_n=450):
    """How far the marble has turned (degrees): it rolls without slipping (travel in x over the radius, plus the risers);
    what the risers add is taken back, unseen, during the fast fall, so frame 225 shows the crack as frame 0 does."""
    global RISE_ALL
    if RISE_ALL is None: RISE_ALL=_rise(TOPPED)
    cs=np.linspace(0,c,max(2,int(c*2)+1)); xs=np.array([ball(t)[0] for t in cs])
    base=float(np.degrees((xs[-1]-xs[0])/BR)) if len(cs)<3 else float(np.degrees(np.sum(np.diff(xs))/BR))
    give=-RISE_ALL*ramp(c,ROLL0,LAND) if c>=ROLL0 else 0.0
    return base+rock(c)+_rise(min(c,TOPPED))+give

# while he pushes, his hands stay on the ball: per resting place of the ball, how far he is tipped back (degrees, the
# stairs' slope under his feet) and where on the ball his hands are (unit vector from its centre)
_g=lambda rot,th: (float(rot),(-float(np.cos(np.radians(th))),float(np.sin(np.radians(th)))))      # tip, and the grip's angle below level
GRIP=[_g(0,18),_g(2,65),_g(24,40),_g(16,45),_g(24,15),_g(0,-10)]   # searched so that both feet land on the treads (README)
def _grip(j): return GRIP[j]
def man(c):
    """('free', pose, feet x, feet y, in front of the ball) | ('hands', pose, tip, grip dx, grip dy)
    | ('plant', pose, step)  feet where he stands braced below the ball on that step | ('behind', lift)"""
    T=FEET[4]
    if c<9: return ('free','top15',T[0]+1.6*np.sin(2*np.pi*c/15),T[1],True)        # the finger hovers: he cannot leave it alone
    if c<ROLL0: return ('free','top16',T[0]+26*ramp(c,9,12),T[1],True)          # he leans in: the fingertip meets the ball at 12
    if c<22:                                                    # it goes: startled, he turns round (more16_b 7-11) and sets off after it
        for a,b,pose in TURN:
            if a<=c<b: return ('free',pose,T[0]-6*ramp(c,13,22),T[1],True)
    if c<72:                                                    # down the stairs after it in a hurry, facing the way he goes: a tread every 11 frames
        if c>=70: return ('free','more16',*FEET[0],True)            # crouching behind it, arms open, about to lift
        if c>=66: return ('free','more12',*FEET[0],True)            # at the bottom, out of breath, hands on his knees
        k=(c-22)/11.0; i=int(k); t=k-i; U,D=FEET[4-i],FEET[3-i]
        P=STEP_DOWN[i%2]; j=0 if t<0.27 else 1 if t<0.5 else 2 if t<0.75 else 3
        pose,foot,on=P[j]; return ('foot',pose,foot,*(U if on=='U' else D),c>=FRONT_FROM)   # behind the ball high on the stairs, in front of it from tread 2 down
    if c<HEAVES[0][1]: return ('behind',)                       # he hugs it from behind and hauls it out of the ring
    return climb(c)
def climb(c):
    """v4: pushing it up (push16_b). He leans from a tread or two below the ball: ('lean', poses, foot, tread, spot).
    poses: the first that needs a tilt of 15 degrees or less to put his palms on the ball, else the one needing least.
    spot: px along the tread from its standing spot (fixed per tread so his feet stay put), or None to skid."""
    if c>=TOPPED: return top(c)
    BR_=['pushb15']                                                                   # braced: feet wide, leaning into it
    UP=lambda k: k<=1                                                                 # on the floor and tread 1 the ball is above him: he pushes up
    for a,b,i,jj in HEAVES[1:]:
        if c>=b: continue
        k0=1 if (a,b)==BIG else KT[i]
        if c<a:                                                                       # between heaves: hands on it (at rest 3 he wipes his brow)
            if i==1 and c<HEAVES[0][1]+4: return ('lean',['more02','more04']+BR_,'back',k0,DX[k0])   # out of the lift, still crouched, pushing up (the least move of his head, 106 px)
            return ('lean',(['more06'] if i==3 else ['more01','more03'])+BR_ if UP(k0) else BR_,'back',k0,DX[k0])
        t=(c-a)/(b-a)
        if (a,b)==SLIP:                                                               # it drives him back down, heels skidding
            return ('lean',['pushb13'],'back',1,None) if t<0.5 else ('lean',['pushb14'],'back',1,None)
        if jj==5:                                                                     # across the top: a last long shove, then up onto the last tread
            return ('lean',['pushb16'],'back',2,DX[2]) if t<0.45 else ('lean',['pushb04','pushb05'],'back',3,DX[3])
        u=heave_t(t)
        if u<=0:                                                                      # straining: knees bent and teeth bared, then a shoulder under it
            return ('lean',(['more02' if t<0.5*STRAIN else 'more04','more04'] if UP(k0) else ['pushb09' if t<0.5*STRAIN else 'pushb10'])+BR_,'back',k0,DX[k0])
        k1=KT[jj]
        if k1==k0: return ('lean',(['more03','more01'] if UP(k0) else [])+['pushb03' if u<0.5 else 'pushb07','pushb04'],'back',k0,DX[k0])   # it gives, he keeps his feet
        if u<0.25: return ('lean',(['more03'] if UP(k0) else [])+['pushb03','pushb04'],'back',k0,DX[k0])     # it gives: push, front foot up, step up
        mid=(['more05'] if UP(k0) else [])+['pushb04']
        if u<0.45: return ('lean',mid,'back',k0,DX[k0])
        if u<0.85:                                                                    # the trailing foot is carried up to the new tread
            f=ease((u-0.45)/0.4); (x0,y0),(x1,y1)=T_(k0),T_(k1); return ('lean',mid,'back',(x0+(x1-x0)*f,y0+(y1-y0)*f-10*np.sin(np.pi*f)),0)
        return ('lean',(['more03'] if UP(k1) else [])+['pushb07','pushb03'],'back',k1,DX[k1])
    return ('lean',['more04']+BR_,'back',1,DX[1])                                     # caught on the lower tread: a shoulder under it, holding (139-148)
TURN=[(13,15,'more07'),(15,17,'more08'),(17,18.5,'more09'),(18.5,20,'more10'),(20,22,'more11')]
KT={1:0,2:1,3:1,4:2}
def T_(k): return (FEET[k][0]+DX[k],FEET[k][1])
SAG=(118,128)                                # the heave where the ball sags back before it gives                         # the tread he leans from while the ball rests on step i
BIG=(148,163)                                # after the slip he starts the big heave from tread 1
DX={0:0,1:-15,2:-15,3:0}                     # where on each tread (px from its standing spot); the floor is cut by the skull left of 0
def top(c):
    T=FEET[4]
    if c>=TOPPED:                                               # the top: let go, two jumps that carry him back, a fist pump, a breath, two steps back to it
        for a,b,pose,x0,x1,lift in TOP_SEQ:
            if a<=c<b:
                u=(c-a)/(b-a); return ('free',pose,T[0]+x0+(x1-x0)*u,T[1]-lift*np.sin(np.pi*u),True)
        return ('free','top15',T[0]+1.6*np.sin(2*np.pi*c/15),T[1],True)             # and the finger comes up again, hovering
# a step down from tread U to tread D, four drawings (walk16_b, mirrored): (pose, the foot that bears him, on U or D)
FRONT_FROM=58                                  # in front of the ball only on the floor: from tread 2 he looked as if he stood on it (tried 6 Dec)
STEP_DOWN=[[('down04','back','U'),('down01','front','D'),('down03','front','D'),('down02','back','D')],
           [('down08','back','U'),('down05','front','D'),('down06','front','D'),('down07','back','D')]]
# the top (top16_a): (from, to, pose, x from, x to (px from the platform spot), lift (px, an arc over the span))
TOP_SEQ=[(178,184,'top01',-18,-24,0),(184,187,'top04',-24,-24,0),(187,189,'top05',-24,-28,6),(189,194,'top06',-28,-38,40),(194,197,'top07',-40,-40,0),
         (197,201,'top08',-40,-40,0),(201,211,'top03',-40,-40,0),(211,214,'top12',-40,-40,0),(214,217,'top13',-40,-28,2),(217,220,'top14',-20,-8,2)]
RELIEF=(201,211); DOUBT=211                  # the long breath out, and the moment 'but what if' starts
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
    if c<LAND or c>=DOUBT: return 'up'               # the doubt: the big eyes open and roll up (from 211, over the seam) and watch it go
    if RELIEF[0]<=c<RELIEF[1]: return 'shut'         # the long breath out: the big face shuts its eyes with him
    if LAND<=c<LAND+8: return 'shut'                 # the wince at the impact
    if HEAVES[0][0]<=c<TOPPED+3: return 'shut'       # the whole climb
    return 'calm'

def check():
    assert ball(0)==TOP and np.allclose(ball(224.999),TOP) and man(0)[1]==man(224)[1]=='top15' and abs(man(225-1e-6)[2]-man(0)[2])<0.01 and face(0)==face(224)=='up'
    assert abs(turn(225))<0.5, turn(225)
    assert np.allclose(ball(LAND),BOT,atol=8) and POKE>0 and abs(jolt(224))<0.01 and dust(224) is None
    sp=[np.hypot(*(np.array(ball(c+0.5))-np.array(ball(c)))) for c in np.arange(0,225,0.5)]
    print('timeline ok | rail %.0f px | fastest ball %.1f px a half-frame at c=%.1f | turn at landing: %.0f deg, at 225: %.2f | fall %.1f s, climb %.1f s, victory %.1f s'%(RAIL_LEN,max(sp),np.argmax(sp)/2,turn(LAND),turn(225),(LAND-ROLL0)/30,(TOPPED-HEAVES[0][0])/30,(VICTORY[1]-VICTORY[0])/30))
if __name__=='__main__': check()
