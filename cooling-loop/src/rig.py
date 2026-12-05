import os
# NO SWEAT rig: plate = Cooling_01; the foreman from key frames; one valve stem; drops drawn in code; eye B.
import numpy as np, cv2
from PIL import Image, ImageDraw
import plate_title_lib as PT
import timeline as clock
L=lambda n: np.asarray(Image.open(f'sources/cool_{n:02d}.png').convert('RGB')).astype(np.float32)
M=L(1); H,W=M.shape[:2]
M=np.load('build/dome_fill.npy')[...,:3].astype(np.float32)          # the porthole taken out (dome.py): four reviewers read it as a drop
yy,xx=np.mgrid[:H,:W].astype(np.float32)
sm=lambda m,s: cv2.GaussianBlur(np.asarray(m,np.float32),(0,0),s)
def poly(pts):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],1); return m.astype(np.float32)
f=M.astype(int); teal=(f[...,1]>f[...,0]-5)&(f[...,2]>f[...,0]-10)
HEAD=sm(cv2.morphologyEx((~teal).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8)),2)
# ---- the foreman and his lever: three drawings (01 hand over the knob, 05 gripping, 09 lever thrown)
FZ=sm(poly([(0,690),(360,660),(380,575),(610,575),(640,690),(985,700),(985,1100),(0,1100)]),5)[...,None]      # the crew below the valve bank: all three men from one key
def tone(src,dst,zone):
    ring=((sm(zone[...,0],20)>0.05)&(zone[...,0]<0.3)).astype(np.float32)[...,None]
    lo=lambda I: sm(I*ring,30)/(sm(ring[...,0],30)[...,None]+1e-4)
    return src*(lo(dst)+2)/(lo(src)+2)
KEYS={k:L(k)*(M[700:1100,:985].mean((0,1))/L(k)[700:1100,:985].mean((0,1))) for k in (1,2,5,9)}
_m=np.load('edits/mid_4_reg.npy').astype(np.float32); KEYS['m']=_m*(M[700:1100,:985].mean((0,1))/_m[700:1100,:985].mean((0,1)))   # Gemini: halfway 05 -> 09, the push under strain
for _n in (2,4):
    _m=np.load(f'edits/rec_{_n}_reg.npy').astype(np.float32); KEYS[f'r{_n}']=_m*(M[700:1100,:985].mean((0,1))/_m[700:1100,:985].mean((0,1)))   # Gemini: 09 -> 01, the lever springing back   # frames differ <1 % in level
_m=np.load('edits/dust_2_reg.npy').astype(np.float32); KEYS['d2']=_m*(M[700:1100,:985].mean((0,1))/_m[700:1100,:985].mean((0,1)))   # Gemini: job done, he dusts off his hands
FOREZ=sm(poly([(425,575),(650,575),(690,760),(640,960),(560,1100),(400,1100),(415,760)]),5)[...,None]   # the foreman alone
_m=np.load('edits/dust_3_reg.npy').astype(np.float32); KEYS['d3']=_m*(M[700:1100,:985].mean((0,1))/_m[700:1100,:985].mean((0,1)))   # Gemini: the same, palms apart
UPZ=sm(poly([(425,575),(650,575),(690,760),(640,800),(415,800)]),3)[...,None]     # his head, chest and arms, above the lever's knob
_m=np.load('edits/dust_apart_reg.npy').astype(np.float32); KEYS['da']=_m*(KEYS['d2'][700:1100,:985].mean((0,1))/_m[700:1100,:985].mean((0,1)))   # Gemini, an edit of d2: the same man, hands apart
# The Gemini drawings are 3-4x softer than the painting (Laplacian variance 112-120 against 478): sharpen each crew
# drawing towards the painting's level, so a pose change is not also a change of focus.
def _lapvar(img):
    g=cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY)[600:1000,330:640].astype(np.float32)
    return float(cv2.Laplacian(g,cv2.CV_32F).var())
_TARGET=420.0
for _k in list(KEYS):
    if _lapvar(KEYS[_k])>=_TARGET*0.85: continue
    _b=cv2.GaussianBlur(KEYS[_k],(0,0),1.1); _lo,_hi=0.0,6.0
    for _ in range(14):
        _a=(_lo+_hi)/2; _s=KEYS[_k]+_a*(KEYS[_k]-_b)
        if _lapvar(_s)<_TARGET: _lo=_a
        else: _hi=_a
    KEYS[_k]=np.clip(KEYS[_k]+_lo*(KEYS[_k]-_b),0,255)
# The dusting drawings come with a painted cloud of dust that hangs like smoke and changes shape on every swap:
# take it off. Over the wall it is replaced by the clean wall of 01; the specks left on his vest are painted out.
# The dust is made in code instead, as a puff on each clap (anim.py).
for _k in ('d2','da'):
    _f=KEYS[_k]; _sat=_f.max(2)-_f.min(2); _lum=_f.mean(2); _loc=cv2.GaussianBlur(_lum.astype(np.float32),(0,0),9)
    _zone=(xx>470)&(xx<665)&(yy>690)&(yy<905)
    _skin=cv2.dilate(((_f[...,0]-_f[...,2]>48)&(_f[...,0]>120)&_zone).astype(np.uint8),np.ones((7,7),np.uint8))>0
    _red=cv2.dilate(((_f[...,0]>120)&(_f[...,1]<95)&(_f[...,2]<85)).astype(np.uint8),np.ones((9,9),np.uint8))>0
    _wall=_zone&~_skin&~_red&((xx>=592)|((xx>=548)&(yy<752)))     # where 01 shows bare wall (its hands end at x 560, its knob at 580)
    _w=sm(_wall,2.0)[...,None]; _f=_f*(1-_w)+KEYS[1]*_w
    _sp=(_zone&(_sat<55)&(_lum>_loc+10)&~_skin&~_red).astype(np.uint8)
    _f=cv2.inpaint(np.clip(_f,0,255).astype(np.uint8),cv2.dilate(_sp,np.ones((5,5),np.uint8)),4,cv2.INPAINT_TELEA).astype(np.float32)
    KEYS[_k]=_f
# The crew as layers: the left worker and the towel man always from their own drawing (01, or 09 for the
# towel man's wipe), the foreman with his lever from his pose's drawing. Walls match across the drawings.
LEFTZ=sm(poly([(0,690),(230,686),(300,686),(345,700),(346,800),(322,820),(318,900),(310,985),(292,1012),(286,1105),(0,1105)]),1.5)[...,None]
TOWELZ=sm(poly([(678,690),(985,690),(985,1105),(678,1105)]),1.5)[...,None]
def foreman(o,k,towel=1):
    o=o*(1-FZ)+KEYS[k]*FZ                                   # the foreman, his lever and the wall around him
    o=o*(1-TOWELZ*FZ)+KEYS[towel]*TOWELZ*FZ                 # the towel man: only when he acts
    return o*(1-LEFTZ*FZ)+KEYS[1]*LEFTZ*FZ                  # the left worker never changes; he stands in front
# ---- the valve stem above the lever: lifts as the lever reaches its stop
STEM=sm(poly([(596,495),(626,495),(626,640),(596,640)]),1.2)[...,None]
def stem(o,lift):
    if lift<=0.01: return o
    Mt=np.float32([[1,0,0],[0,1,-lift]]); sh=cv2.warpAffine(M,Mt,(W,H)); a=cv2.warpAffine(STEM,Mt,(W,H))[...,None] if STEM.ndim==2 else cv2.warpAffine(STEM[...,0],Mt,(W,H))[...,None]
    a=a*1.0; return o*(1-a)+sh*a*(1+0.25*min(1,lift/12))
# ---- a drop of sweat: clear, it magnifies what is under it, a dark rim, one soft highlight from the upper right
def drop(o,cx,cy,r,el=1.0,ang=90.0,k=1.0,hk=1.0):
    if r<0.8 or k<=0: return o
    R=int(r*el*1.8+8); x0,x1=int(cx-R),int(cx+R); y0,y1=int(cy-R),int(cy+R)
    if x0<0 or y0<0 or x1>W or y1>H: return o
    py,px=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    a=np.radians(ang); ux,uy=np.cos(a),np.sin(a)             # long axis points downhill
    u=(px-cx)*ux+(py-cy)*uy; v=-(px-cx)*uy+(py-cy)*ux
    u=np.where(u>0,u/(r*el),u/r); v=v/r; d=np.sqrt(u*u+v*v)
    inside=np.clip((1-d)*r/1.2,0,1)
    mag=0.82; sx=cx+(px-cx)*mag; sy=cy+(py-cy)*mag-0.15*r      # the skin under it, magnified and a little lifted
    under=cv2.remap(o,(sx).astype(np.float32)-0+0,(sy).astype(np.float32),cv2.INTER_LINEAR) if False else None
    patch=o[y0:y1,x0:x1]
    mx=((sx-x0)).astype(np.float32); my=((sy-y0)).astype(np.float32)
    lens=cv2.remap(patch,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    rim=np.clip((d-0.5)/0.5,0,1)**1.3*inside
    hx,hy=cx+0.33*r,cy-0.38*r; hl=np.exp(-(((px-hx)**2+(py-hy)**2)/(0.20*r+0.8)**2))*1.0
    sh=np.clip(1-np.sqrt(((px-cx+0.25*r)/(r*1.1))**2+((py-cy-0.35*r)/(r*1.0))**2),0,1)*(1-inside)*0.5
    out=patch*(1-sh[...,None]*k)
    body=(lens*1.03+np.array([4,8,12],np.float32))*(1-0.42*rim[...,None])
    out=out*(1-inside[...,None]*k)+body*inside[...,None]*k
    out=out+np.array([255,250,240],np.float32)*hl[...,None]*inside[...,None]*k*0.9*hk
    o=o.copy(); o[y0:y1,x0:x1]=out; return o
HOLES=np.load('src/holes.npy')
keep=[]
for h in HOLES:
    if all(np.hypot(h[0]-q[0],h[1]-q[1])>16 for q in keep): keep.append(h)
HOLES=np.array(keep); rng=np.random.default_rng(3); HSIZE=rng.uniform(0.55,1.25,len(HOLES))
# ---- eye B: only the eye area, its painted bead removed (our drop goes where it lands)
EB=np.asarray(Image.open('check/closed_b.png').convert('RGB')).astype(np.float32)
bead=np.zeros((H,W),np.uint8); cv2.circle(bead,(461,1485),11,1,-1); cv2.ellipse(bead,(461,1474),(6,10),0,0,360,1,-1)
EB=cv2.inpaint(np.clip(EB,0,255).astype(np.uint8),bead,6,cv2.INPAINT_TELEA).astype(np.float32)
EYEZ=sm(((xx-560)/520.0)**2+((yy-1390)/215.0)**2<1,18)[...,None]
HALFZ=sm((xx>300)&(xx<680)&(yy>1290)&(yy<1398),5)[...,None]
_EBup=cv2.warpAffine(EB,np.float32([[1,0,0],[0,1,-58]]),(W,H),borderMode=cv2.BORDER_REFLECT)
def half(o): return o*(1-HALFZ)+_EBup*HALFZ
def eye(o,c):            # c 0 open .. 1 shut
    return o if c<=0 else o*(1-EYEZ*c)+EB*EYEZ*c
# ---- the sun from the top right
_ax=np.array([-0.62,0.78]); _ax/=np.hypot(*_ax); _src=np.array([1180.,-180.])
_t=(xx-_src[0])*_ax[0]+(yy-_src[1])*_ax[1]; _n=np.abs((xx-_src[0])*_ax[1]-(yy-_src[1])*_ax[0])
_shaft=np.exp(-(_n/(140+0.28*_t))**2)*np.clip(_t/300,0,1)*np.exp(-np.clip(_t-1150,0,None)/300)
_ANG=np.arctan2(yy-_src[1],xx-_src[0]).astype(np.float32); _SH=((1-HEAD)*_shaft*0.55).astype(np.float32)
AIR=(_SH*(1+0.25*np.sin(_ANG*90)))[...,None]
LIT=(HEAD*np.clip((560-yy)/160,0,1)*(0.55*_shaft+0.35*np.exp(-(((xx-760)/300)**2+((yy-170)/260)**2))))[...,None]
def beam(o,k,ph=0.0):
    if k<=0: return o
    a=(_SH*(1+0.35*np.sin(_ANG*90+ph)))[...,None]*k                 # the rays drift: whole turns of phase per loop
    o=o*(1-a*0.4)+np.array([255,214,140],np.float32)*a*0.85
    l=LIT*k; return o*(1+0.32*l)+np.array([60,30,0],np.float32)*l
# ---- a wet sheen on the skin that dries from its edges
def sheen(o,cx,cy,rx,ry,k):
    if k<=0: return o
    m=sm(((xx-cx)/(rx*k))**2+((yy-cy)/(ry*k))**2<1,6)*HEAD
    spec=np.clip(sm(np.random.default_rng(5).normal(0,1,(H,W)),3)*2.2,0,1)
    return o*(1+0.16*m[...,None])+np.array([255,245,230],np.float32)*(m*spec*0.35)[...,None]
# ---- title, holes under it stay dry
def title_mask():
    ink=Image.new("L",(W,H),0); d=ImageDraw.Draw(ink); f=PT.font(70,"Black")
    PT.tracked(d,(792,150),"NO",f,255,0.06); PT.tracked(d,(732,228),"SWEAT.",f,255,0.06)
    return np.asarray(ink,np.float32)/255
TI=title_mask(); ys,xs=np.where(TI>0.1); TBOX=(xs.min()-30,ys.min()-24,xs.max()+30,ys.max()+26)
def title(o):
    blk=np.zeros((H,W),np.float32); blk[TBOX[1]:TBOX[3],TBOX[0]:TBOX[2]]=1
    o=o*(1-sm(blk,30)[...,None]*0.38)
    s_=sm(np.roll(np.roll(TI,3,0),3,1),1.3)[...,None]*0.85; o=o*(1-s_)+np.array([28,18,9])*s_
    a=sm(TI,0.5)[...,None]; return o*(1-a)+np.array([226,198,140],np.float32)*a
def under_title(x,y,pad=14): return TBOX[0]-pad<x<TBOX[2]+pad and TBOX[1]-pad<y<TBOX[3]+pad

# ---- heat: the scalp and brow redden under the sun, cool as the sweat dries
HEATZ=(HEAD*np.clip((1250-yy)/200,0,1)*(1-sm(poly([(0,430),(985,560),(985,1210),(0,1210)]),6)))[...,None]
def heat(o,k): return o if k<=0 else o*(1+np.array([0.07,-0.03,-0.06],np.float32)*k*HEATZ)
# ---- the red cylinder: its glow builds, its piston jumps when the lever lands
GLOWZ=sm(((xx-88)/52.0)**2+((yy-575)/60.0)**2<1,8)[...,None]
def glow(o,k):
    return o if k<=0 else o*(1+0.35*k*GLOWZ)+np.array([90,30,0],np.float32)*GLOWZ*k
# the piston slides in its glass: the glow above it and the rod below it stretch (one vertical remap in the cylinder's band)
_PB=sm((xx>40)&(xx<136)&(yy>528)&(yy<806),2.5)
_PY=(532.,622.,680.,800.)                              # glass top (fixed), piston top, piston bottom, rod end (fixed)
def piston(o,dy):
    if abs(dy)<0.05: return o
    y0,y1,y2,y3=_PY; a,b=y1-dy,y2-dy
    src=np.where(yy<a, y0+(yy-y0)*(y1-y0)/(a-y0), np.where(yy<b, yy+dy, y2+(yy-b)*(y3-y2)/(y3-b)))
    my=(yy+(src-yy)*_PB*((yy>y0)&(yy<y3))).astype(np.float32)
    return cv2.remap(o.astype(np.float32),xx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
# ---- the valve bank: stems (cone to collar) in four groups, left to right
STEMX=clock.STEMX
def _top(x): return 462+(x-220)*0.2
def _bot(x): return 600+(x-220)*0.11
LIP=np.load('src/lip.npy') if os.path.exists('src/lip.npy') else np.load('lip.npy')   # the window's top edge, measured per column (lip.py)
LIPM=sm(yy>LIP[np.clip(xx.astype(int),0,W-1)]+4,1.5)[...,None]          # the stems slide up behind it
GROUP=[clock.stem_group(x) for x in STEMX]
STEMM=[]
for x in STEMX:
    w=22-0.012*(x-220); STEMM.append(sm(poly([(x-w,_top(x)-14),(x+w,_top(x)-14),(x+w,_bot(x)+16),(x-w,_bot(x)+16)]),1.2))
def valves(o,lifts,src=None):
    src=M if src is None else src
    for m,L_ in zip(STEMM,lifts):
        if L_<0.1: continue
        Mt=np.float32([[1,0,0],[0,1,-L_]]); a=cv2.warpAffine(m,Mt,(W,H))[...,None]*LIPM
        o=o*(1-a)+cv2.warpAffine(src,Mt,(W,H))*a*(1+0.22*min(1,L_/10))
    return o
# ---- the eye: open, half, shut, squeeze (the lower lid rises)
def squeeze(o,k):
    if k<=0: return o
    z=sm((xx>280)&(xx<700)&(yy>1380)&(yy<1560),8)[...,None]
    up=cv2.warpAffine(EB,np.float32([[1,0,0],[0,1,-7*k]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    return o*(1-z)+up*z*0.92+o*z*0.08
# ---- a painted drop (grill 4, A): see-through, skin-coloured, a light crescent along its lower edge,
#      one soft white point near the top, a thin dark edge only on the shadow side; no lens
def pdrop(o,cx,cy,r,el=1.0,ang=90.0,k=1.0,hk=1.0,bold=1.0):
    if r<=clock.BEAD_MIN or k<=0: return o
    R_=int(r*el*1.6+8); x0,x1=int(cx-R_),int(cx+R_); y0,y1=int(cy-R_),int(cy+R_)
    if x0<0 or y0<0 or x1>W or y1>H: return o
    py,px=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    a=np.radians(ang); ux,uy=np.cos(a),np.sin(a)
    u=(px-cx)*ux+(py-cy)*uy; v=-(px-cx)*uy+(py-cy)*ux
    un=np.where(u>0,u/(r*el),u/r); vn=v/r; d=np.sqrt(un*un+vn*vn)
    inside=np.clip((1-d)*r/1.0,0,1)
    patch=o[y0:y1,x0:x1]
    down=np.clip(un,0,1)                                                # toward the downhill end
    cres=np.clip(1-np.abs(d-0.80)/0.11,0,1)*np.clip(un,0,1)**1.5*inside   # light gathered in the lower rim
    edge=np.clip(1-np.abs(d-1.0)/0.12,0,1)
    side=np.clip(((px-cx)*-0.7+(py-cy)*0.7)/(r*el),0,1)                # lower-left: away from the light
    hx,hy=cx+0.32*r,cy-0.22*r; hl=np.exp(-(((px-hx)**2+(py-hy)**2)/(0.15*r+0.6)**2))
    sh=np.clip(1-np.sqrt(((px-cx+0.2*r)/(r*1.05))**2+((py-cy-0.3*r)/(r*el*1.0))**2),0,1)*(1-inside)
    out=patch*(1-0.22*sh[...,None]*k)
    mx=(cx+(px-cx)/1.08-x0).astype(np.float32); my=(cy+(py-cy)/1.08-y0).astype(np.float32)   # audit 05: 1.08x, no lens rim
    lens=cv2.remap(patch,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    body=lens*(0.95+0.05*down[...,None])+np.array([8,7,7],np.float32)
    out=out*(1-inside[...,None]*k)+body*inside[...,None]*k
    out=out*(1+0.18*bold*cres[...,None]*k)+np.array([22,18,14],np.float32)*bold*cres[...,None]*k
    out=out*(1-np.clip(0.17*bold,0,0.5)*(edge*side)[...,None]*k)          # audit 02: the outline 70 % lighter, shadow side only
    out=out+np.array([255,250,240],np.float32)*(hl*inside)[...,None]*0.75*k*hk
    o=o.copy(); o[y0:y1,x0:x1]=out; return o

_lum=cv2.GaussianBlur(M.mean(2),(0,0),0.8)
BROWHAIR=sm((_lum<cv2.GaussianBlur(M.mean(2),(0,0),6)-6)&(yy>1180)&(yy<1340)&(xx>350)&(xx<990),0.7)[...,None]
def neck(o,ax,ay,bx,by,w,k=1.0):
    """a thin bridge of water from (ax,ay) to (bx,by): the drop still holds on (audit 06, 10)"""
    if k<=0: return o
    n=int(max(2,np.hypot(bx-ax,by-ay)/3))
    for t in np.linspace(0,1,n):
        o=pdrop(o,ax+(bx-ax)*t,ay+(by-ay)*t,max(1.0,w*(0.6+0.4*abs(t-0.5)*2)),el=1.0,ang=90,k=k,hk=0.0)
    return o
