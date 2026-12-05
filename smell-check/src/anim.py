import cv2,numpy as np,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import belt
N=225; H,W=1920,1080
PLATE=cv2.imread('build/plate.png').astype(np.float32)
LAY={}
def layer(n):
    if n not in LAY:
        l=np.load(f'build/layer_{n}.npy').astype(np.float32); LAY[n]=(l[...,:3],l[...,3:]/255.)
    return LAY[n]
def ease(u): u=min(max(u,0.0),1.0); return u*u*(3-2*u)
def back(u,o=0.06):            # arrive with a small jolt: overshoot then settle
    u=min(max(u,0.0),1.0); return ease(u)+o*np.sin(np.pi*u)**2*(u>0.6)*np.sin(np.pi*(u-0.6)/0.4)
# ---- three inspections of unequal length: fish 2.0 s, rose 2.5 s, perfume 3.0 s -----------------------------
ITEMS=('fish','rose','perfume'); LEN=(60,75,90); START=(0,60,135)
STEP=185.0                                   # one slot; three steps move the belt 592 px = one cleat cycle
SLOTS=(530.0,530-STEP,530-2*STEP)            # gate, middle, entry
def block(c):
    c%=N
    for k in (2,1,0):
        if c>=START[k]: return k,c-START[k],LEN[k]
def pose(c):
    k,t,L=block(c)
    if k==0:  # fish: swoon -> eyes pop, hand rises (m1, m5) -> pinch -> half recoil (m4) -> recoil -> wary
        return ('g07' if t<6 else 'm1' if t<9 else 'm5' if t<12 else 'g12' if t<18 else
                'm4' if t<21 else 'g11' if t<42 else 'g09')
    if k==1:  # rose: cautious, then melts (and stays melted while it is dropped)
        return 'g09' if t<15 else 'pleased'
    # perfume: three sniffs, delight, sinks (m3, m2) into the swoon
    return 'orig' if t<32 else 'm3' if t<54 else 'm2' if t<58 else 'g07'
def head_offset(c):
    """small moves of the whole officer layer: recoil jerk, three sniffs at the perfume"""
    k,t,L=block(c)
    if k==0 and 21<=t<30:   # recoil: jerk back and up, settle
        s=(t-21)/9; a=np.exp(-3*s)*np.cos(5*s); return 18*a,-9*a
    if k==2 and t<30:       # sniff, sniff, sniff: lean in 4, 6, 9 px
        for i,(t0,amp) in enumerate(((6,4),(15,6),(24,9))):
            if t0<=t<t0+8: s=(t-t0)/8; return -amp*np.sin(np.pi*s),0.0
    return 0.0,0.0
def sniff(c):
    """how hard the big nostril is drawing air (+) or wrinkling (-)"""
    k,t,L=block(c)
    if k==0:
        if t<9: return 0.65*np.sin(np.pi*t/9)
        if 8<=t<30: return -0.8*np.sin(np.pi*(t-8)/22)          # wrinkles at the fish
    if k==1 and t<30: return 0.9*np.sin(np.pi*t/30)            # one long sniff at the rose
    if k==2 and t<30:
        for t0 in (6,15,24):
            if t0<=t<t0+8: return (0.5+0.25*(t0>6)+0.25*(t0>15))*np.sin(np.pi*(t-t0)/8)
    return 0.0
def goods(c):
    k,t,L=block(c)
    drop0,drop1=L-27,L-17; mv0=L-15
    gate,mid,entry=ITEMS[k],ITEMS[(k+1)%3],ITEMS[(k+2)%3]
    u=back((t-mv0+1)/15.0); wob=np.sin(np.pi*min(max((t-mv0)/15,0),1))*2.0
    out=[]
    if t<drop0: out.append((gate,SLOTS[0],0.0,0.0))
    elif gate!='fish' and t<drop1+4:
        s=ease((t-drop0)/(drop1-drop0)); out.append((gate,SLOTS[0]+190*s,0.0,0.0))
    elif gate=='fish' and t<drop1+6:
        s=(t-drop0)/(drop1-drop0)
        g={'fish':260,'rose':170,'perfume':330}[gate]; spin={'fish':-20,'rose':-55,'perfume':-8}[gate]
        rattle=4*np.sin(s*20) if gate=='fish' else 0
        out.append((gate,SLOTS[0]-14*s,-g*s*s,spin*s+rattle))
    out.append((mid,SLOTS[1]+(SLOTS[0]-SLOTS[1])*u,0.0,wob))
    a=ENTRY_AT[k]                                       # sucked in by the big nose's inhale, round the nose tip
    if t>=a:
        f=(t-a)/11.0
        if f<1:                                        # in the air: a curve from below-left into the nostril
            q=f*f*(3-2*f); x=(1-q)**2*-70+2*(1-q)*q*-40+q*q*96
            y=(1-q)**2*1260+2*(1-q)*q*1110+q*q*belt.belt_y(96)
            out.append((entry,x,belt.belt_y(x)-y,-28*(1-q)+8*np.sin(np.pi*q),'in'))
        else:                                          # lands, hops along to its slot
            v=ease((t-a-11)/8.0); x=96+(SLOTS[2]-96)*v+(SLOTS[1]-SLOTS[2])*u
            out.append((entry,x,7*np.sin(np.pi*min(v*1.4,1))*(v<0.72),wob+3*np.sin(np.pi*v),'in'))
    return [o if len(o)==5 else o+('',) for o in out]
ENTRY_AT=(0,6,22)                                       # with the inhale: fish's first sniff, the rose's long one, the perfume's third
def belt_shift(c):
    """how far the belt has travelled (px along x) at frame c"""
    k,t,L=block(c); done=k*STEP
    return done+STEP*back((t-(L-15)+1)/15.0)
# ---- scent: particles drawn from the item at the gate into the keyhole ---------------------------------------
KEY=(673.0,768.0)
SRC={"fish":(518.0,824.0),"rose":(512.0,820.0),"perfume":(502.0,770.0)}
STYLE={'fish':dict(col=(95,150,105),n=26,size=(4,8),noise=9,curl=0,speed=2.0,alpha=0.75),
       'rose':dict(col=(150,120,235),n=20,size=(3,6),noise=2,curl=10,speed=1.4,alpha=0.7),
       'perfume':dict(col=(205,130,185),n=40,size=(2,4),noise=3,curl=4,speed=1.6,alpha=0.7)}
EMIT={'fish':-14,'rose':-12,'perfume':-20}     # block frame when the scent starts leaving the item (it is already at the gate)
RNG={n:np.random.default_rng(i+5) for i,n in enumerate(ITEMS)}
PH={n:RNG[n].uniform(0,1,60) for n in ITEMS}; JX={n:RNG[n].normal(0,1,(60,2)) for n in ITEMS}
def strength(c):
    k,t,L=block(c)
    return ITEMS[k],ease(t/6.0)*(1-ease((t-(L-30))/8.0))
_flow=np.cumsum([0.0]+[(1+1.6*max(sniff(c),0.0))/30.0 for c in range(N)])   # seconds of 'air' drawn, faster on inhale
FLOW_T=_flow[-1]
def blocked(c):
    k,t,L=block(c); return k==0 and 9<=t<42                 # nose pinched / recoiling: the fish smell can't get in
def scent(o,c):
    lay=np.zeros((H,W),np.float32); colsum=np.zeros((H,W,3),np.float32); any_=False
    for k,n in enumerate(ITEMS):
        L=LEN[k]; tr=(c-START[k])%N
        if tr>N-30: tr-=N
        e=EMIT[n]
        if not (e<=tr<L-22): continue
        a=ease((tr-e)/4.0)*(1-ease((tr-(L-30))/8.0))
        if a<0.02: continue
        any_=True
        S=STYLE[n]; one=np.zeros((H,W),np.float32)
        (x0,y0),(x1,y1)=SRC[n],KEY
        f=_flow[c%N]; sp=round(S['speed']*FLOW_T)/FLOW_T
        age=(tr-e)/30.0*sp*1.15                     # how far the first wave has got (in path lengths)
        blk=blocked(c) and n=='fish'; time=c/30.0
        for i in range(S['n']):
            p=(f*sp+PH[n][i])%1.0
            if age<1.0 and p>age: continue          # not emitted yet
            x=x0+(x1-x0)*p; y=y0+(y1-y0)*p-40*np.sin(np.pi*p)*(1-0.3*(n=='perfume'))
            x+=S['noise']*np.sin(7*time+11*i)*JX[n][i,0]; y+=S['noise']*np.cos(5*time+7*i)*JX[n][i,1]
            y+=S['curl']*np.sin(2*np.pi*(2*p+PH[n][i]))
            aa=S['alpha']*a*min(1,p/0.15)*min(1,(1-p)/0.1)
            if blk and p>0.7:
                q=(p-0.7)/0.3; ang=PH[n][i]*2*np.pi
                x=x0+(x1-x0)*0.7+np.cos(ang)*45*q; y=y0+(y1-y0)*0.7-40*np.sin(np.pi*0.7)+np.sin(ang)*30*q-10*q
                aa=S['alpha']*a*(1-q)
            r=2*(S['size'][0]+(S['size'][1]-S['size'][0])*(1-p))
            cv2.circle(one,(int(x*4),int(y*4)),int(r*4),float(aa),-1,cv2.LINE_AA,shift=2)
        core=cv2.GaussianBlur(one,(0,0),2.0 if n!='fish' else 3.0); glow=cv2.GaussianBlur(one,(0,0),9.0)*0.45
        al=np.clip(0.8*core+glow,0,0.72)[...,None]
        o=o*(1-al)+np.clip(np.float32(S['col'])*1.08,0,255)*al
    return o
# ---- the big nostril flares and wrinkles -------------------------------------------------------------------
YY,XX=np.mgrid[:H,:W].astype(np.float32)
NC=(95.0,1000.0)
_d=np.hypot((XX-NC[0])/1.3,(YY-NC[1])); FALL=np.exp(-(_d/95.0)**2)
def nostril(o,c):
    a=sniff(c)
    if abs(a)<0.02: return o
    dy=np.sign(YY-NC[1])*np.minimum(np.abs(YY-NC[1])/40,1)*FALL*18*a     # rims open (+) or pinch (-)
    dx=-FALL*7*a
    return cv2.remap(o,(XX-dx).astype(np.float32),(YY-dy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
# ---- belt cleats: thin dark slats across the plank that travel with the goods ---------------------------------
def cleats(o,c):
    d=belt_shift(c); lay=np.zeros((H,W),np.float32)
    sp=STEP/2
    for j in range(-2,9):
        x=110+((j*sp+d)%(6*sp))
        if not 104<=x<=684: continue
        fade=min(1,(x-104)/25,(684-x)/25)
        yb=-0.165*x+1027; yt=yb-13
        cv2.line(lay,(int(x*4),int(yt*4)),(int((x+2)*4),int(yb*4)),float(0.55*fade),6,cv2.LINE_AA,shift=2)
    lay=cv2.GaussianBlur(lay,(0,0),0.8)[...,None]
    return o*(1-0.6*lay)
HOPPER_RIM=1021; HOPPER_X=(498,688); NOSE_X=96
def frame(c):
    o=nostril(PLATE,c)
    o=cleats(o,c)
    for n,x,lift,rock,kind in goods(c):
        tmp=o.copy(); belt.place(tmp,n,x,rock=rock,lift=lift,shadow=(lift==0))
        m=np.ones((H,W),np.float32); m[:,:NOSE_X]=0
        if lift!=0: m[HOPPER_RIM:,HOPPER_X[0]:HOPPER_X[1]]=0
        m=cv2.GaussianBlur(m,(0,0),2)[...,None]
        o=o*(1-m)+tmp*m
    o=scent(o,c)
    L,A=layer(pose(c)); dx,dy=head_offset(c)
    if dx or dy:
        Mt=np.float32([[1,0,dx],[0,1,dy]])
        # move only the upper body: blend the shift out toward the counter so the hand on it stays put
        w=np.clip((1005-YY)/120,0,1)[...,None]
        Ls=cv2.warpAffine(L,Mt,(W,H),borderMode=cv2.BORDER_REPLICATE); As=cv2.warpAffine(A,Mt,(W,H))[...,None]
        L=L*(1-w)+Ls*w; A=A*(1-w)+As*w
    o=o*(1-A)+L*A
    return np.clip(o,0,255).astype(np.uint8)

# ======== v3: foreground layer for drops, settles, breathing, sag ===========================================
LAMP=(729.0,530.0)
_lr=np.hypot(XX-LAMP[0],YY-LAMP[1]); LAMPG=np.exp(-(_lr/140)**2)[...,None]
def lamp(c):
    k,t,L=block(c)
    d0=L-27; return 0.28*np.exp(-((t-(d0-2))/1.6)**2)
GATE=cv2.GaussianBlur(cv2.imread('assets/gate_mask.png',0).astype(np.float32)/255.,(0,0),0.8)[...,None]
HEADS=np.load('assets/heads.npy',allow_pickle=True).item()
_x=np.arange(W,dtype=np.float32)
FG=np.zeros((H,W),np.float32)
for x in range(90,700):                                   # the plank
    FG[int(-0.12*x+975):int(-0.165*x+1032),x]=1
cv2.circle(FG,(620,960),34,1,-1)                          # right roller
cv2.fillPoly(FG,[np.int32([(590,960),(650,960),(655,1018),(585,1018)])],1)   # its stand
FG[1018:,480:700]=1                                       # hopper body and everything below its rim
FG[1078:,:]=1                                             # nothing falls out of the window
FG=cv2.GaussianBlur(FG,(0,0),1.2)[...,None]
def swap_settle(c):
    """overshoot along the head's move at each pose change, settling over 5 frames"""
    p=pose(c)
    for k in range(0,6):
        a,b=pose(c-k-1),pose(c-k)
        if a!=b:
            if b!=p or b.startswith('m'): break
            (x0,y0),(x1,y1)=HEADS[a],HEADS[b]; v=np.array([x1-x0,y1-y0]); L=np.hypot(*v)
            if L<6: return 0.0,0.0
            amp=7*np.exp(-0.9*k)*np.cos(1.3*k); return float(v[0]/L*amp),float(v[1]/L*amp)
    return 0.0,0.0
def drift(c):
    """slow moves inside long holds: the swoon sags, the pleased pose leans back"""
    k,t,L=block(c)
    if pose(c)=='g07':
        s=(t-58)/32 if k==2 else (32+t)/38 if k==0 else 0
        return 0.0,5.0*np.clip(s,0,1)
    if pose(c)=='g09':
        s=(t-42)/33 if k==0 else (18+t)/33 if k==1 else 0
        return -8.0*np.clip(s,0,1),1.5*np.clip(s,0,1)
    if pose(c)=='pleased': return 10.0*np.clip((t-15)/45,0,1),-3.0*np.clip((t-15)/45,0,1)
    return 0.0,0.0
UPPER=np.clip((1005-YY)/120,0,1)                          # 0 at the counter (his hand stays), 1 from the chest up
CHEST_Y=1060.0
def officer(c):
    L,A=layer(pose(c))
    dx1,dy1=head_offset(c); dx2,dy2=swap_settle(c); dx3,dy3=drift(c)
    dx=dx1+dx2+dx3; dy=dy1+dy2+dy3
    br=0.008*np.sin(2*np.pi*(c%45)/45)                    # breathing, 5 breaths a loop
    mx=XX-dx*UPPER; my=YY-dy*UPPER-(YY-CHEST_Y)*br*UPPER
    mx=mx.astype(np.float32); my=my.astype(np.float32)
    Ls=cv2.remap(L,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    As=cv2.remap(A,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    return Ls,(As[...,None] if As.ndim==2 else As)
_hp=cv2.cvtColor(cv2.imread('build/plate.png'),cv2.COLOR_BGR2HSV).astype(int)
SKYM=((_hp[...,1]<45)&(_hp[...,2]>165)).astype(np.float32)
CAVM=((_hp[...,2]<120)).astype(np.float32); CAVM[:,300:]=0; CAVM[:850]=0
AIRM=cv2.GaussianBlur(np.clip(SKYM+CAVM,0,1),(0,0),2.0)
_ar=np.random.default_rng(12); AIR_PH=_ar.uniform(0,1,22); AIR_OFF=_ar.normal(0,1,(22,2))
def air(o,c,occ):
    k,t,L=block(c); a=ENTRY_AT[k]; d=t-a
    if not (-5<=d<=16): return o
    amp=ease((d+5)/5.0)*(1-ease((d-10)/6.0)); lay=np.zeros((H,W),np.float32)
    for i in range(14):
        p=(d/14.0+AIR_PH[i])%1.0
        x=(1-p)**2*-30+2*(1-p)*p*10+p*p*260; y=(1-p)**2*1240+2*(1-p)*p*1080+p*p*965
        x+=10*AIR_OFF[i,0]*np.sin(6*p+i); y+=8*AIR_OFF[i,1]*np.cos(5*p+i)
        L2=10+12*p; ang=np.arctan2(985-1240,150+40)
        x2,y2=x-L2*np.cos(ang),y-L2*np.sin(ang)
        cv2.line(lay,(int(x*4),int(y*4)),(int(x2*4),int(y2*4)),float(0.5*amp*np.sin(np.pi*p)),6,cv2.LINE_AA,shift=2)
    lay=np.clip(cv2.GaussianBlur(lay,(0,0),2.6),0,0.6)*AIRM*(1-occ)
    lay=lay[...,None]; sky=(o.mean(2,keepdims=True)>170).astype(np.float32); col=np.float32([175,178,184])*sky+np.float32([205,212,222])*(1-sky)
    return o*(1-lay)+col*lay
OCC0=cv2.GaussianBlur((cv2.imread('assets/nose_occ.png',0)>0).astype(np.float32),(0,0),1.0)
def frame(c):
    occ=np.clip(nostril(np.repeat(OCC0[...,None],3,2),c)[...,0],0,1)
    base=cleats(nostril(face(PLATE,c),c),c)
    base=air(base,c,occ)
    o=base.copy()
    for n,x,lift,rock,kind in goods(c):
        tmp=o.copy(); belt.place(tmp,n,x,rock=rock,lift=lift,shadow=(abs(lift)<0.5))
        if kind=='in':                                     # the nose's own skin is in front of it
            m=(1-occ)[...,None]
        else:
            m=np.ones((H,W),np.float32); m[:,:NOSE_X]=0
            if x>SLOTS[0]+1: m[:,700:]=0                      # passed: it goes behind the gate post into the office
            m=cv2.GaussianBlur(m,(0,0),2)[...,None]
            if lift!=0: m=m*(1-FG)                             # falls behind the plank, the roller, into the hopper
        o=o*(1-m)+tmp*m
    o=o*(1-GATE)+base*GATE                                  # the brass gate plate stands in front of the goods
    o=scent(o,c)
    lf=lamp(c)
    if lf>0.01: o=o*(1+lf*LAMPG)+255*lf*0.25*LAMPG
    L,A=officer(c)
    o=o*(1-A)+L*A
    return np.clip(o,0,255).astype(np.uint8)


# ======== the big face: upper lid, lower lid (squint), brow ===================================================
EY0,EY1,EX0,EX1=470,760,150,420                     # work box around the eye
LID=606.0; LOW=676.0; BROW=(495.0,560.0)
_ey,_ex=np.mgrid[EY0:EY1,EX0:EX1].astype(np.float32)
_prof=np.exp(-((_ex-300)/58)**4)                     # strongest over the iris, nothing past the corners
def lids(c):
    """upper lid: >0 closes (share of the eye opening), <0 opens wider; squint 0..1"""
    k,t,L=block(c)
    up=0.0; sq=0.0
    if k==0:
        snap=ease((t-7)/2)
        up=0.8*(1-snap) - 0.35*snap*(1-ease((t-14)/3)) + 0.42*ease((t-14)/4)*(1-ease((t-42)/10))
        sq=ease((t-14)/4)*(1-ease((t-42)/10))
    elif k==1:
        up=0.15*ease((t-18)/10)*(1-ease((t-50)/6))
    else:
        up=0.8*ease((t-58)/26)
    return up,sq
def face(o,c):
    up,sq=lids(c)
    if abs(up)<0.01 and sq<0.01: return o
    lid=617+0.12*(_ex-300); low=672-0.12*(_ex-300)
    d=up*(low-lid)*_prof                              # the upper lid edge comes down by d
    top=BROW[1]-10
    my=_ey.copy()
    m=(_ey>=top)&(_ey<=lid+d)
    my=np.where(m,top+(_ey-top)*(lid-top)/np.maximum(lid+d-top,1),my)
    if up<0:                                          # wider: the eye stretches up under the lifted lid
        m3=(_ey>lid+d)&(_ey<=low)
        my=np.where(m3,lid+(_ey-(lid+d))*(low-lid)/np.maximum(low-(lid+d),1),my)
    if sq>0.01:
        du=sq*10*_prof; bot=low+45
        m2=(_ey>=low-du)&(_ey<=bot)
        my=np.where(m2,bot-(bot-_ey)*(bot-low)/np.maximum(bot-(low-du),1),my)
        b=(_ey<top)&(_ey>BROW[0]-40)
        my=np.where(b,my-sq*7*_prof*np.clip((_ey-(BROW[0]-40))/40,0,1),my)
    out=o.copy()
    out[EY0:EY1,EX0:EX1]=cv2.remap(o[EY0:EY1,EX0:EX1],(_ex-EX0).astype(np.float32),(my-EY0).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return out

# ======== title and maker's plate (one layer, identical on every frame) ======================================
import plate_title_lib as PT
from PIL import Image, ImageDraw
def _title_mask():
    ink=Image.new("L",(W,H),0); d=ImageDraw.Draw(ink); f=PT.font(76,"Black")
    for word,y in (("SMELL",182),("CHECK.",262)):
        w=sum(d.textlength(ch,font=f)*1.06 for ch in word); PT.tracked(d,(int(770-w/2),y),word,f,255,0.06)
    return np.asarray(ink,np.float32)/255
TI=_title_mask(); _ys,_xs=np.where(TI>0.1); TBOX=(_xs.min()-34,_ys.min()-26,_xs.max()+34,_ys.max()+28)
_blk=np.zeros((H,W),np.float32); _blk[TBOX[1]:TBOX[3],TBOX[0]:TBOX[2]]=1; _blk=cv2.GaussianBlur(_blk,(0,0),30)[...,None]
_sh=cv2.GaussianBlur(np.roll(np.roll(TI,3,0),3,1),(0,0),1.3)[...,None]*0.85; _ti=cv2.GaussianBlur(TI,(0,0),0.5)[...,None]
def title(o):
    o=o*(1-_blk*0.42); o=o*(1-_sh)+np.float32([9,18,28])*_sh          # BGR
    return o*(1-_ti)+np.float32([140,198,226])*_ti
PLATE_BOX=(770,1176,950,1206)
_pl=PT.maker_plate(np.zeros((H,W,3),np.float32)+0,box=PLATE_BOX,text="PROMPTANATOMY.APP")
_plm=np.zeros((H,W,1),np.float32); _plm[PLATE_BOX[1]-2:PLATE_BOX[3]+6,PLATE_BOX[0]-2:PLATE_BOX[2]+5]=1
def plate(o):
    p=PT.maker_plate(o[...,::-1].copy(),box=PLATE_BOX,text="PROMPTANATOMY.APP")[...,::-1]
    return p
_frame_core=frame
def frame(c):
    o=_frame_core(c).astype(np.float32)
    o=plate(o); o=title(o)
    return np.clip(o,0,255).astype(np.uint8)

if __name__=='__main__':
    out=sys.argv[1]; import os; os.makedirs(out,exist_ok=True)
    for c in map(int,sys.argv[2:]): cv2.imwrite(f'{out}/f{c:03d}.png',frame(c))
