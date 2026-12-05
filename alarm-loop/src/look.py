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
FACES={'right':(_edit('eyes_right_2',Z_EYES),Z_EYES),'up':(_edit('eyes_up_1',Z_EYES),Z_EYES),'relief':(_edit('relief_1',Z_FACE),Z_FACE)}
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
         zone([(452,958),(552,906),(600,906),(600,1032),(452,1032)],4),        # centre, below the heart, spear up-right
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
