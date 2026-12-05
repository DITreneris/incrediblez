# NO SWEAT v03: frame(c) on the clock in timeline.py
import sys, os, numpy as np, cv2
from PIL import Image
import rig as R, timeline as T, plate_title_lib as PT
H,W=R.H,R.W; xx,yy=R.xx,R.yy; sm=R.sm
hol=R.HOLES; nh=len(hol)
I_OB=int(np.argmin(np.hypot(hol[:,0]-622,hol[:,1]-300)))              # the outlet right above the first stem
cand=[i for i in range(nh) if hol[i,0]>760 and hol[i,1]>300 and not R.under_title(*hol[i,:2])]
PAIR=min(((a,b) for a in cand for b in cand if a<b),key=lambda p: np.hypot(*(hol[p[0],:2]-hol[p[1],:2])))
SX=np.array(R.STEMX,float); HG=np.array([min(3,R.GROUP[int(np.argmin(np.abs(SX-x)))]) for x in hol[:,0]])   # each outlet opens with the stems below it
def path():
    m=(hol[PAIR[0],:2]+hol[PAIR[1],:2])/2+np.array([0,30])
    return np.array([m,[1000,620],[1015,900],[1002,1100],[968,1240],[930,1302],[820,1332],[700,1338],[600,1342]],np.float32)
PATH=path(); seg=np.hypot(*np.diff(PATH,axis=0).T); CUM=np.r_[0,np.cumsum(seg)]
def along(u):
    s=u*CUM[-1]; i=min(np.searchsorted(CUM,s,side='right')-1,len(seg)-1); t=(s-CUM[i])/seg[i]
    return PATH[i]*(1-t)+PATH[i+1]*t, PATH[i+1]-PATH[i]
_rg=np.random.default_rng(11)
D1=_rg.uniform(0,18,len(hol)); L1=_rg.uniform(9,27,len(hol)); D2=_rg.uniform(0,18,len(hol)); L2=_rg.uniform(9,27,len(hol))   # audit 04
D3=np.random.default_rng(21).uniform(0,32,len(hol))                # each bead's own drying delay
def g1(c,i,t0): return float(T.ss((c-t0-D1[i])/L1[i]))
def stage2(c,i=0): return float(T.ss((c-104-D2[i])/L2[i]))     # grill 3: once out, each bead fills and sags, in its own time
def bead_at(o,i,g,el=None,hk=1.0,c=0.0,k=1.0,bold=2.0):
    x,y,r=hol[i]; s2=stage2(c,i); rr=T.bead_r(g,r,R.HSIZE[i],s2); e=(1.2+0.3*s2) if el is None else el
    return R.pdrop(o,x+0.05*r,y+rr*0.8,rr,el=e,ang=100,hk=hk*1.25,k=k,bold=bold) if rr>T.BEAD_MIN else o   # audit 01: its top sits in the opening
# grill 2: three beads of the lowest row run to the window's lip, hang, and fall into the works
LIP=lambda x: float(R.LIP[int(np.clip(x,0,W-1))])                 # the measured lip
low=[i for i in range(len(hol)) if 280<hol[i,0]<760 and i not in PAIR and i!=I_OB and not R.under_title(*hol[i,:2])]
DRIPS=sorted(low,key=lambda i: LIP(hol[i,0])-hol[i,1])[:3]        # the three closest to the lip, over the crew
def drip(o,i,c,t0):
    """leave from the bead that is already drawn, hang, fall through the plink, and sit on that y"""
    x,y,r=hol[i]; s2=stage2(t0,i); rr=T.bead_r(1.0,r,R.HSIZE[i],s2)
    x0=x+0.05*r; y0=y+rr*0.8; ly=LIP(x)-4
    if c<t0 or rr<=0.8: return o
    if c<t0+8:
        u=T.ss((c-t0)/8)
        return R.pdrop(o,x0,y0+(ly-y0)*u,max(rr*(1-0.15*u),0.9),el=1.2+0.5*u,ang=95)
    if c<t0+11:
        h_=3*(c-t0-8)+4*T.ss((c-t0-8)/3); o=R.neck(o,x0,ly-2,x0,ly+h_,rr*0.28)
        return R.pdrop(o,x0,ly+h_+rr*0.55,rr*0.85,el=1.6+0.25*(c-t0-8),ang=90,bold=1.8,hk=1.4)
    hit=t0+11+T.FALL_F
    if c<=hit:
        f=c-(t0+11)
        if f<T.FALL_F:                                    # the speck on the lip is gone by the arrival frame
            o=R.pdrop(o,x0,ly-1-2*np.sin(f*1.6)*np.exp(-f/2),max(rr*0.4*(1-f/6),0.9),el=1.0,ang=90)
        return R.pdrop(o,x0,T.drip_y(c,t0,ly),rr*0.75,el=1.7+0.1*f,ang=90,bold=2.6,hk=1.8)
    age=c-(hit+1)
    if age>=12: return o
    k=1.0 if age<4 else float(1-T.ss((age-4)/8))          # sits on the arrival y through the plink, then dries
    return R.pdrop(o,x0,T.drip_y(hit,t0,ly),rr*0.75,el=1.7+0.1*T.FALL_F,ang=90,bold=2.6,hk=1.8,k=k)
WIPER=sm(R.poly([(652,700),(985,700),(985,1100),(705,1100),(705,800),(652,790)]),4)[...,None]*R.FZ   # wide enough to take his whole shoulder, clear of the lever
# ---- breathing: each man stretches up from his waist; feet, legs and hands on the rails stay
BREATH=[('left',(225,815),(105,175),905),('op',(500,780),(150,200),890),('towel',(815,820),(115,200),930)]
_BW=[]
for who,(cx,cy),(rx,ry),yw in BREATH:
    m=sm(((xx-cx)/rx)**2+((yy-cy)/ry)**2<1,14)*np.clip((yw-yy)/40,0,1)*np.clip((yy-(698+0.06*(xx-220)))/35,0,1)   # out at the waist, and below the valve nozzles
    _BW.append((who,m.astype(np.float32),yw))
def breathe(o,c):
    dy=np.zeros((H,W),np.float32)
    for who,m,yw in _BW:
        a_=T.breath(c,who)
        if a_>0: dy+=(yw-yy)*a_*m                                    # how far each pixel rises
    dx=0.0; tr=T.strain(c)
    if tr>0: dx=tr*_BW[1][1]                             # he shakes with the effort while the lever fights back
    if not dy.any() and tr<=0: return o
    return cv2.remap(o.astype(np.float32),(xx+dx).astype(np.float32),(yy+dy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
# air round the foreman's cap: in his upright poses the cap sits on the pipe behind him (a tangency in the painting);
# a soft dark halo on the background round cap and head lets the cap read in front of the pipe
_fig=np.zeros((H,W),np.uint8); cv2.ellipse(_fig,(445,647),(44,25),-8,0,360,1,-1); cv2.ellipse(_fig,(455,695),(36,48),0,0,360,1,-1)
_ring=cv2.dilate(_fig,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
CAPAIR=(sm(_ring,6)*(1-sm(_fig,1.5))*np.clip((735-yy)/30,0,1))[...,None]
# his top (right) hand and forearm in the dusting drawing: weight 1 at the fingers, 0 at the elbow
_t=np.clip(((xx-420)*0.92+(yy-800)*-0.40)/105.0,0,1)
_d=np.abs((xx-420)*0.40+(yy-800)*0.92)
RUBW=(sm((_d<26)&(_t>0)&(_t<1.12)&(yy<784+0.2*(xx-470)),3)*_t**1.3).astype(np.float32)
# dust off his palms: a burst on each clap; fine grains drift up and spread, coarse ones fall; gone in about 0.5 s
_pr=np.random.default_rng(31); NP=90
P_ANG=np.radians(_pr.uniform(-170,-10,NP)); P_SPD=_pr.uniform(1.5,7.5,NP); P_SIZE=_pr.uniform(0.8,2.6,NP)
P_LIFE=_pr.uniform(9,17,NP); P_JIT=_pr.normal(0,4,(NP,2))
def dust(o,c):
    for k0 in T.CLAPS:
        age=c-k0
        if not (0<=age<20): continue
        lay=np.zeros((H,W),np.float32); amp=1.0 if k0==T.CLAPS[0] else 0.75
        for i in range(NP):
            if age>P_LIFE[i]: continue
            v=P_SPD[i]*amp; heavy=(P_SIZE[i]-0.8)/1.8
            dx=np.cos(P_ANG[i])*v*age*(0.93**age)*1.6; dy=np.sin(P_ANG[i])*v*age*(0.9**age)+0.09*heavy*age*age
            x=520+P_JIT[i,0]+dx; y=772+P_JIT[i,1]+dy
            a_=(1-age/P_LIFE[i])**1.4
            if 0<=x<W and 0<=y<H: cv2.circle(lay,(int(x*4),int(y*4)),max(1,int(P_SIZE[i]*4)),float(a_),-1,cv2.LINE_AA,shift=2)
        lay=sm(lay,0.7)[...,None]*0.85
        o=o*(1-lay)+np.array([238,228,208],np.float32)*lay
    return o
HEADM=sm(((xx-440)/58.0)**2+((yy-655)/66.0)**2<1,5)[...,None]; NECK=(452.,716.)
def nod(o,deg):
    if abs(deg)<0.05: return o
    Mr=cv2.getRotationMatrix2D(NECK,deg,1.0); Mr[1,2]+=-0.4*deg
    a=cv2.warpAffine(HEADM[...,0],Mr,(W,H))[...,None]
    return o*(1-a)+cv2.warpAffine(o,Mr,(W,H),borderMode=cv2.BORDER_REFLECT)*a
def trail(o,uu,fade):
    tr=np.zeros((H,W),np.float32); n_=int(60*uu)+2
    pts=np.array([along(v)[0] for v in np.linspace(0,uu,n_)],np.int32)
    cv2.polylines(tr,[pts],False,1.0,5,cv2.LINE_AA); tr=sm(tr,1.6)*fade
    if len(pts)>2: tr=tr*np.exp(-np.hypot(xx-pts[-1][0],yy-pts[-1][1])/45)
    spec=np.clip(sm(np.random.default_rng(9).normal(0,1,(H,W)),1.5)*1.8,0,1)
    return o*(1-0.10*tr[...,None])+np.array([255,246,232],np.float32)*(tr*(0.25+0.45*spec))[...,None]
def frame(c):
    c=c%T.N
    o=R.beam(R.M.copy(),T.beam_k(c),2*np.pi*16*c/T.N)     # the heat shimmers in the sun
    o=R.heat(o,T.heat(c))
    o=R.glow(o,T.glow(c)); o=R.piston(o,T.piston(c))
    o=R.valves(o,[T.stem_lift(c,i,g) for i,g in enumerate(R.GROUP)])
    o=R.foreman(o,T.pose(c),T.towel(c))
    # (the towel man's wipe is now its own layer: R.foreman(..., towel))
    o=breathe(o,c)
    o=dust(o,c)
    rb=T.rub(c)
    if rb>0:                                              # the top hand brushes along the open palm; the forearm follows, the elbow stays
        dx,dy=rb*RUBW*0.96,-rb*RUBW*0.30
        o=cv2.remap(o.astype(np.float32),(xx-dx).astype(np.float32),(yy-dy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        if rb>9:                                          # a puff of dust off the end of the stroke
            pf=np.random.default_rng(int(c)).normal(0,1,(H,W)).astype(np.float32)
            dm=np.exp(-(((xx-548-rb)/22.0)**2+((yy-752)/16.0)**2))*(pf>2.2)
            o=o+np.array([235,225,205],np.float32)*sm(dm,0.8)[...,None]*0.9
    # (a dark halo round the cap was tried here and read as an aureole: removed)
    o=nod(o,T.nod(c))
    ts=T.towel_sweat(c)
    if ts>0:                                             # the man who runs the cooling sweats himself
        fx,fy=(782,738) if T.towel(c)==9 else (752,733)
        o=R.pdrop(o,fx,fy+3*ts,12*ts,el=1.3,ang=95)          # a bead, not a speck: the man who runs the cooling sweats too
    ret=T.retract(c)
    g=T.first_bead_g(c)
    if g>0:
        o=bead_at(o,I_OB,g,hk=2.0,c=c,k=ret,bold=3.2)          # the one obedient bead: it has to read on a phone
        fl=T.win(c,46,49,52,62)                                # so it glints as it pops: light reads where size does not
        if fl>0:
            x_,y_,r_=hol[I_OB]; gl=np.exp(-((xx-x_-6)**2+(yy-y_-14)**2)/(2*26.0**2))[...,None]
            o=o+np.array([255,248,225],np.float32)*gl*0.55*fl
    m0,m1=T.T_MERGE
    for i in range(nh):
        if i==I_OB or R.under_title(*hol[i,:2]): continue
        if i in DRIPS and c>=160: o=drip(o,i,c,160+4*DRIPS.index(i)); continue
        gi=g1(c,i,T.group_start(HG[i]))
        if i in PAIR:
            gi=T.grow(c,T.group_start(HG[i]))
            if c>=m1: continue
            if c>=m0:
                u=T.ss((c-m0)/(m1-m0)); mid=(hol[PAIR[0],:2]+hol[PAIR[1],:2])/2
                x,y,r=hol[i]; px,py=hol[i,:2]*(1-u)+mid*u; rr=r*0.95*gi
                o=R.pdrop(o,px,py+0.35*r+rr*1.1,rr,el=1.25,ang=100); continue
        if gi>0: o=bead_at(o,i,gi,c=c,k=T.retract(c,D3[i]))          # grill 2: they dry where they sit, one by one
    if m1<=c<T.T_RUN[0]:
        mid=(hol[PAIR[0],:2]+hol[PAIR[1],:2])/2; u=T.ss((c-m1)/4); o=R.pdrop(o,mid[0],mid[1]+22+8*u,17+3*u,el=1.4+0.4*u,ang=95)
    u=T.run(c)
    if u is not None: o=trail(o,u,1.0)
    elif 159<=c<183:
        o=trail(o,1.0,1-(c-159)/24)
        for uk in (0.12,0.27,0.42,0.57,0.70,0.86):
            q,_=along(uk); o=R.pdrop(o,q[0]+3,q[1],4.5,el=1.2,ang=95,k=max(0,1-(c-159)/20))
    if u is not None:
        p,d=along(u); ang=np.degrees(np.arctan2(d[1],d[0])); hang=c>=155
        catch=T.win(c,144,146,148,150); sp=0.0 if hang else (1.0 if c<145 else 0.6)   # stretched while it runs
        for uk in (0.12,0.27,0.42,0.57,0.70,0.86):      # grill 4: it leaves droplets behind and shrinks
            if u>uk+0.03:
                q,_=along(uk); o=R.pdrop(o,q[0]+3,q[1],4.5,el=1.2,ang=95,k=1.0 if c<159 else max(0,1-(c-159)/20))
        sz=1-0.3*u; before=o.copy()
        o=R.pdrop(o,p[0],p[1]+(5 if hang else 0),((19+7*catch) if not hang else 17)*sz,bold=1.9,
                 el=(1.25+0.5*sp-0.45*catch) if not hang else 1.3,ang=ang if not hang else 90,hk=1.3)
        o=o*(1-R.BROWHAIR)+before*R.BROWHAIR            # audit 09: the hairs lie over it
    st,sq=T.eye_state(c)
    if st=='half': o=R.half(o)
    elif st=='shut': o=R.eye(o,1.0); o=R.squeeze(o,sq)
    o=PT.maker_plate(o,box=(80,1150,262,1180),text="PROMPTANATOMY.APP")   # the maker's plate on the platform's beam
    return np.clip(R.title(o),0,255)
if __name__=='__main__':
    out=sys.argv[1]; fps=float(sys.argv[2]); os.makedirs(out,exist_ok=True)
    for k in [int(x) for x in sys.argv[3:]]:
        Image.fromarray(frame(k*30.0/fps).astype(np.uint8)).save(f'{out}/f{k:03d}.png')
