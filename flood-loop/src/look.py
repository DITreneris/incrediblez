"""WATERWORKS: the plate (registered frame 14), zones cut from other frames by their difference to it, the sniff,
the title. Master pixels 1080x1920."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(os.path.dirname(HERE))
import plate_title_lib as PT
R={i: np.asarray(Image.open(f'build/reg/r{i:02d}.png')).astype(np.float32) for i in range(1,17)}
P=R[14]; H,W=P.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)

def zone(poly,feather=6):
    m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.array(poly,np.int32)],1); return cv2.GaussianBlur(m,(0,0),feather)
# zones (from the per-zone sheets): shutters+eyes, the water's path down the face, the basin, the float lever, the tube
Z_EYES =zone([(340,600),(770,600),(770,720),(340,720)],5)
Z_FALL =zone([(330,690),(470,690),(470,1150),(330,1150)],8)+zone([(600,690),(760,690),(760,1150),(600,1150)],8)
Z_BASIN=zone([(160,1110),(860,1110),(860,1290),(160,1290)],8)
Z_LEVER=zone([(450,150),(860,150),(860,380),(450,380)],6)
Z_TUBE =zone([(890,560),(950,560),(950,1110),(890,1110)],3)
Z_MAN  =zone([(50,880),(320,880),(320,1220),(50,1220)],6)

def from_frame(img,k,z,thr=10.0,soft=10.0):
    """frame k's pixels inside zone z where it differs from the plate (brightness matched first)."""
    F=R[k]; g=P[z>0.5].mean(0)/F[z>0.5].mean(0); F=F*g
    d=cv2.GaussianBlur(np.abs(F-P).mean(2),(0,0),2.0)
    a=np.clip((d-thr)/soft,0,1)*z
    return img*(1-a[...,None])+F*a[...,None]

# the sniff (Gemini sniff_2, registered onto frame 14): nose, nostrils, upper lip and moustache only
SN=np.load('build/sniff_2_reg.npy')
Z_SNIFF=zone([(470,770),(610,770),(660,850),(690,905),(600,925),(480,925),(390,905),(420,850)],7)
_ring=(cv2.GaussianBlur(Z_SNIFF,(0,0),14)>0.05)&(Z_SNIFF<0.15)
SN=SN*(P[_ring].mean(0)/SN[_ring].mean(0))
def sniff(img,k):
    if k<=0: return img
    a=(Z_SNIFF*k)[...,None]; return img*(1-a)+SN*a

# ---------------- title: WATERWORKS, two lines on the dark wall left of the dome (a candidate: the grill decides)
def title_layer(lines=("WATER","WORKS"),x=10,y=282,size=47,lead=1.06):
    ink=Image.new("L",(W,H),0); d=ImageDraw.Draw(ink); f=PT.font(size,"Black")
    for i,t in enumerate(lines): PT.tracked(d,(x,y+i*size*lead),t,f,255,0.06)
    I=np.asarray(ink,np.float32)/255
    r=np.random.default_rng(21); low=cv2.GaussianBlur(r.uniform(0,1,(H,W)).astype(np.float32),(0,0),9); low=(low-low.min())/(low.max()-low.min())
    col=np.array([214,176,112],np.float32)[None,None,:]*(0.92+0.14*low[...,None])
    sh=cv2.GaussianBlur(np.roll(np.roll(I,3,0),3,1),(0,0),1.4)
    hi=cv2.GaussianBlur(np.roll(np.roll(I,-1,0),-1,1),(0,0),0.6)
    ys,xs=np.where(I>0.1); box=np.zeros((H,W),np.float32); box[ys.min()-16:ys.max()+18,max(xs.min()-24,0):xs.max()+4]=1
    return I,col,sh,hi,cv2.GaussianBlur(box,(0,0),20)*0.35,(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max()))
TI,TC,TS,THI,TD,TBOX=title_layer()
PBOX=(411,542,611,565)            # the maker's plate on the dome's copper ring, between the pipe brackets
def finish(img):
    img=PT.maker_plate(img,box=PBOX,text="PROMPTANATOMY.APP")
    o=img*(1-TD[...,None])
    o=o*(1-0.9*TS[...,None])+np.array([22,10,6],np.float32)*0.9*TS[...,None]
    o=o*(1-0.5*THI[...,None])+np.array([244,226,186],np.float32)*0.5*THI[...,None]
    a=cv2.GaussianBlur(TI,(0,0),0.5)[...,None]
    return np.clip(o*(1-a)+TC*a,0,255)
