"""ECHO CHAMBER rig, master space 1449x2576. pose(theta, clap, press, pan) -> RGB float image."""
import os
import numpy as np, cv2
Z=np.load(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "stageA.npz"))
PL=Z['plate'].astype(np.float32); M=Z['master'].astype(np.float32); PR=Z['pressed'].astype(np.float32)
BA=Z['bell_a'].astype(np.float32)/255; CA=Z['clap_a'].astype(np.float32)/255; SA=Z['static_a'].astype(np.float32)/255; LA=Z['link_a'].astype(np.float32)/255
H,W=PL.shape[:2]
KNOT_PAN=np.array((1003,1462.)); PUL=np.array((1213,722.)); PUL_R=46.0; KNOT_LEV=np.array((1208,1832.)); AXLE=(690,1842); HUB=(925,1856); CLAP_PIV=(684,2050)
def rot(img,c,deg,inter=cv2.INTER_CUBIC):
    Mx=cv2.getRotationMatrix2D(c,deg,1.0); return cv2.warpAffine(img,Mx,(W,H),flags=inter,borderMode=cv2.BORDER_CONSTANT)
def over(b,col,a): return b*(1-a[...,None])+col*a[...,None]
LEV=np.zeros((H,W),np.float32); LEV[1790:1905,905:1245]=1; LEV*=BA; BODY=BA*(1-LEV)
def rope(img,pts,w=13):
    pts=np.array(pts,np.float32); lay=np.zeros((H,W),np.float32); col=np.zeros_like(img)
    ip=[pts.astype(np.int32)]
    cv2.polylines(lay,ip,False,1.0,w,cv2.LINE_AA); cv2.polylines(col,ip,False,(214,186,140),w,cv2.LINE_AA)
    for i in range(len(pts)-1):
        p0,p1=pts[i],pts[i+1]; v=p1-p0; L=float(np.hypot(*v))
        if L<1: continue
        u=v/L; n=np.array([-u[1],u[0]])
        cv2.line(col,tuple((p0+n*w*0.28).astype(int)),tuple((p1+n*w*0.28).astype(int)),(150,120,84),3,cv2.LINE_AA)
        for t in np.arange(0,L,w*0.75):
            c=p0+u*t; a=c-n*w*0.45-u*w*0.3; b=c+n*w*0.45+u*w*0.3
            cv2.line(col,tuple(a.astype(int)),tuple(b.astype(int)),(140,108,74),2,cv2.LINE_AA)
    lay=cv2.GaussianBlur(lay,(0,0),0.9); col=cv2.GaussianBlur(col,(0,0),0.8)
    sh=cv2.GaussianBlur(np.roll(np.roll(lay,6,0),5,1),(0,0),4)
    img=img*(1-0.4*sh[...,None]); return over(img,col,lay)
def lever_knot(theta):
    a=np.deg2rad(-theta); c,s=np.cos(a),np.sin(a); v=KNOT_LEV-np.array(HUB,float)
    return np.array(HUB,float)+np.array([c*v[0]-s*v[1],s*v[0]+c*v[1]])
def pose(theta=0.0, clap=0.0, press=0.0, pan=0.0):
    img=PL.copy()
    # pressed linkage: a cross-fade between two held drawings only inside the linkage
    if press>0: img=over(img,PR,LA*press)
    # bell body and clapper behind the yoke, then the yoke, then the lever
    sh=rot(BA,AXLE,theta,cv2.INTER_LINEAR); sh=cv2.GaussianBlur(np.roll(np.roll(sh,22,0),16,1),(0,0),14)
    img*= (1-0.35*sh[...,None])                                           # the bell's shadow on the back wall
    cl=rot(M,AXLE,theta); cla=rot(CA,AXLE,theta,cv2.INTER_LINEAR)
    cpiv=np.array(cv2.transform(np.array([[CLAP_PIV]],np.float32),cv2.getRotationMatrix2D(AXLE,theta,1.0))[0,0])
    img=over(img,rot(cl,tuple(cpiv),clap),rot(cla,tuple(cpiv),clap,cv2.INTER_LINEAR))
    img=over(img,rot(M,AXLE,theta),rot(BODY,AXLE,theta,cv2.INTER_LINEAR))
    img=over(img,M,SA)
    img=over(img,rot(M,HUB,theta),rot(LEV,HUB,theta,cv2.INTER_LINEAR))
    # rope: pan knot -> over the pulley -> down to the lever knot
    kl=lever_knot(theta); kp=KNOT_PAN
    arc=[PUL+PUL_R*np.array([np.cos(a),np.sin(a)]) for a in np.linspace(np.pi*1.05,np.pi*2.0,10)]
    img=rope(img,[kp]+arc[:1]); img=rope(img,arc); img=rope(img,[arc[-1],kl])
    img=over(img,M,(lambda m: (cv2.circle(m,tuple(PUL.astype(int)),20,1,-1),m)[1])(np.zeros((H,W),np.float32)))   # the pulley's hub over the rope
    return img
