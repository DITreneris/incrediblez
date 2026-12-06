import cv2,numpy as np
SLOPE=-0.165; Y0=1016.0                 # wheel contact line: y = SLOPE*x + Y0 (middle of the plank's top surface)
ANG=float(np.degrees(np.arctan(-SLOPE)))  # 9.4 deg, right side up
def belt_y(x): return SLOPE*x+Y0
PROPS={}
def load(n):
    if n in PROPS: return PROPS[n]
    r=cv2.imread(f'assets/prop_{n}.png',-1).astype(np.float32); a=r[...,3]>128
    ys,xs=np.where(a); bot=ys.max()
    # wheel contact: lowest alpha in the left and right thirds of the cart
    w=xs.max()-xs.min(); L=xs.min()+w//3; R=xs.max()-w//3
    yl=ys[xs<L].max(); yr=ys[xs>R].max()
    px=(xs.min()+xs.max())/2; py=(yl+yr)/2
    PROPS[n]=(r,px,py,w); return PROPS[n]
def place(img,n,x,rock=0.0,lift=0.0,shadow=True):
    """put prop n with its wheel-contact centre on the belt at belt x; rock = extra degrees"""
    r,px,py,w=load(n); y=belt_y(x)-lift
    pad=80; R=cv2.copyMakeBorder(r,pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=0)
    M=cv2.getRotationMatrix2D((px+pad,py+pad),ANG+rock,1.0)
    M[0,2]+=x-(px+pad); M[1,2]+=y-(py+pad)
    H,W=img.shape[:2]
    out=cv2.warpAffine(R,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=0)
    a=out[...,3:]/255.
    if shadow:   # contact shadow: a dark soft streak along the belt under the cart, strongest at the wheels
        s=np.zeros((H,W),np.float32)
        for t in (-0.36,0.36):
            cx=x+t*w*np.cos(np.radians(ANG)); cy=belt_y(cx)+1
            cv2.ellipse(s,(int(cx),int(cy)),(9,3),-ANG,0,360,1.0,-1,cv2.LINE_AA)
        x0=x-0.45*w; x1=x+0.45*w
        cv2.line(s,(int(x0),int(belt_y(x0)+1)),(int(x1),int(belt_y(x1)+1)),0.55,4,cv2.LINE_AA)
        s=cv2.GaussianBlur(s,(0,0),2.2)*(1-a[...,0])*(1-lift/30 if lift<30 else 0)
        img[:]=img*(1-0.55*s[...,None])
    img[:]=img*(1-a)+out[...,:3]*a
    return img
def wisp(img,x0,y0,x1,y1,color,t=0.0,width=5,alpha=0.55,curl=10,seed=0):
    """a soft curling ribbon of scent from (x0,y0) to (x1,y1); t shifts the curl along it"""
    H,W=img.shape[:2]; lay=np.zeros((H,W),np.float32)
    n=60; s=np.linspace(0,1,n); rng=np.random.default_rng(seed)
    xs=x0+(x1-x0)*s; ys=y0+(y1-y0)*s - 30*np.sin(np.pi*s)
    nx,ny=-(y1-y0),(x1-x0); L=np.hypot(nx,ny); nx/=L; ny/=L
    off=curl*np.sin(2*np.pi*(1.6*s-t))*np.sin(np.pi*s)
    xs+=nx*off; ys+=ny*off
    for i in range(n-1):
        a=alpha*min(1,s[i]/0.12)*(1-s[i])**0.8
        cv2.line(lay,(int(xs[i]*4),int(ys[i]*4)),(int(xs[i+1]*4),int(ys[i+1]*4)),float(a),max(1,int(width*(0.7+0.9*s[i]))),cv2.LINE_AA,shift=2)
    lay=cv2.GaussianBlur(lay,(0,0),2.0)[...,None]
    img[:]=img*(1-lay)+np.float32(color)*lay
    return img
