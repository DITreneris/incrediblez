"""ALL CLEAR. (INVASION frames): keys over a locked plate, with code motion for breath, draft and germs."""
import cv2,numpy as np,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
N=225; H,W=1920,1080
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(p): return os.path.join(ROOT,p)
PLATE=cv2.imread(P('build/plate_median.png')).astype(np.float32)
ZONE=cv2.GaussianBlur(cv2.imread(P('build/move_zone.png'),0).astype(np.float32)/255,(0,0),6)[...,None]
KEYS={}
_raw=[cv2.imread(P(f'sources/inv_{i:02d}.png')).astype(np.float32) for i in range(1,16)]
_m=np.array([r.mean() for r in _raw]); 
for i,r in enumerate(_raw): KEYS[i+1]=r*(_m.mean()/_m[i])
_rb=np.zeros((1920,1080),np.float32); _rb[1215:,:425]=1; _rc=np.zeros((1920,1080),np.float32); _rc[620:,425:720]=1
RB=cv2.GaussianBlur(_rb,(0,0),8)[...,None]; RC=cv2.GaussianBlur(_rc,(0,0),8)[...,None]; RG=1-RB-RC
_s=cv2.imread(P('build/capt_shock_B.png')).astype(np.float32); KEYS[16]=_s*(_m.mean()/_s.mean())   # captain sees the germ (edit of key 10)
_e=cv2.imread(P('build/net_sigh_A.png')).astype(np.float32); KEYS[17]=_e*(_m.mean()/_e.mean())   # net guard sighs (edit of key 12)
_dn=cv2.GaussianBlur(np.abs(KEYS[17]-KEYS[12]).mean(2),(0,0),3)>12; _dn[:760]=0; _dn[1265:]=0; _dn[:,:150]=0; _dn[:,600:]=0
SIGH=cv2.GaussianBlur(cv2.dilate(_dn.astype(np.uint8),np.ones((21,21),np.uint8)).astype(np.float32),(0,0),5)[...,None]
YY,XX=np.mgrid[:H,:W].astype(np.float32)
def ease(u): u=min(max(u,0.0),1.0); return u*u*(3-2*u)
# ---- which key is on screen: each one is an action, held 10-20 frames --------------------------------------
SCHED=[(0,1),(9,2),(19,3),(30,4),(44,5),(58,6),(72,7),(88,8),(104,9),(120,10),(136,11),(152,12),(168,13),(184,14),(200,15),(214,1)]
def key(c,reg='G'):
    if reg=='B' and 40<=c%N<76: c=c+8          # the basket starts down first
    if reg=='C' and 100<=c%N<150: return 16    # ...and freezes mid-toast: he has seen it
    if reg=='C' and 55<=c%N<100: c=c-12        # the captain toasts after it
    c%=N; k=1
    for t0,kk in SCHED:
        if c>=t0: k=kk
    return k
# ---- germs: masks per key, wriggle and a see-through glow ----------------------------------------------------
GM={}
def germ_mask(k):
    if k in GM: return GM[k]
    h=cv2.cvtColor(KEYS[k].astype(np.uint8),cv2.COLOR_BGR2HSV).astype(int)
    g=((h[...,0]>=19)&(h[...,0]<=36)&(h[...,1]>110)&(h[...,2]>100)).astype(np.uint8); g[:,580:]=0; g[:780]=0; g[1500:]=0
    g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
    k2,lab,st,_=cv2.connectedComponentsWithStats(g); m=np.zeros_like(g)
    for i in range(1,k2):
        if st[i,4]>300: m[lab==i]=1
    GM[k]=m.astype(np.float32); return GM[k]
def germs(o,c,k,amp=1.0):
    m=germ_mask(k)
    if m.sum()<1: return o
    reg=cv2.dilate(m,np.ones((31,31),np.uint8)); w=cv2.GaussianBlur(reg,(0,0),6)
    ph=2*np.pi*c/(10.0 if amp<=1 else 4.0)
    jx,jy=(np.random.default_rng(c).uniform(-1,1,2)*3*(amp-1)) if amp>1 else (0,0)
    dx=(2.2*amp*np.sin(YY/9.0-ph)+jx)*w; dy=(1.6*amp*np.sin(XX/11.0+ph)+jy)*w
    o=cv2.remap(o,(XX-dx).astype(np.float32),(YY-dy).astype(np.float32),cv2.INTER_LINEAR)
    mb=cv2.GaussianBlur(m,(0,0),1.5)
    rim=np.clip(cv2.GaussianBlur(m,(0,0),7)-0.6*mb,0,1)[...,None]
    pulse=0.5+0.5*np.sin(2*np.pi*c/22.0)
    return o*(1+0.07*pulse*mb[...,None])                  # a faint glow from inside, no halo
# ---- the nose breathes: three breaths a loop, the deepest inhale opens the gate's moment ---------------------
def breath(c): return np.sin(2*np.pi*(c-58)/75.0)          # +1 = full inhale at frames 77, 152, 227(=2)
_hz=np.zeros((H,W),np.float32); _hz[:480,430:]=1; _hz[230:480,:430]=1
HAIRZ=cv2.GaussianBlur(_hz,(0,0),25)
_root=np.clip((YY-20)/170,0,1)                             # bends more toward the hair tips
def hairs(o,c):
    b=breath(c); a=11.0*b*HAIRZ*_root
    return cv2.remap(o,(XX+a).astype(np.float32),(YY-0.5*a).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
# ---- the draft: specks drawn into the tunnel on each inhale ----------------------------------------------------
_r=np.random.default_rng(7); NS=36
SP=_r.uniform(0,1,NS); SX=_r.uniform(70,250,NS); SY=_r.uniform(660,1000,NS); SR=_r.uniform(1.2,2.8,NS)
VP=(235.0,880.0)
_flow=np.cumsum([0]+[0.25+0.9*max(breath(c),0) for c in range(N)]); FT=_flow[-1]
def draft(o,c):
    lay=np.zeros((H,W),np.float32); f=_flow[c%N]/FT*3            # three trips per loop: closes
    for i in range(NS):
        p=(f+SP[i])%1.0
        x=SX[i]+(VP[0]-SX[i])*p; y=SY[i]+(VP[1]-SY[i])*p
        a=0.38*np.sin(np.pi*p)*(0.4+0.6*max(breath(c),0))
        cv2.circle(lay,(int(x*4),int(y*4)),int(SR[i]*(1-0.6*p)*4),float(a),-1,cv2.LINE_AA,shift=2)
    lay=cv2.GaussianBlur(lay,(0,0),1.0)[...,None]
    return o*(1-lay)+np.float32([170,195,220])*lay
# ---- bell: one bell cut from key 01, swung on its ring; the rope's top follows it ----------------------------
PIV=(853.0,255.0); A0=np.float32([866,620])
BA=cv2.GaussianBlur(cv2.imread(P('build/bell_alpha.png'),0).astype(np.float32)/255,(0,0),1.2)
THK=dict(zip(range(1,16),np.load(P('build/bell_angles.npy'))))
def _R(a): return cv2.getRotationMatrix2D(PIV,float(a),1.0)
def _rot(img,a,interp=cv2.INTER_LINEAR): return cv2.warpAffine(img,_R(a),(W,H),flags=interp)
def _att(a): M=_R(a); return M[:,:2]@A0+M[:,2]
KMASK={k:cv2.GaussianBlur(cv2.dilate(_rot(BA,THK[k]),np.ones((15,15),np.uint8)),(0,0),3)[...,None] for k in THK}
def _bellbg():
    bg=KEYS[1].copy(); cov=_rot(BA,0)>0.05; cov=cv2.dilate(cov.astype(np.uint8),np.ones((15,15),np.uint8))>0
    for kk,side in ((9,XX>PIV[0]),(7,XX<=PIV[0])):
        free=(cv2.dilate((_rot(BA,THK[kk])>0.05).astype(np.uint8),np.ones((15,15),np.uint8))==0)&cov&side&(YY<600)
        bg[free]=KEYS[kk][free]; cov&=~free
    return cv2.inpaint(np.clip(bg,0,255).astype(np.uint8),cov.astype(np.uint8)*255,9,cv2.INPAINT_TELEA).astype(np.float32)
BELLBG=_bellbg()
def bell_angle(c):
    c%=N
    if c<58 or c>=170: return 0.0
    A=20.0*ease((c-58)/14) if c<137 else 20.0*np.exp(-(c-137)/12.0)
    return A*np.sin(2*np.pi*(c-64.5)/30.0)
RING={1:(849,728),2:(849,728),3:(849,728),4:(849,728),5:(842,728),6:(840,769),7:(837,809),8:(839,778),
      9:(813,752),10:(825,761),11:(833,737),12:(822,705),13:(844,726),14:(844,726),15:(844,726)}
def _ropeclean(k):
    f=np.clip(KEYS[k],0,255).astype(np.uint8); h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV).astype(int); rx,ry=RING[k]
    col=(h[...,0]>=10)&(h[...,0]<=32)&(h[...,2]>95)&(h[...,1]>50)
    side=(XX-rx)>(-0.3*(ry-YY)-4)                         # the bell rope's side, not the lever rope's
    reg=(YY>430)&(YY<ry-9)&(XX>700)&(XX<1060)&(KMASK[k][...,0]<0.5)
    m=(col&side&reg).astype(np.uint8)*255; m=cv2.dilate(m,np.ones((5,5),np.uint8))
    return cv2.inpaint(f,m,5,cv2.INPAINT_TELEA).astype(np.float32)
ROPEK={k:_ropeclean(k) for k in THK}; ROPEK[16]=KEYS[16]
def _ropeclean2(k):
    f=np.clip(ROPEK[k],0,255).astype(np.uint8); h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV).astype(int); rx,ry=RING[k]
    col=(h[...,0]>=10)&(h[...,0]<=32)&(h[...,2]>95)&(h[...,1]>50)
    side=(XX-rx)<=(-0.3*(ry-YY)-4)
    reg=(YY>470)&(YY<ry-9)&(XX>600)&(XX<rx+6)&(KMASK[k][...,0]<0.5)
    m=(col&side&reg).astype(np.uint8)*255; m=cv2.dilate(m,np.ones((5,5),np.uint8))
    return cv2.inpaint(f,m,5,cv2.INPAINT_TELEA).astype(np.float32)
ROPEK2={k:_ropeclean2(k) for k in range(5,16)}
_P0=A0; _Q0=np.float32(RING[1]); _L0=float(np.linalg.norm(_Q0-_P0)); _u=(_Q0-_P0)/_L0; _n=np.float32([-_u[1],_u[0]])
_src=np.float32([_P0-_n*9,_P0+_n*9,_Q0-_n*9]); _dst=np.float32([[0,0],[0,18],[_L0,0]])
_Ms=cv2.getAffineTransform(_src,_dst)
ROPE=cv2.warpAffine(KEYS[1],_Ms,(int(_L0),18),flags=cv2.INTER_LINEAR)
_hsv=cv2.cvtColor(np.clip(ROPE,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32)
RAL=np.clip((_hsv[...,2]-115)/45,0,1)*np.clip((_hsv[...,0]-9)/5,0,1); RAL=cv2.GaussianBlur(RAL,(0,0),0.7)
def rope(o,p,q):
    p=np.float32(p); q=np.float32(q); L=float(np.linalg.norm(q-p)); u=(q-p)/L; n=np.float32([-u[1],u[0]])
    M=cv2.getAffineTransform(np.float32([[0,0],[0,18],[_L0,0]]),np.float32([p-n*9,p+n*9,q-n*9]))
    t=cv2.warpAffine(ROPE,M,(W,H)); a=cv2.warpAffine(RAL,M,(W,H))[...,None]
    return o*(1-a)+t*a
def bell(o,c,k):
    a=bell_angle(c); m=KMASK[k]
    o=o*(1-m)+BELLBG*m                                  # the key's own bell goes
    o=rope(o,_att(a),RING[k])                           # the rope runs from the swung lip to the key's ring
    al=_rot(BA,a)[...,None]; b=_rot(KEYS[1],a)
    return o*(1-al)+b*al
# ---- the new germ: it comes out of the dark tunnel and waits behind the bars (key 06's own germ) ---------------
_m6=cv2.dilate(germ_mask(6).astype(np.uint8),np.ones((15,15),np.uint8)).astype(np.float32)
_d6=(np.abs(KEYS[6]-KEYS[5]).max(2)>35).astype(np.float32); _d6[:1000]=0; _d6[1175:]=0; _d6[:,330:]=0
LURK=cv2.GaussianBlur(_m6*_d6,(0,0),3)[...,None]
def lurker(o,c):
    cc=c%N
    if not 40<=cc<58: return o
    a=ease((cc-40)/17.0); g=KEYS[6]*(0.35+0.65*a)
    return o*(1-LURK*a)+g*LURK*a
# ---- ONE gate, ONE lever, ONE netter pose while the bell rings (50-156): no more redrawn gates ------------------
GW0,GW1=50,214
_s6=_m.mean()/_m[5]; _s12=_m.mean()/_m[11]
GBG=cv2.imread(P('build/gate_bg.png')).astype(np.float32)*_s6
_n6=cv2.dilate(cv2.imread(P('build/netter6.png'),0),np.ones((9,9),np.uint8))
GBG2=cv2.inpaint(np.clip(GBG,0,255).astype(np.uint8),_n6,9,cv2.INPAINT_NS).astype(np.float32)   # no net guard at all (after the slam)
GLAY=np.load(P('build/gate_layer.npy')).astype(np.float32)
GCH=np.load(P('build/chain_layer.npy')).astype(np.float32)
GLV=np.load(P('build/lever.npy')).astype(np.float32); GLV[...,:3]*=_s6
GBR=(cv2.imread(P('build/bracket.png'),0).astype(np.float32)/255)[...,None]
def _nm(p): return cv2.GaussianBlur(cv2.imread(P(p),0).astype(np.float32)/255,(0,0),1.0)[...,None]
NET6=_nm('build/netter6.png')
NETS={12:(KEYS[17],_nm('build/netter_k17.png')),13:(KEYS[13],_nm('build/netter_k13.png')),14:(KEYS[14],_nm('build/netter_k14.png')),15:(KEYS[15],_nm('build/netter_k15.png'))}
_gz=np.zeros((H,W),np.float32); _gz[300:1215,40:545]=1; _gz[290:640,250:705]=1
GZ=cv2.GaussianBlur(_gz,(0,0),4)[...,None]
GPIV=(535.0,475.0); LEV0,LEV1=-1.5,-21.0
def _tip(a): M=cv2.getRotationMatrix2D(GPIV,a,1.0); return M@np.array([281,336,1.0])
GHMAX=float(_tip(LEV0)[1]-_tip(LEV1)[1])
def gate_h(c):
    c%=N
    if c<62 or c>=154: return 0.0
    if c<80: return ease((c-62)/18.0)                       # slow: the chain takes the weight
    if c<144: return 1.0
    if c<148: return 1.0-((c-144)/4.0)**2                   # falls under its own weight
    return {148:0.0,149:0.09,150:0.0,151:0.035,152:0.0,153:0.012}[c]   # hits the floor and bounces
def _lev_angle(hn): return LEV0+(LEV1-LEV0)*hn
def knot(c):
    M=cv2.getRotationMatrix2D(GPIV,_lev_angle(gate_h(c)),1.0); return M@np.array([684,562,1.0])
_gs=np.load(P('build/germ_sprite.npy')).astype(np.float32); _gs[...,:3]*=_s12
GSX,GSY=map(int,open(P('build/germ_sprite.txt')).read().split()); GSH,GSW=_gs.shape[:2]
C1=np.array([GSX+GSW/2,GSY+GSH/2]); C0=np.array([196.0,1103.0]); CX=np.array([192.0,1128.0])
def germ_pose(c):
    """centre, x-scale, y-scale, brightness, alpha, in front of the gate?"""
    c%=N
    if c<62: u=ease((c-GW0)/12.0); return C0,0.85,0.85,0.25+0.5*u,u,False        # comes out of the dark
    if c<82: return C0,0.85,0.85,0.75,1.0,False                                    # waits behind the bars
    if c<92: u=ease((c-82)/10.0); return C0+(CX-C0)*u,0.85+0.3*u,0.85-0.3*u,0.75+0.1*u,1.0,c>=90   # squeezes under
    if c<104:
        u=ease((c-92)/12.0); st=1.0+0.12*np.sin(np.pi*u)                            # pops up, stretches, settles
        return CX+(C1-CX)*u,1.15-0.15*u,(0.55+0.45*u)*st,0.85+0.15*u,1.0,True
    return C1,1.0,1.0,1.0,1.0,True
def _germ_draw(o,c):
    cen,sx,sy,br,a,front=germ_pose(c)
    ph=2*np.pi*c/10.0; yy,xx=np.mgrid[:GSH,:GSW].astype(np.float32)
    spr=cv2.remap(_gs,xx-1.8*np.sin(yy/9-ph),yy-1.3*np.sin(xx/11+ph),cv2.INTER_LINEAR)
    w=max(int(GSW*sx),2); h=max(int(GSH*sy),2); spr=cv2.resize(spr,(w,h))
    x0=int(round(cen[0]-w/2)); y0=int(round(cen[1]-h/2))
    al=spr[...,3:]*a; o[y0:y0+h,x0:x0+w]=o[y0:y0+h,x0:x0+w]*(1-al)+spr[...,:3]*br*al
    return o
def gate_rig(o,c,k):
    hn=gate_h(c); h=GHMAX*hn; a=_lev_angle(hn)
    g=(GBG2 if c%N>=152 else GBG).copy()
    if not germ_pose(c)[5]: g=_germ_draw(g,c)
    Mg=np.float32([[1,0,0],[0,1,-h]]); gl=cv2.warpAffine(GLAY,Mg,(W,H))
    tip=_tip(a); Mc=cv2.getAffineTransform(np.float32([[281,336],[281,634],[300,634]]),np.float32([tip,[282,634-h],[301,634-h]]))
    cl=cv2.warpAffine(GCH,Mc,(W,H)); lv=cv2.warpAffine(GLV,cv2.getRotationMatrix2D(GPIV,a,1.0),(W,H))
    for L in (gl,cl,lv): g=g*(1-L[...,3:])+L[...,:3]*L[...,3:]
    g=g*(1-GBR)+KEYS[6]*GBR                                   # the bracket stays put in front of the lever
    if germ_pose(c)[5]: g=_germ_draw(g,c)
    src,nm=NETS.get(k,(KEYS[6],NET6)) if c%N>=152 else (KEYS[6],NET6)
    g=g*(1-nm)+src*nm                                         # the net guard stands in front of it all
    return o*(1-GZ)+g*GZ
# ---- impacts: the basket dips when the germ lands, the gate bounces when it slams ---------------------------
def shove(o,box,dy):
    x0,y0,x1,y1=box; m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1; m=cv2.GaussianBlur(m,(0,0),8)
    return cv2.remap(o,XX,(YY-dy*m).astype(np.float32),cv2.INTER_LINEAR)
BOUNCE=[5,-3,2,-1]
# ---- title: one layer, same on every frame -------------------------------------------------------------------
import plate_title_lib as PT
from PIL import Image,ImageDraw,ImageFilter
_ink=Image.new("L",(W,H),0); _d=ImageDraw.Draw(_ink); _f=PT.font(102,"Black")
for word,y in (("ALL",44),("CLEAR.",156)):
    w=sum(_d.textlength(ch,font=_f)*1.06 for ch in word); PT.tracked(_d,(int(222-w/2),y),word,_f,255,0.06)
TI=np.asarray(_ink,np.float32)/255
_b=Image.new("L",(W,H),0); ImageDraw.Draw(_b).rectangle((16-30,69-36,425+30,256+36),fill=255)
BLK=(np.asarray(_b.filter(ImageFilter.GaussianBlur(28)),np.float32)/255)[...,None]
SH=cv2.GaussianBlur(np.roll(np.roll(TI,3,0),3,1),(0,0),1.3)[...,None]*0.85
def title(o):
    o=o*(1-BLK*0.5); o=o*(1-SH)+np.float32([9,18,28])*SH
    t=TI[...,None]; return o*(1-t)+np.float32([140,198,226])*t
def frame(c):
    k=key(c); kb=key(c,'B'); kc=key(c,'C')
    inW=GW0<=c%N<GW1
    def K(kk): return ROPEK2[kk] if (inW and kk in ROPEK2) else ROPEK[kk]
    mix=K(k)*RG+K(kb)*RB+K(kc)*RC
    if 156<=c%N<168 and k==12: mix=mix*(1-SIGH)+KEYS[17]*SIGH   # the slam, then the sigh
    o=PLATE*(1-ZONE)+mix*ZONE
    o=germs(o,c,k,amp=3.0 if 9<=c%N<30 else 1.0)
    if inW:
        o=gate_rig(o,c,k)
        o=rope(o,knot(c),RING[k])                       # lever rope: from the turned lever's knot to the ring
    cc=c%N
    if 30<=cc<42: o=shove(o,(40,1180,345,1525),6*np.exp(-(cc-30)/3.5)*np.cos((cc-30)*1.3))
    o=bell(o,c,k)

    o=draft(o,c)
    o=hairs(o,c)
    o=title(o)
    return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    for c in map(int,sys.argv[2:]): cv2.imwrite(f'{out}/f{c:03d}.jpg',frame(c),[cv2.IMWRITE_JPEG_QUALITY,92])
