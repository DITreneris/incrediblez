"""SLIP OF THE TONGUE: the plate (frame 1), zones taken from the other source frames and from two Gemini edits,
the bellows' own squeeze, the baton as a drawn stick, the title and the maker's plate. Master pixels 1080x1920.

The 16 sources are one picture with local warps (measured: still areas differ by 0.0-0.1), so a zone from another
frame drops straight in. Their breathing warps the whole neck, the collar and the wall, and smears the left edge;
the bellows here are squeezed in code instead, inside the cavity only."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(os.path.dirname(HERE))
import plate_title_lib as PT
F={i: np.asarray(Image.open(f'sources/tongue_{i:02d}.png').convert('RGB')).astype(np.float32) for i in range(1,17)}
P=F[1]; H,W=P.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)

def zone(poly,feather=6):
    m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.array(poly,np.int32)],1); return cv2.GaussianBlur(m,(0,0),feather)
def rect(x0,y0,x1,y1,f=6): return zone([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],f)
Z_MOUTH=rect(566,618,1004,1008,5)          # baton, the tongue's curl, the lips
Z_BAND =rect(72,692,560,1000,5)            # the two players and the tongue under them
Z_OP   =rect(104,184,656,588,5)            # the operator and his lever
def put(img,src,z):
    a=z[...,None]; return img*(1-a)+src*a

# ---- two Gemini edits of frame 1, registered (src/reg_edits.py), toned to the ring round their zone
def _edit(name,z):
    E=np.load(f'build/{name}_reg.npy'); ring=(cv2.GaussianBlur(z,(0,0),10)>0.03)&(z<0.2)
    return E*(P[ring].mean(0)/E[ring].mean(0))
Z_LIMP =zone([(572,640),(1000,640),(1000,1010),(905,1262),(690,1262),(600,1090),(430,1075),(430,905),(572,880)],7)
Z_GLARE=zone([(76,696),(604,696),(604,872),(470,905),(330,992),(76,992)],6)
LIMP=_edit('limp_3',Z_LIMP); GLARE=_edit('glare_3',Z_GLARE)

# ---- the bellows: the two pleated sides pressed in toward the box, the rim and the wall left alone
BOX_L,BOX_R=362.0,562.0; RIM_L,RIM_R=58.0,800.0; BRD_L,BRD_R=118.0,738.0; BY0,BY1=1262.0,1688.0; SQUEEZE=26.0
def _tent(x,a,b,c): return np.clip(np.minimum((x-a)/(b-a),(c-x)/(c-b)),0,1)
_sy=np.clip(np.minimum((yy-BY0)/90,(BY1-yy)/60),0,1); _sy=_sy*_sy*(3-2*_sy)
B_DX=(_tent(xx,RIM_L,BRD_L,BOX_L)-_tent(xx,BOX_R,BRD_R,RIM_R))*_sy       # +1: pushed right (left side), -1: left
def bellows(img,e):
    """e in 0..1: 0 as painted (full), 1 squeezed."""
    if e<=1e-3: return img
    return cv2.remap(img,(xx-SQUEEZE*e*B_DX).astype(np.float32),yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)

# ---- the baton in the air: a tapered ivory stick, its middle at (x, y), the tip toward `deg`
STICK=128.0
def stick(img,x,y,deg,alpha=1.0):
    u=np.array([np.cos(np.radians(deg)),-np.sin(np.radians(deg))]); n=np.array([-u[1],u[0]])
    base=np.array([x,y])-STICK*u; tip=np.array([x,y])+STICK*u
    S=8; poly=np.array([base+n*5.2,tip+n*1.4,tip-n*1.4,base-n*5.2])
    m=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(m,(poly*2**S).astype(np.int32),255,cv2.LINE_AA,S)
    a=(m.astype(np.float32)/255*alpha)[...,None]
    side=np.clip(((xx-x)*n[0]+(yy-y)*n[1])/5.0,-1,1)[...,None]              # across the stick: lit on one side
    col=np.array([232,212,168],np.float32)*(0.86-0.16*side)
    sh=cv2.GaussianBlur(np.roll(np.roll(m,5,0),4,1).astype(np.float32)/255,(0,0),3)[...,None]*0.28*alpha
    img=img*(1-sh)
    return img*(1-a)+col*a

# ---- title: SLIP / OF THE / TONGUE on the wall right of the neck, clear of the rim and of the limp tongue
def title_layer(lines=("SLIP","OF THE","TONGUE"),x=814,y=1270,size=50,lead=1.1):
    ink=Image.new("L",(W,H),0); d=ImageDraw.Draw(ink); f=PT.font(size,"Black")
    for i,t in enumerate(lines): PT.tracked(d,(x,y+i*size*lead),t,f,255,0.05)
    I=np.asarray(ink,np.float32)/255
    r=np.random.default_rng(21); low=cv2.GaussianBlur(r.uniform(0,1,(H,W)).astype(np.float32),(0,0),9); low=(low-low.min())/(low.max()-low.min())
    col=np.array([226,190,122],np.float32)[None,None,:]*(0.92+0.14*low[...,None])
    sh=cv2.GaussianBlur(np.roll(np.roll(I,3,0),3,1),(0,0),1.4)
    hi=cv2.GaussianBlur(np.roll(np.roll(I,-1,0),-1,1),(0,0),0.6)
    ys,xs=np.where(I>0.1); box=np.zeros((H,W),np.float32); box[ys.min()-30:ys.max()+32,xs.min()-34:]=1
    return I,col,sh,hi,cv2.GaussianBlur(box,(0,0),34)*0.5,(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max()))
TI,TC,TS,THI,TD,TBOX=title_layer()
PBOX=(384,1492,542,1528)                    # the maker's plate on the front of the bellows' box
def finish(img):
    img=PT.maker_plate(img,box=PBOX,text="PROMPTANATOMY.APP")
    o=img*(1-TD[...,None])
    o=o*(1-0.9*TS[...,None])+np.array([20,14,6],np.float32)*0.9*TS[...,None]
    o=o*(1-0.5*THI[...,None])+np.array([248,232,190],np.float32)*0.5*THI[...,None]
    a=cv2.GaussianBlur(TI,(0,0),0.5)[...,None]
    return np.clip(o*(1-a)+TC*a,0,255)
