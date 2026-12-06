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
LIMP={3:_edit('limp_3',Z_LIMP)}; GLARE=_edit('glare_3',Z_GLARE)
GESTURE=_edit('gesture',Z_GLARE) if os.path.exists('build/gesture_reg.npy') else None      # the band's second pose (an edit of glare_3)
# the hanging part of limp_3, cut by its colour (redder than the chin, the rim and the wall), to swing about the
# rim; behind it, frame 1's chin, rim and wall
_hp=zone([(628,972),(700,972),(790,1030),(850,1110),(858,1180),(800,1200),(730,1180),(660,1110),(628,1050)],2)
_red=np.clip((LIMP[3][...,0]-LIMP[3][...,1]-52)/14,0,1)*(_hp>0.5)
_m=cv2.morphologyEx((_red>0.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); _n,_lab,_st,_=cv2.connectedComponentsWithStats(_m)
_m=(_lab==1+_st[1:,4].argmax()).astype(np.uint8)
_cn,_=cv2.findContours(_m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); _m=np.zeros_like(_m); cv2.drawContours(_m,_cn,-1,1,-1)   # the highlights are not red: fill the holes
_m=cv2.morphologyEx(_m,cv2.MORPH_CLOSE,np.ones((21,21),np.uint8))
HANG=cv2.GaussianBlur(_m.astype(np.float32),(0,0),1.5)
HANG_BG=cv2.GaussianBlur(cv2.dilate(_m,np.ones((9,9),np.uint8)).astype(np.float32),(0,0),2.5)
_d=np.hypot(xx-665.0,yy-1010.0); HANG_W=np.clip((_d-25)/150,0,1); HANG_W=HANG_W*HANG_W*(3-2*HANG_W)
def limp_tongue(img,deg):
    """the limp tongue over frame `img`, its hanging part bent about the rim by `deg` (more toward the tip)."""
    base=put(img,LIMP[3],Z_LIMP)
    if abs(deg)<0.05: return base
    hx,hy=665.0,1010.0; r=np.radians(-deg)*HANG_W; dx,dy=xx-hx,yy-hy
    mx=(hx+dx*np.cos(r)-dy*np.sin(r)).astype(np.float32); my=(hy+dx*np.sin(r)+dy*np.cos(r)).astype(np.float32)
    a=cv2.remap(HANG,mx,my,cv2.INTER_LINEAR)[...,None]; t=cv2.remap(base,mx,my,cv2.INTER_LINEAR)
    b=(HANG_BG*np.clip(HANG_W*5,0,1))[...,None]; under=base*(1-b)+img*b   # the hanging part taken away (not at the hinge, where it does not move): frame 1 behind it
    return under*(1-a)+t*a
def drop(img,x,y,r,alpha):
    d=np.sqrt(((xx-x)/r)**2+((yy-y)/(r*1.3))**2); a=np.clip(1.4-d,0,1)[...,None]*alpha
    img=img*(1-0.8*a)+np.array([226,214,205],np.float32)*0.8*a
    h=np.exp(-(((xx-x+r*0.35)/(r*0.4))**2+((yy-y+r*0.5)/(r*0.4))**2))[...,None]*alpha
    return img*(1-0.8*h)+255*0.8*h
# the band in two halves, so the players can react one after the other: the viol player with his bow (which
# reaches under the lute player in the gesture), and the lute player
Z_VIOL=np.minimum(Z_GLARE,zone([(60,680),(292,680),(292,862),(440,886),(440,1000),(60,1000)],4))
Z_LUTE=np.clip(Z_GLARE-Z_VIOL,0,1)
def air(img,x0,y0,x1,y1,alpha):
    m=np.zeros((H,W),np.uint8); cv2.line(m,(int(x0*16),int(y0*16)),(int(x1*16),int(y1*16)),255,3,cv2.LINE_AA,4)
    a=(cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.6)*alpha)[...,None]
    return img*(1-a)+np.array([244,240,226],np.float32)*a
# the singer's eye: three edits (src/reg_feat.py: they came back re-cropped); the wince takes the brow as well
Z_WINCE=zone([(652,292),(805,292),(836,400),(806,486),(672,486),(642,400)],8)
Z_EYE  =zone([(657,345),(790,345),(802,452),(672,457)],6)
EYES={1:(_edit('eye_wince',Z_WINCE),Z_WINCE),2:(_edit('eye_down',Z_EYE),Z_EYE),3:(_edit('eye_side',Z_EYE),Z_EYE)}
# the two strings in the larynx (y 1143 and 1164, x 407-522): bowed up and down by a few px
_sx=np.clip(np.sin(np.pi*(xx-405)/(524-405)),0,None)*((xx>405)&(xx<524))
S_DY=_sx*(np.exp(-((yy-1143)/9.0)**2)-np.exp(-((yy-1164)/9.0)**2))
def strings(img,a,amp=3.2):
    if abs(a)<1e-3: return img
    return cv2.remap(img,xx,(yy-amp*a*S_DY).astype(np.float32),cv2.INTER_LINEAR)
# a note: an eighth note in dark ink, its head at (x, y); broken: the stem and flag come away
def note(img,x,y,alpha,tilt,broken=0,k=1.25):
    k=float(k)
    S=4; m=np.zeros((H,W),np.uint8); c,s_=np.cos(np.radians(tilt)),np.sin(np.radians(tilt))
    def P_(dx,dy,ox=0.0,oy=0.0): return (int((x+ox+k*(dx*c-dy*s_))*2**S),int((y+oy+k*(dx*s_+dy*c))*2**S))
    cv2.ellipse(m,P_(0,0),(int(9.5*k*2**S),int(6.6*k*2**S)),tilt-22,0,360,255,-1,cv2.LINE_AA,S)
    ox,oy=((14.0,-10.0) if broken else (0.0,0.0))
    cv2.line(m,P_(8,-2,ox,oy),P_(8,-36,ox,oy),255,max(2,int(2.6*k)),cv2.LINE_AA,S)
    cv2.fillPoly(m,[np.array([P_(8,-36,ox,oy),P_(22,-24,ox,oy),P_(20,-14,ox,oy),P_(17,-24,ox,oy),P_(8,-28,ox,oy)],np.int32)],255,cv2.LINE_AA,S)
    a=(m.astype(np.float32)/255*alpha)[...,None]
    glow=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),4)[...,None]*0.25*alpha       # a pale halo so it reads on the dark mouth and the wall
    img=img+(255-img)*glow*0.5
    return img*(1-a)+np.array([26,16,10],np.float32)*a

# ---- the bellows: the two pleated sides pressed in toward the box, the rim and the wall left alone
BOX_L,BOX_R=362.0,562.0; RIM_L,RIM_R=58.0,800.0; BRD_L,BRD_R=118.0,738.0; BY0,BY1=1262.0,1688.0; SQUEEZE=36.0
def _tent(x,a,b,c): return np.clip(np.minimum((x-a)/(b-a),(c-x)/(c-b)),0,1)
_sy=np.clip(np.minimum((yy-BY0)/90,(BY1-yy)/60),0,1); _sy=_sy*_sy*(3-2*_sy)
B_DX=(_tent(xx,RIM_L,BRD_L,BOX_L)-_tent(xx,BOX_R,BRD_R,RIM_R))*_sy       # +1: pushed right (left side), -1: left
PIPE=5.0                                    # the box and its pipe lift a little as the sides press in
B_DY=_tent(xx,350.0,460.0,575.0)**0.5*np.clip(np.minimum((yy-1215)/60,(1668-yy)/40),0,1)
def bellows(img,e):
    """e in 0..1: 0 as painted (full), 1 squeezed."""
    if e<=1e-3: return img
    return cv2.remap(img,(xx-SQUEEZE*e*B_DX).astype(np.float32),(yy+PIPE*e*B_DY).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)

# ---- the baton in the air: a tapered ivory stick, its middle at (x, y), the tip toward `deg`
STICK=128.0
def stick(img,x,y,deg,alpha=1.0):
    u=np.array([np.cos(np.radians(deg)),-np.sin(np.radians(deg))]); n=np.array([-u[1],u[0]])
    base=np.array([x,y])-STICK*u; tip=np.array([x,y])+STICK*u
    S=8; poly=np.array([base+n*5.2,tip+n*1.4,tip-n*1.4,base-n*5.2])
    m=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(m,(poly*2**S).astype(np.int32),255,cv2.LINE_AA,S)
    a=(m.astype(np.float32)/255*alpha)[...,None]
    side=np.clip(((xx-x)*n[0]+(yy-y)*n[1])/5.0,-1,1)[...,None]              # across the stick: lit on one side
    col=np.array([222,186,136],np.float32)*(0.98-0.10*side)       # the painted baton, measured: 214,178,128 on average, 9 px at the grip to 3.5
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
