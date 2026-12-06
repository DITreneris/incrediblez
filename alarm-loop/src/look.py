"""HOLD THE FORT: the plate, the zones, the spider, the faces, the jar, the title and the maker's plate.
Master pixels 1080x1920.

The 16 sources are one picture (registered within 0.6 px) whose still areas boil. The median of the 16 is the plate
outside the chest; the chest comes from frame 14, the calm frame closest to the median. Moving parts come from
named frames inside feathered zones. The four faces (frame 1's terror and three Gemini edits) are registered by
features (src/reg_feat.py) and toned to the ring round the face zone."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(os.path.dirname(HERE))
import plate_title_lib as PT
rgb=lambda f: np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
F={i: rgb(f'sources/alarm_{i:02d}.png') for i in range(1,17)}
H,W=1920,1080; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
MED=np.median(np.stack([F[i] for i in F]),0)

def zone(poly,feather=6):
    m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.array(poly,np.int32)],1); return cv2.GaussianBlur(m,(0,0),feather)
def rect(x0,y0,x1,y1,f=6): return zone([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],f)
def put(img,src,z):
    a=z[...,None]; return img*(1-a)+src*a

# ---- the plate: median everywhere, frame 14's chest (guards upright, bellows open, flags down)
Z_CHEST=zone([(185,610),(840,610),(840,1000),(770,1175),(250,1175),(185,1000)],6)
PLATE=put(MED,F[14],Z_CHEST)
# the spider stands in the same place in most frames, so the median keeps a ghost of it: where it walks, the wall and
# the finger come from the 85th percentile in brightness instead (the spider is the darkest thing there)
_st=np.stack([F[i][1070:1170,760:975] for i in F]); _lum=_st.mean(3); _k=np.argsort(_lum,0)[13]
_clean=np.take_along_axis(_st,_k[None,...,None].repeat(3,3),0)[0]
_c=MED.copy(); _c[1070:1170,760:975]=_clean; PLATE=put(PLATE,_c,rect(772,1078,966,1162,4))

# ---- faces: terror is the plate's own; the others are edits, toned to the ring round the face
Z_FACE=zone([(372,300),(640,300),(668,420),(640,560),(560,610),(430,610),(372,520)],8)
Z_EYES=zone([(395,345),(640,345),(640,440),(395,440)],7)
def _edit(name,z):
    E=np.load(f'build/{name}_reg.npy'); ring=(cv2.GaussianBlur(z,(0,0),12)>0.03)&(z<0.2)
    return E*(PLATE[ring].mean(0)/E[ring].mean(0))
FACES={'right':(_edit('eyes_right_2',Z_EYES),Z_EYES),'up':(_edit('eyes_up_1',Z_EYES),Z_EYES),'relief':(_edit('relief_1',Z_FACE),Z_FACE),
       'oneeye':(_edit('oneeye_1',Z_FACE),Z_FACE)}
def face(img,which):
    if which=='terror': return img
    src,z=FACES[which]; return put(img,src,z)

# ---- the spider: frame 1's, cut where it is darker than the plate (the plate has no spider), darkened and grown
_sz=rect(850,1090,960,1152,2); _d=(cv2.cvtColor(PLATE,cv2.COLOR_RGB2GRAY)-cv2.cvtColor(F[1],cv2.COLOR_RGB2GRAY))*_sz
SP_M=np.clip((_d-10)/18,0,1)
_n,_lab,_st,_=cv2.connectedComponentsWithStats((SP_M>0.3).astype(np.uint8),connectivity=8)   # body and legs only: drop specks of boil
_keep=np.isin(_lab,1+np.where(_st[1:,4]>=60)[0]); _keep=cv2.dilate(_keep.astype(np.uint8),np.ones((3,3),np.uint8))
SP_M=cv2.GaussianBlur(SP_M*_keep,(0,0),0.6)
_ys,_xs=np.where(SP_M>0.05); SP_BOX=(_xs.min()-4,_ys.min()-4,_xs.max()+5,_ys.max()+5)
x0,y0,x1,y1=SP_BOX; SP_RGB=F[1][y0:y1,x0:x1]*0.62*np.array([0.93,0.81,0.77],np.float32); SP_A=SP_M[y0:y1,x0:x1]   # darkened, toned to the hanging spider (hang_2)
SP_FOOT=((x0+x1)/2-x0, float(np.where(SP_A.max(1)>0.3)[0].max()))      # mid-point of the lowest feet, in the cut
def spider(img,x,y,scale=1.4,deg=0.0,alpha=1.0):
    """Draw the spider with its feet's mid-point at (x,y), grown by scale and turned by deg."""
    A=cv2.getRotationMatrix2D(SP_FOOT,deg,scale); A[:,2]+=(x-SP_FOOT[0],y-SP_FOOT[1])
    r=cv2.warpAffine(SP_RGB,A,(W,H),flags=cv2.INTER_CUBIC); a=cv2.warpAffine(SP_A,A,(W,H),flags=cv2.INTER_LINEAR)*alpha
    return img*(1-a[...,None])+r*a[...,None]
SP_HOME=(SP_BOX[0]+SP_FOOT[0], SP_BOX[1]+SP_FOOT[1])   # where frame 1 has it

# ---- guards: two painted poses, upright (frame 14) and lunging (frame 7)
Z_GUARD=[zone([(336,858),(446,858),(446,1000),(336,1000)],4),                 # left, on its tower
         zone([(452,958),(458,866),(476,866),(480,906),(600,906),(600,1032),(452,1032)],4),   # centre, and the standing pose's spear tip up into the heart
         zone([(588,858),(704,858),(704,1000),(588,1000)],4)]                  # right, on its tower
def guards(img,poses):
    for z,p in zip(Z_GUARD,poses):
        if p=='lunge': img=put(img,F[7],z)
    return img

# ---- the jar: amber at full is y 1106-1143 inside the glass (x 468-562); empty above `level` (0..1)
JAR=(468,1104,562,1145)
def jar(img,level):
    x0,y0,x1,y1=JAR; top=y1-(y1-y0)*level; out=img.copy()
    glass=PLATE[1070:1096,x0+20:x1-20].mean((0,1))                          # the clear dome's colour
    L_=img.mean(2); det=(L_-cv2.GaussianBlur(L_,(0,0),6))[...,None]
    for y in range(y0-2,y1+1):
        if y<top:                                                           # empty: clear glass, keeping the jar's own shading
            out[y,x0:x1]=glass+0.5*det[y,x0:x1]+np.clip((img[y,x0:x1].mean(1,keepdims=True)-150)*0.4,0,60)
        elif level<1:                                                       # amber: the whole column squeezed under the surface
            sy=y0+(y-top)*(y1-y0)/max(1e-3,(y1-top)); out[y,x0:x1]=img[int(min(y1,sy)),x0:x1]
    e=rect(x0+2,y0-2,x1-2,y1,2)[...,None]; out=img*(1-e)+out*e
    if 0.02<level<0.98:                                                     # the meniscus: one bright line
        l=np.exp(-((yy-top)/1.2)**2)*rect(x0+4,y0,x1-4,y1,1)*0.5; out=out*(1-l[...,None])+np.array([255,214,120],np.float32)*l[...,None]
    return out

# ---- title on the dark velvet of the lap: nothing in the film moves there
def title_layer(lines=("HOLD THE","FORT"),x=100,y=1468,size=74,lead=1.02):
    ink=Image.new("L",(W,H),0); d=ImageDraw.Draw(ink); f=PT.font(size,"Black")
    for i,t in enumerate(lines): PT.tracked(d,(x,y+i*size*lead),t,f,255,0.06)
    I=np.asarray(ink,np.float32)/255
    r=np.random.default_rng(21); low=cv2.GaussianBlur(r.uniform(0,1,(H,W)).astype(np.float32),(0,0),9); low=(low-low.min())/(low.max()-low.min())
    col=np.array([232,196,124],np.float32)[None,None,:]*(0.92+0.14*low[...,None])
    sh=cv2.GaussianBlur(np.roll(np.roll(I,4,0),4,1),(0,0),1.6)
    hi=cv2.GaussianBlur(np.roll(np.roll(I,-1,0),-1,1),(0,0),0.6)
    ys,xs=np.where(I>0.1); box=np.zeros((H,W),np.float32); box[ys.min()-26:ys.max()+30,xs.min()-30:xs.max()+34]=1
    return I,col,sh,hi,cv2.GaussianBlur(box,(0,0),30)*0.45,(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max()))
TI,TC,TS,THI,TD,TBOX=title_layer()
PBOX=(198,1006,340,1033)                    # proposal: a brass plate on the wooden beam under the left bellows
def finish(img):
    img=PT.maker_plate(img,box=PBOX,text="PROMPTANATOMY.APP",size=9.0)
    o=img*(1-TD[...,None])
    o=o*(1-0.9*TS[...,None])+np.array([20,10,6],np.float32)*0.9*TS[...,None]
    o=o*(1-0.5*THI[...,None])+np.array([250,234,192],np.float32)*0.5*THI[...,None]
    a=cv2.GaussianBlur(TI,(0,0),0.5)[...,None]
    return np.clip(o*(1-a)+TC*a,0,255)

# ======================================================================================== motion parts
# ---- spider sprites: four walking poses (finger_6/4/5/3) and the hanging one (hangS_2), all from edits of the same
# picture, cut where they are darker than the plate, scaled 0.7 (leg span about 110 px)
SPS=0.7
def _sprite(name,z,tone=None,top_cap=False):
    R=np.load(f'build/{name}_reg.npy'); d=(PLATE.mean(2)-R.mean(2))
    m=np.clip((d-18)/20,0,1)*z
    if top_cap:                                                     # nothing higher than a little above the body
        body=cv2.morphologyEx(((d>60)&(z>0.5)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); m=m*(yy>np.where(body.any(1))[0].min()-14)
    n,lab,st,_=cv2.connectedComponentsWithStats((m>0.35).astype(np.uint8),8); keep=lab==1+st[1:,4].argmax()
    keep=cv2.dilate(keep.astype(np.uint8),np.ones((5,5),np.uint8))>0; m=cv2.GaussianBlur(m*keep,(0,0),0.7)
    ys,xs=np.where(m>0.05); x0,y0,x1,y1=xs.min()-3,ys.min()-3,xs.max()+4,ys.max()+4
    rgb=R[y0:y1,x0:x1]*(tone if tone is not None else 1); a=m[y0:y1,x0:x1]
    rows=np.where(a.max(1)>0.3)[0]; bot=rows.max(); cols=np.where(a[max(0,bot-6):bot+1].max(0)>0.3)[0]
    foot=((cols.min()+cols.max())/2.0,float(bot))                  # mid-point of the lowest feet
    top=np.where(a.max(1)>0.3)[0].min(); topx=float(np.average(np.arange(a.shape[1]),weights=a[top:top+4].sum(0)+1e-6))
    return dict(rgb=rgb,a=a,foot=foot,top=(topx,float(top)),org=(x0,y0))
_zw=zone([(838,1030),(1000,1030),(1000,1157),(736,1157)],1)   # above the finger: below it the edits redrew the finger's edge
WALK={i:_sprite(f'finger_{i}',_zw,top_cap=True) for i in (6,4,5)}
_c6=WALK[6]['rgb'][WALK[6]['a']>0.6].mean(0)
_zh=rect(830,930,1010,1145,1)
_h=_sprite('hangS_2',_zh); _ch=_h['rgb'][_h['a']>0.6].mean(0); _h['rgb']=_h['rgb']*(_c6/_ch); HANG=_h   # toned to the walker
_l=_sprite('land_1',rect(820,940,1010,1162,1)); _cl=_l['rgb'][_l['a']>0.6].mean(0); _l['rgb']=_l['rgb']*(_c6/_cl); LAND=_l
def attach(S,x,y,deg=0.0,scale=SPS):
    """Where the silk meets the spider (its topmost point), once drawn with its feet at (x,y)."""
    ax,ay=S['foot']; A=cv2.getRotationMatrix2D((ax,ay),deg,scale); A[:,2]+=(x-ax,y-ay)
    tx,ty=S['top']; return A[0,0]*tx+A[0,1]*ty+A[0,2], A[1,0]*tx+A[1,1]*ty+A[1,2]
def shadow(img,x,y,alpha):
    if alpha<=0: return img
    a=np.exp(-(((xx-x)/34)**2+((yy-y-2)/5)**2))*0.32*alpha*(yy>y-2)
    return img*(1-a[...,None])+img*0.55*a[...,None]
def sprite(img,S,x,y,anchor='foot',deg=0.0,scale=SPS,alpha=1.0,squash=0.0):
    ax,ay=S[anchor]; A=cv2.getRotationMatrix2D((ax,ay),deg,scale); A[:,2]+=(x-ax,y-ay)
    if squash:                                                           # the body sinks toward the feet, which stay put
        k=1-squash; A=np.vstack([A,[0,0,1]]); Sq=np.float32([[1,0,0],[0,k,y*(1-k)],[0,0,1]]); A=(Sq@A)[:2]
    r=cv2.warpAffine(S['rgb'],A,(W,H),flags=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC)
    a=cv2.warpAffine(S['a'],A,(W,H),flags=cv2.INTER_LINEAR)*alpha
    return img*(1-a[...,None])+r*a[...,None]
FOOT_Y=lambda x: 1151+(x-905)*(-0.04)          # the finger's top under the feet (frame 1: 1151 at the tip)
def silk(img,x,y0,y1,alpha):
    if alpha<=0 or y1<=y0: return img
    m=np.exp(-((xx-x)/0.7)**2)*((yy>=y0)&(yy<=y1))*0.55*alpha
    return img*(1-m[...,None])+np.array([236,232,222],np.float32)*m[...,None]

# ---- the bell: cut out, the hole behind it inpainted, swung about its crown; the hammer ball nudged in
BELL_P=(485,626)
_bm=np.zeros((H,W),np.uint8); cv2.fillPoly(_bm,[np.array([(470,620),(500,620),(506,650),(530,668),(546,724),(552,738),(420,738),(426,724),(440,668),(464,650)],np.int32)],1)
BELL_M=cv2.GaussianBlur(_bm.astype(np.float32),(0,0),1.2)
_hm0=np.zeros((H,W),np.uint8); cv2.ellipse(_hm0,(451,669),(17,15),0,0,360,1,-1)
_bg=cv2.inpaint(PLATE.clip(0,255).astype(np.uint8),cv2.dilate(_bm|_hm0,np.ones((9,9),np.uint8)),7,cv2.INPAINT_TELEA).astype(np.float32)
BELL_BG=_bg
BELL_SRC=put(PLATE,_bg,cv2.GaussianBlur(cv2.dilate(_hm0,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1.5))   # the bell without the ball
_hm=np.zeros((H,W),np.uint8); cv2.ellipse(_hm,(451,669),(15,13),0,0,360,1,-1); HAM_M=cv2.GaussianBlur(_hm.astype(np.float32),(0,0),1)
def bell(img,deg,ham):
    img=put(img,BELL_BG,cv2.GaussianBlur(cv2.dilate(_bm|_hm0,np.ones((9,9),np.uint8)).astype(np.float32),(0,0),2))   # the bell and the ball lifted off
    A=cv2.getRotationMatrix2D(BELL_P,deg,1.0)
    b=cv2.warpAffine(BELL_SRC,A,(W,H),flags=cv2.INTER_CUBIC); m=cv2.warpAffine(BELL_M,A,(W,H))
    img=put(img,b,m)
    A=np.float32([[1,0,6*ham],[0,1,-3*ham]])       # the hammer ball, always redrawn: swung in toward the lip on a hit
    img=put(img,cv2.warpAffine(PLATE,A,(W,H)),cv2.warpAffine(HAM_M,A,(W,H)))
    return img

# ---- bellows: the leather squeezed toward its apex; the opened gap is the dark cavity behind
_bl=np.zeros((H,W),np.uint8); cv2.fillPoly(_bl,[np.array([(212,905),(300,815),(318,830),(318,985),(300,995)],np.int32)],1)
_br=np.zeros((H,W),np.uint8); cv2.fillPoly(_br,[np.array([(802,905),(712,815),(694,830),(694,985),(712,995)],np.int32)],1)
CAV_IMG=cv2.GaussianBlur(PLATE,(0,0),9)*0.42          # the cavity behind the leather: the frame's own wood, in shadow
def bellows(img,e):
    if e<=0: return img
    s=1-0.24*e; out=img
    for m,(ax,ay) in ((_bl,(212,905)),(_br,(802,905))):
        mx=(ax+(xx-ax)/s).astype(np.float32)
        src=cv2.remap(img,mx,yy,cv2.INTER_LINEAR); inside=cv2.remap(m.astype(np.float32),mx,yy,cv2.INTER_LINEAR)
        z=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)
        layer=src*inside[...,None]+CAV_IMG*(1-inside[...,None])
        out=put(out,layer,z)
    return out

# ---- heart: scaled about its centre, only inside the arch (the pillars stay in front)
HEART_C=(492,872)
ARCH=zone([(428,800),(470,790),(515,790),(566,800),(568,1000),(428,1000)],2)
_red=(PLATE[...,0]-PLATE[...,1]>55)&(PLATE[...,0]>105)&(ARCH>0.5)
_n,_lab,_st,_=cv2.connectedComponentsWithStats(_red.astype(np.uint8),8); _hk=(_lab==1+_st[1:,4].argmax()).astype(np.uint8)
_cn,_=cv2.findContours(cv2.morphologyEx(_hk,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
HEART_M=np.zeros((H,W),np.uint8); cv2.drawContours(HEART_M,_cn,-1,1,-1); HEART_M=cv2.GaussianBlur(HEART_M.astype(np.float32),(0,0),1.5)
def heart(img,s):
    A=cv2.getRotationMatrix2D(HEART_C,0,s); h=cv2.warpAffine(PLATE,A,(W,H),flags=cv2.INTER_CUBIC)
    m=cv2.warpAffine(HEART_M,A,(W,H))*ARCH
    return put(img,h,m)

# ---- guards: three painted poses per guard, switched in one frame: standing (frame 14), lunging (frame 7),
# hiding behind the battlement (hide_2, an edit of frame 14). Each guard has its own zone, so the heart is never swapped.
Z_HIDE=[rect(330,846,452,984,4),rect(446,896,604,1026,4),rect(582,846,710,984,4)]
_H2=np.load('build/hide_2_reg.npy'); _ring=(cv2.GaussianBlur(sum(Z_HIDE),(0,0),10)>0.03)&(sum(Z_HIDE)<0.2)
HIDE=_H2*(PLATE[_ring].mean(0)/_H2[_ring].mean(0))
def guards(img,state):
    for k,p in enumerate(state):
        if p=='lunge': img=put(img,F[7],Z_GUARD[k])
        elif p=='hide': img=put(img,HIDE,Z_HIDE[k])
    return img

# ---- flags: the streaming ones painted in frames 5 and 7
Z_FLAGS=rect(322,680,402,728,3)+rect(596,684,678,728,3)
def flags(img,which): return img if which=='still' else put(img,F[which],Z_FLAGS)

# ---- the horns' blast: soft warm puffs out of both mouths, along each horn's axis
HORNS=[((95,478),(-0.62,-0.78)),((848,480),(0.52,-0.85))]
def puff(img,t):
    if t is None: return img
    out=img
    for (mx,my),(dx,dy) in HORNS:
        for k in range(3):
            tk=t*1.25-0.18*k
            if not 0<tk<1: continue
            r=18+70*tk; L_=190*tk**0.8; cx,cy=mx+dx*L_,my+dy*L_
            u=(xx-cx)*dx+(yy-cy)*dy; v=-(xx-cx)*dy+(yy-cy)*dx                 # along and across the horn's axis
            a=np.exp(-(u**2/(2*(1.9*r)**2)+v**2/(2*(0.6*r)**2)))*0.75*(1-tk)**1.1
            out=out*(1-a[...,None])+np.array([246,232,200],np.float32)*a[...,None]
    return out
