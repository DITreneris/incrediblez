"""OVERTHINKER: the plate, the big man's faces, the tiny man's sprites, the ball, the title and the maker's plate.
Master pixels 1080x1920.

The 16 sources are one painting with only the tiny man and the ball changing (difference 0.0 elsewhere), so the plate is
the per-pixel median of the frames where nothing stands in that pixel. The tiny man comes from the two pose sheets
(keyed off magenta, one scale per sheet so his head is one size), the ball is cut once (frame 4) and rolled in code."""
import os, sys, glob, numpy as np, cv2
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(os.path.dirname(HERE))
import plate_title_lib as PT
rgb=lambda f: np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
F={i: rgb(f'sources/over_{i:02d}.png') for i in range(1,17)}
H,W=1920,1080; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def zone(poly,feather=6):
    m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.array(poly,np.int32)],1); return cv2.GaussianBlur(m,(0,0),feather) if feather else m
def put(img,src,z): a=z[...,None]; return img*(1-a)+src*a

# ---- plate: per pixel, the value most frames agree on (the largest cluster within 8 levels), averaged.
# A plain median kept a ghost where the man or the ball stands in nearly half the frames.
_S=np.stack([F[i] for i in F]); PLATE=np.median(_S,0).astype(np.float32)
_R=_S[:,100:820]; _cnt=np.stack([(np.abs(_R-_R[i]).mean(3)<8).sum(0) for i in range(16)]); _best=_cnt.argmax(0)
_ref=np.take_along_axis(_R,_best[None,...,None].repeat(3,3),0)[0]; _in=(np.abs(_R-_ref).mean(3)<8)[...,None]
PLATE[100:820]=(_R*_in).sum(0)/_in.sum(0)
_sp=PLATE[425:455,486:516]; PLATE[425:455,486:516]=cv2.medianBlur(_sp.clip(0,255).astype(np.uint8),9)   # one leftover speck

# ---- the cavity (the ball and the man are clipped by the skull's cut rim)
CAV=zone([(150,470),(160,400),(200,330),(260,272),(340,217),(430,182),(540,162),(650,157),(760,172),(850,212),(920,272),(970,352),(1000,432),(1005,520),(992,600),(962,680),(905,738),(800,768),(650,778),(500,768),(350,772),(250,768),(172,750),(142,700),(136,600),(141,520)],1.5)

# ---- the big man's faces: Gemini edits of frame 1, registered by features, toned to the ring round a tight eye-and-brow zone
Z_EYE=zone([(96,790),(150,762),(250,752),(330,772),(372,840),(330,905),(200,912),(110,880)],9)*(1-zone([(60,700),(420,700),(420,752),(60,744)],4))
def _edit(name):
    E=np.load(f'build/{name}_reg.npy'); ring=(cv2.GaussianBlur(Z_EYE,(0,0),14)>0.03)&(Z_EYE<0.2)
    return E*(PLATE[ring].mean(0)/E[ring].mean(0))
FACES={}
for _k,_n in (('up','up_1'),('shut','shut_1')):
    if os.path.exists(f'build/{_n}_reg.npy'): FACES[_k]=_edit(_n)
if 'up' in FACES:                                    # the edit turned the amber iris grey-green: tint it back
    _u=FACES['up']; _iris=((_u[...,1]>_u[...,0]-12)&(_u.mean(2)>70)&(_u.mean(2)<190)&(_u.max(2)-_u.min(2)>18)&(Z_EYE>0.6)&(xx>170)&(xx<300)&(yy>780)&(yy<880)).astype(np.float32)
    _iris=cv2.GaussianBlur(_iris,(0,0),1.5)[...,None]; FACES['up']=_u*(1-_iris)+_u.mean(2,keepdims=True)*np.array([1.28,0.98,0.52],np.float32)*_iris
def face(img,which): return img if which=='calm' else put(img,FACES[which],Z_EYE)

# ---- the tiny man: sprites keyed off magenta. feet = bottom centre.
HANDS_LOW=1.0
def _key(path,scale):
    I=rgb(path); k=np.minimum(I[...,0],I[...,2])-I[...,1]; a=1-np.clip((k-70)/110,0,1)
    a=cv2.GaussianBlur(a,(0,0),0.7); bg=np.array([255,0,255],np.float32)
    C=np.clip((I-(1-a[...,None])*bg)/np.maximum(a[...,None],0.25),0,255)
    n,lab,st,cen=cv2.connectedComponentsWithStats((a>0.5).astype(np.uint8),8); out=[]
    for i in np.where(st[1:,4]>4000)[0]+1:
        x,y,w,h=st[i,:4]; x0,y0,x1,y1=max(0,x-4),max(0,y-4),x+w+4,y+h+4
        al=a[y0:y1,x0:x1]*cv2.dilate((lab[y0:y1,x0:x1]==i).astype(np.uint8),np.ones((5,5),np.uint8))
        s=cv2.resize(C[y0:y1,x0:x1],None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA); al=cv2.resize(al,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
        rows=np.where(al.max(1)>0.4)[0]; bot=rows.max(); cols=np.where(al[bot-8:bot+1].max(0)>0.4)[0]
        lo=al.copy(); lo[:int(rows.min()+0.38*(bot-rows.min()))]=0 if (bot-rows.min())<0 else lo[:int(rows.min()+0.38*(bot-rows.min()))]*HANDS_LOW
        cs=np.where(lo.max(0)>0.5)[0]; xr=cs.max(); hy=np.where(lo[:,xr-6:xr+1].max(1)>0.5)[0]     # the hands: the rightmost point (below the head for the push poses)
        out.append(dict(rgb=s,a=al,foot=((cols.min()+cols.max())/2.0,float(bot)),hand=(float(xr-3),float(hy.mean())),h=float(bot-rows.min()),key=(round(cen[i][1]/300),cen[i][0])))
    return [o for o in sorted(out,key=lambda o:o['key'])]
MAN_H=290.0                                          # the standing man in frame 1
_p8=_key('sources/sheets/poses8.png',1.0); S8=MAN_H/_p8[0]['h']; _p8=_key('sources/sheets/poses8.png',S8)
POSE=dict(zip(('stand','poke','recoil','walk_a','walk_b','shove_low','shove_mid','shove_up'),_p8))
HANDS_LOW=0.0
S4=float(os.environ.get('S4',0.50)); _p4=_key('sources/sheets/push4.png',S4)
POSE.update(dict(zip(('push_1','push_2','push_3','push_4'),_p4)))
# two single poses made later (Gemini, on magenta): the victory (fists up) and the lift seen from behind.
# Scaled by the head so he stays one size: victory head-top to feet 875 px in its image, behind's head 200 px (0.17 of a body).
_v=_key('sources/sheets/victory_1.png',MAN_H/875.0)[0]; POSE['victory']=_v
_bh=_key('sources/sheets/behind_1.png',MAN_H/(200/0.172))[0]; POSE['behind']=_bh

# ---- v4: whole movement sheets (Gemini, on magenta, from build/character_sheet.png), 16 poses each, read row by row.
# One scale per sheet, by the standing height (walk16_b and top16_a draw him with a smaller head than the rest).
def _despill(P):
    for p in P:                                        # magenta spill shows as pink hands: no part of him is bluer than it is green
        s=p['rgb']; sp=s[...,2]>s[...,1]+6; s[...,2]=np.minimum(s[...,2],s[...,1]+6); s[...,0]=np.where(sp,np.minimum(s[...,0],1.3*s[...,1]+10),s[...,0])
    return P
def _feet(p):
    """(back foot, front foot) for a sprite facing right: the lowest point, and the lowest point at least a shoe away from it."""
    al=p['a']; h,w=al.shape; low=np.full(w,-1.0)
    for x in range(w):
        r=np.where(al[:,x]>0.5)[0]
        if len(r) and r.max()>0.62*h: low[x]=r.max()
    x1=int(np.argmax(low)); y1=low[x1]; far=np.abs(np.arange(w)-x1)>0.17*p['h']; l2=np.where(far,low,-1)
    if l2.max()<0.8*h: return (float(x1),float(y1)),(float(x1),float(y1))
    x2=int(np.argmax(l2)); y2=l2[x2]; a,b=sorted([(float(x1),float(y1)),(float(x2),float(y2))]); return a,b
def _mirror(p):
    w=p['a'].shape[1]; q=dict(p); q['rgb']=p['rgb'][:,::-1].copy(); q['a']=p['a'][:,::-1].copy()
    q['foot']=(w-1-p['foot'][0],p['foot'][1]); q['hand']=(w-1-p['hand'][0],p['hand'][1]); return q
def _sheet(name,f,scale,mirror=False):
    P=_despill(_key('sources/sheets/'+f,scale))
    for i,p in enumerate(P):
        p['back'],p['front']=_feet(p)
        if mirror:
            w=p['a'].shape[1]; b,fr=p['back'],p['front']; p=_mirror(p); p['back'],p['front']=(w-1-b[0],b[1]),(w-1-fr[0],fr[1])
        POSE['%s%02d'%(name,i+1)]=p
_raw=_key('sources/sheets/walk16_b.png',1.0); _sheet('down','walk16_b.png',MAN_H*0.98/np.median([p['h'] for p in _raw[8:]]),mirror=True)
_raw=_key('sources/sheets/walk16_a.jpg',1.0); _sheet('walk','walk16_a.jpg',MAN_H*0.98/np.median([p['h'] for p in _raw[8:]]))
_raw=_key('sources/sheets/push16_b.png',1.0); _sheet('pushb','push16_b.png',1.03*20.8/23.8)          # one head for every new sheet (about 21 px): the push sheet drew it bigger
for _k in range(1,17):                                   # pushing: the hands are the rightmost point of him, palms flat on the ball
    _p=POSE['pushb%02d'%_k]; _a=_p['a'][:int(0.55*_p['a'].shape[0])]; _cs=np.where(_a.max(0)>0.5)[0]; _xr=_cs.max(); _ys=np.where(_a[:,_xr-10:_xr+1].max(1)>0.5)[0]
    _p['hand']=(float(_xr-4),float(_ys.mean()))
_raw=_key('sources/sheets/more16_b.png',1.0); _sheet('more','more16_b.png',MAN_H/np.mean([p['h'] for p in _raw[12:15]]))
for _k in range(1,7):                                    # pushing from below: palms up at the top right of him
    _p=POSE['more%02d'%_k]; _a=_p['a'][:int(0.5*_p['a'].shape[0])]; _cs=np.where(_a.max(0)>0.5)[0]; _xr=_cs.max(); _ys=np.where(_a[:,_xr-10:_xr+1].max(1)>0.5)[0]
    _p['hand']=(float(_xr-4),float(_ys.mean()))
_raw=_key('sources/sheets/top16_a.png',1.0); _sheet('top','top16_a.png',MAN_H/np.mean([_raw[2]['h'],_raw[10]['h']]))
def man(img,pose,x,y,clip=True,anchor='foot',rot=0.0):
    """Draw the man with his feet (or his hands) at (x,y), turned rot degrees about that point."""
    S=POSE[pose]; s=S['rgb']; al=S['a']; ax,ay=S[anchor]
    A=cv2.getRotationMatrix2D((ax,ay),rot,1.0); A[:,2]+=(x-ax,y-ay)
    r=cv2.warpAffine(s,A,(W,H),flags=cv2.INTER_LINEAR); a=cv2.warpAffine(al,A,(W,H),flags=cv2.INTER_LINEAR)
    if clip: a=a*CAV
    return img*(1-a[...,None])+r*a[...,None]
def feet_of(pose,x,y,rot):
    """Where the feet land when the hands are at (x,y)."""
    S=POSE[pose]; ax,ay=S['hand']; A=cv2.getRotationMatrix2D((ax,ay),rot,1.0); fx,fy=S['foot']
    return A[0,0]*fx+A[0,1]*fy+A[0,2]+x-ax, A[1,0]*fx+A[1,1]*fy+A[1,2]+y-ay

# ---- the ball: cut from frame 4 (clear of the ring and the man); its shading stays, its marble turns
BR=105.0; _bc=(867,405); _r=int(BR)+4
_b=F[4][_bc[1]-_r:_bc[1]+_r+1,_bc[0]-_r:_bc[0]+_r+1].copy(); _by,_bx=np.mgrid[-_r:_r+1,-_r:_r+1].astype(np.float32); _rr=np.hypot(_bx,_by)
B_A=np.clip(BR-_rr+0.5,0,1)
_in=(_rr<BR-2).astype(np.float32); _sh=cv2.GaussianBlur(_b*_in[...,None],(0,0),16)/np.maximum(cv2.GaussianBlur(_in,(0,0),16)[...,None],1e-3)
B_SHADE=_sh; B_TEX=(_b-_sh)*(_rr<BR-1)[...,None]
RING_TOP=zone([(578,503),(600,512),(640,518),(690,520),(740,517),(775,510),(788,502),(788,530),(578,530)],1)      # the top ring's front lip
RING_BOT=zone([(150,733),(175,745),(215,750),(255,746),(285,735),(285,775),(150,775)],1)                           # the bottom ring's front lip
def ball(img,x,y,turn_deg,lips=True):
    A=cv2.getRotationMatrix2D((_r,_r),-turn_deg,1.0); tex=cv2.warpAffine(B_TEX,A,(2*_r+1,2*_r+1),flags=cv2.INTER_LINEAR)
    spr=np.clip(B_SHADE+tex,0,255)
    T=np.float32([[1,0,x-_r],[0,1,y-_r]]); r=cv2.warpAffine(spr,T,(W,H),flags=cv2.INTER_LINEAR); a=cv2.warpAffine(B_A,T,(W,H),flags=cv2.INTER_LINEAR)*CAV
    if lips:                                       # the rings' front lips hide its foot only while it sits in them
        if abs(x-681)<30 and abs(y-396)<14: a=a*(1-RING_TOP)
        if abs(x-225)<30 and abs(y-640)<14: a=a*(1-RING_BOT)
    # a soft contact shadow under it
    sh=np.exp(-(((xx-x)/(BR*0.8))**2+((yy-(y+BR-2))/9)**2))*0.28*CAV*(1-a)
    img=img*(1-sh[...,None])
    return img*(1-a[...,None])+r*a[...,None]

def shake(img,dy):
    """The inside of the skull jolts (the camera does not move)."""
    if abs(dy)<0.05: return img
    return put(img,cv2.warpAffine(img,np.float32([[1,0,0],[0,1,dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),cv2.erode(CAV,np.ones((9,9),np.uint8)))
_rng=np.random.default_rng(5); _DUST=[(_rng.uniform(-1,1),_rng.uniform(0.3,1),_rng.uniform(0.7,1.3)) for _ in range(7)]
def dust(img,x,y,t):
    """A puff of ochre dust thrown up from (x,y); t 0..1."""
    if t is None or not 0<=t<1: return img
    a=np.zeros((H,W),np.float32)
    for dx,up,sz in _DUST:
        r=(10+34*t)*sz; cx=x+dx*(40+90*t); cy=y-up*70*t**0.7
        a=np.maximum(a,np.exp(-(((xx-cx)**2+(yy-cy)**2)/(2*r*r)))*0.55*(1-t)**1.4)
    a=(a*CAV)[...,None]; return img*(1-a)+np.array([226,196,140],np.float32)*a

def bead(img,b):
    """A bead of sweat on the big man's temple: a drop with a dark lower edge and one highlight."""
    if b is None or b[2]<=0.02: return img
    x,y,k=b; rx,ry=13*k+1,19*k+1
    d=((xx-x)/rx)**2+((yy-y)/ry)**2; a=np.clip((1-d)*3,0,1)*0.8*min(1,k*1.5)
    body=img*0.74+np.array([255,246,232],np.float32)*0.26                        # it lightens the skin a little
    out=img*(1-a[...,None])+body*a[...,None]
    edge=np.clip(1-np.abs(d-0.85)*3.0,0,1)*(yy>y-ry*0.2)*0.5*k; out=out*(1-edge[...,None])+out*0.55*edge[...,None]
    hl=np.exp(-(((xx-(x-rx*0.3))/(rx*0.28))**2+((yy-(y-ry*0.35))/(ry*0.22))**2))*0.8*k
    return out*(1-hl[...,None])+np.array([255,252,244],np.float32)*hl[...,None]

# ---- title: two lines on the green wall at lower left, one fixed layer; nothing moves there
def title_layer(lines=("OVER","THINKER"),x=40,y=1392,sizes=(92,56),lead=1.0):
    ink=Image.new("L",(W,H),0); d=ImageDraw.Draw(ink); yy0=y
    for t,sz in zip(lines,sizes): PT.tracked(d,(x,yy0),t,PT.font(sz,"Black"),255,0.05); yy0+=sz*lead
    I=np.asarray(ink,np.float32)/255
    r=np.random.default_rng(21); low=cv2.GaussianBlur(r.uniform(0,1,(H,W)).astype(np.float32),(0,0),9); low=(low-low.min())/(low.max()-low.min())
    col=np.array([236,214,170],np.float32)[None,None,:]*(0.92+0.14*low[...,None])
    sh=cv2.GaussianBlur(np.roll(np.roll(I,4,0),4,1),(0,0),1.6); hi=cv2.GaussianBlur(np.roll(np.roll(I,-1,0),-1,1),(0,0),0.6)
    ys,xs=np.where(I>0.1); return I,col,sh,hi,(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max()))
TI,TC,TS,THI,TBOX=title_layer()
PBOX=(612,592,738,614)                                # proposal: a brass plate on the face of the stair block, under the top ring
def finish(img,title=True):
    img=PT.maker_plate(img,box=PBOX,text="PROMPTANATOMY.APP",size=7.6)
    if not title: return np.clip(img,0,255)
    o=img*(1-0.9*TS[...,None])+np.array([14,20,14],np.float32)*0.9*TS[...,None]
    o=o*(1-0.5*THI[...,None])+np.array([252,244,220],np.float32)*0.5*THI[...,None]
    a=cv2.GaussianBlur(TI,(0,0),0.5)[...,None]
    return np.clip(o*(1-a)+TC*a,0,255)

# one man in every drawing: each sheet's exposure brought to the top sheet's (measured on the shirt, 6 Dec), and the
# lift-from-behind drawing, twice as crisp as the rest, softened to match them
def _shirt(p):
    a=p['a']>0.7; s=p['rgb']; m=a&(s[...,2]>s[...,0]-25)&(s.sum(-1)>330); return np.median(s[m],0) if m.sum()>50 else None
def _set_median(pre): return np.median([v for k,p in POSE.items() if k.rstrip('0123456789')==pre for v in [_shirt(p)] if v is not None],0)
_ref=_set_median('top')
for _pre in ('more','down','pushb','behind','walk'):
    _g=_ref/_set_median(_pre)
    for _k,_p in POSE.items():
        if _k.rstrip('0123456789')==_pre: _p['rgb']=np.clip(_p['rgb']*_g,0,255).astype(np.float32)
POSE['behind']['rgb']=cv2.GaussianBlur(POSE['behind']['rgb'],(0,0),0.55)

def point_of(pose,anchor,x,y,rot,pt):
    """Where a point of the sprite (pt, sprite coords) lands when its anchor is drawn at (x,y), turned rot degrees."""
    S=POSE[pose]; ax,ay=S[anchor]; A=cv2.getRotationMatrix2D((ax,ay),rot,1.0); px,py=pt
    return A[0,0]*px+A[0,1]*py+A[0,2]+x-ax, A[1,0]*px+A[1,1]*py+A[1,2]+y-ay
def lean_to(pose,anchor,F,B,R,dx=(0,),rots=np.arange(-30,30.01,0.25)):
    """Stand the pose with its anchor foot at F (moved along the tread by one of dx) and turn it so that its palms
    lie on the ball (centre B, radius R), on the side facing him. Returns (x, y, rot, miss px), least turn first."""
    best=None
    for d in dx:
        for r in rots:
            hx,hy=point_of(pose,anchor,F[0]+d,F[1],r,POSE[pose]['hand'])
            if hx>B[0]-0.25*R: continue
            e=abs(np.hypot(hx-B[0],hy-B[1])-R); key=(e>5.0,e>1.5,abs(r)+0.2*abs(d),e)
            if best is None or key<best[0]: best=(key,(F[0]+d,F[1],float(r),float(e)))
    return best[1] if best else (F[0],F[1],0.0,999.0)

# ---- contact shadows under his shoes: warm dark brown, soft; they fade and shrink as a foot lifts off its tread
SH_COL=np.array([55,32,18],np.float32)
def feet_world(pose,anchor,x,y,rot):
    S=POSE[pose]
    if 'back' not in S: S['back'],S['front']=_feet(S)
    return [point_of(pose,anchor,x,y,rot,S[k]) for k in ('back','front')]
def shoe_shadows(img,feet,levels):
    m=np.zeros((H,W),np.float32)
    for fx,fy in feet:
        below=[L for L in levels if L>=fy-5]
        if not below: continue
        lv=min(below); d=max(0.0,lv-fy); k=max(0.0,1-d/70.0)
        if k<=0: continue
        cv2.ellipse(m,(int(round(fx)),int(round(lv+1))),(int(22+8*k),int(5+2*k)),0,0,360,0.62*k,-1)
    if not m.any(): return img
    m=cv2.GaussianBlur(m,(0,0),3.0)*CAV
    return img*(1-m[...,None])+SH_COL*m[...,None]
