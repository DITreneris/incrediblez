# v04: the arm works. Small disc + pin turn once per loop with the flywheel, the rod rocks, the strap slides up to the shutter bracket.
import numpy as np, cv2, sys, os
from PIL import Image
H,W=1920,1080; N=225
yy,xx=np.mgrid[:H,:W].astype(np.float32)
I1=np.load('data/keys.npz')['01'].astype(np.float32)
WL=np.load('data/wheel_layers.npz'); plateW=WL['plateW'].astype(np.float32); spk0=WL['spkA'].astype(np.float32)/255
HUB=(505.0,1325.0); rW=np.hypot(xx-HUB[0],yy-HUB[1]); aW=np.degrees(np.arctan2(yy-HUB[1],xx-HUB[0]))
P0=np.array([676.0,1312.0]); E0=np.array([779.0,1178.0]); A=np.array([652.0,1312.0]); RP=24.0; DC=np.array([607.0,1300.0]); RD=58
LEN=float(np.hypot(*(E0-P0)))
def rot(img,ang,c=HUB,flag=cv2.INTER_LINEAR):
    return cv2.warpAffine(img,cv2.getRotationMatrix2D((float(c[0]),float(c[1])),-ang,1.0),(W,H),flags=flag)
def circ(c,r,f=1.0):
    return cv2.GaussianBlur((np.hypot(xx-c[0],yy-c[1])<r).astype(np.float32),(0,0),f)
def capsule(a,b,hw,f=1.0):
    m=np.zeros((H,W),np.uint8); cv2.line(m,tuple(int(v) for v in a),tuple(int(v) for v in b),1,int(2*hw)); return cv2.GaussianBlur(m.astype(np.float32),(0,0),f)
# ---------- sprites (IMG_01) ----------
discA=circ(DC,RD)
pinA=np.maximum(circ(P0,23),circ((659,1306),20))
rodA=capsule(P0,E0,12.5)
strapA=np.zeros((H,W),np.float32); strapA[1000:1178,763:792]=1; strapA=cv2.GaussianBlur(strapA,(0,0),1.0)
knA=circ(E0,22)
lum=I1.mean(2); brass=np.clip((lum-42)/18,0,1)
strapA*=brass; knA*=np.maximum(brass,circ(E0,15))
# disc face hidden under the pin: borrow the disc's own upper-right edge
discRGB=I1.copy(); hid=np.maximum(pinA,rodA)>0.05
discRGB[hid]=rot(I1,60,c=(612,1300))[hid]
# ---------- clean plate: everything the linkage used to cover ----------
plate=I1.copy(); inn=rW<189
# behind the wheel: dark wall (borrowed from the clean panel right of the strap, same height) + the pedestal as IMG_01 shows it between the lower spokes
px=800+np.abs(((xx-800)%124)-62); py=np.clip(yy,1100,1419)
wall=cv2.remap(I1,px.astype(np.float32),py.astype(np.float32),cv2.INTER_LINEAR)
wall=cv2.GaussianBlur(wall,(0,0),1.5)+(cv2.GaussianBlur(np.random.RandomState(3).randn(H,W).astype(np.float32),(0,0),1.0)*2.0)[...,None]
ped=cv2.GaussianBlur(((aW>58)&(aW<146)&(rW>50)).astype(np.float32),(0,0),5)[...,None]
inner_bg=wall*(1-ped)+I1*ped
mi=np.clip((189-rW)/2,0,1)[...,None]; plate=plate*(1-mi)+inner_bg*mi
# rim under pin/rod: the rim is a ring, borrow it from 45 deg further round
rimfix=cv2.dilate((np.maximum(pinA,rodA)>0.02).astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)&(rW>=186)&(rW<230)
srcR=rot(I1,45); ref=(rW>=192)&(rW<222)&(aW>6)&(aW<22)
g=I1[ref].mean(0)/(srcR[ref].mean(0)+1e-3)
mR=cv2.GaussianBlur(rimfix.astype(np.float32),(0,0),2)[...,None]; plate=plate*(1-mR)+srcR*g*mR
# wall behind strap, knuckle and the rod outside the rim: borrow the wall beside it
def shift(img,dx,dy): return cv2.warpAffine(img,np.float32([[1,0,-dx],[0,1,-dy]]),(W,H))
mS=cv2.dilate((np.maximum(strapA,knA)>0.02).astype(np.uint8),np.ones((9,9),np.uint8)); mS[:1000]=0
mS=cv2.GaussianBlur(mS.astype(np.float32),(0,0),2)[...,None]; plate=plate*(1-mS)+shift(plate,44,0)*mS
mRo=cv2.dilate((rodA>0.02).astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)&(rW>=228)
mRo=cv2.GaussianBlur(mRo.astype(np.float32),(0,0),2)[...,None]; plate=plate*(1-mRo)+shift(plate,60,28)*mRo
# ---------- spokes: rebuild the one that was hidden behind the disc from the upper spoke ----------
spk=spk0*(rW<191)
sect=lambda a0,a1:((aW>a0)&(aW<a1)&(rW>55)&(rW<187)).astype(np.float32)
up=sect(-140,-65); spk=spk*(1-sect(0,85)); 
spkRGB=I1.copy()
upA=rot(spk0*up,140); upC=rot(I1,140); tgt=cv2.GaussianBlur(sect(2,83),(0,0),2)
spk=np.maximum(spk,upA*tgt); spkRGB=np.where((upA*tgt)[...,None]>0.3,upC,spkRGB)
spk=cv2.morphologyEx(spk,cv2.MORPH_OPEN,np.ones((13,13),np.uint8))*np.clip((191-rW)/2,0,1)
spk=np.maximum(spk,(rW<58).astype(np.float32)); spk=cv2.GaussianBlur(spk,(0,0),1.0)
# ---------- footprint to repaint ----------
foot=np.maximum.reduce([discA,pinA,rodA,strapA,knA]); foot=cv2.dilate((foot>0.02).astype(np.uint8),np.ones((13,13),np.uint8)).astype(np.float32)
foot=np.maximum(cv2.GaussianBlur(foot,(0,0),2),np.clip((190-rW)/2,0,1))[...,None]
q=lambda a: cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA)
wq=q((foot[...,0]<0.02).astype(np.float32))
def low(a):
    n=cv2.GaussianBlur(q(a)*wq[...,None],(0,0),12)/(cv2.GaussianBlur(wq,(0,0),12)[...,None]+1e-4)
    return cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC)
L1=low(I1)
def theta(c): return -np.pi/2+2*np.pi*(c-114)/N       # pin at the top in the middle of the dark hold
def pose(c):
    th=theta(c); P=A+RP*np.array([np.cos(th),np.sin(th)])
    E=np.array([E0[0],P[1]-np.sqrt(LEN**2-(E0[0]-P[0])**2)])
    D=10*np.array([np.cos(th)-1,np.sin(th)])
    return th,P,E,D
def tr(img,dx,dy): return cv2.warpAffine(img,np.float32([[1,0,dx],[0,1,dy]]),(W,H),flags=cv2.INTER_LINEAR)
def over(o,rgb,a): return o*(1-a[...,None])+rgb*a[...,None]
def apply(f,c):
    L=(low(f)+3)/(L1+3)
    th,P,E,D=pose(c)
    o=f*(1-foot)+plate*L*foot
    ang=np.degrees(2*np.pi*c/N)                        # spokes: one turn per loop, clockwise
    o=over(o,rot(spkRGB,-ang)*L,rot(spk,-ang))
    rim=np.clip((rW-187)/2,0,1)*np.clip((229-rW)/2,0,1); o=over(o,plate*L,rim)
    o=over(o,tr(discRGB,D[0],D[1])*L,tr(discA,D[0],D[1]))
    # rod: rigid, pinned at P, other end on the strap line
    da=np.degrees(np.arctan2(E[1]-P[1],E[0]-P[0])-np.arctan2(E0[1]-P0[1],E0[0]-P0[0]))
    M=cv2.getRotationMatrix2D((float(P0[0]),float(P0[1])),-da,1.0); M[:,2]+=P-P0
    o=over(o,cv2.warpAffine(I1,M,(W,H))*L,cv2.warpAffine(rodA,M,(W,H)))
    # strap slides; its top stays hidden behind the bracket (tile the strap upwards)
    dy=E[1]-E0[1]; sy=yy-dy; sy=np.where(sy<1010,sy+((1010-sy)//70+1)*70,sy).astype(np.float32)
    sA=cv2.remap(strapA,xx,sy,cv2.INTER_LINEAR)*(yy>=994)*(yy<E[1])
    o=over(o,cv2.remap(I1,xx,sy,cv2.INTER_LINEAR)*L,sA)
    o=over(o,tr(I1,0,dy)*L,tr(knA,0,dy))
    o=over(o,tr(I1,P[0]-P0[0],P[1]-P0[1])*L,tr(pinA,P[0]-P0[0],P[1]-P0[1]))
    return np.clip(o,0,255)
# ---------- steam at the pusher: a puff when the arm trips the shutter, a smaller one when it lets go ----------
EM=np.array([781.0,1000.0])                      # where the strap slides through the bracket
_rs=np.random.RandomState(11)
_noise=cv2.GaussianBlur(_rs.rand(700,500).astype(np.float32),(0,0),7); _noise=(_noise-_noise.min())/(_noise.max()-_noise.min())
PUFFS=[(70,1.0,46),(156,0.5,26)]                 # (start frame, strength, particles); both are over well before the loop wraps
_parts=[]
for t0,st,n in PUFFS:
    for i in range(n):
        side=-1 if i%2 else 1
        ang=np.radians(_rs.uniform(18,62))*side          # two jets, hissing out to either side of the guide and up
        v0=_rs.uniform(6,13)
        _parts.append((t0+_rs.uniform(0,9),st,v0*np.sin(ang),-v0*np.cos(ang),_rs.uniform(34,60),_rs.uniform(0,6.28),_rs.uniform(4,7),_rs.uniform(0.9,1.8)))
X0,Y0,X1,Y1=520,560,1080,1100
def steam(o,c):
    al=np.zeros((Y1-Y0,X1-X0),np.float32); gx=xx[Y0:Y1,X0:X1]; gy=yy[Y0:Y1,X0:X1]
    for t0,st,vx,vy,life,ph,r0,buoy in _parts:
        t=c-t0
        if t<=0 or t>=life: continue
        u=t/life; k=9.0*(1-np.exp(-t/9.0))               # jet slows quickly, then the vapour just drifts up
        x=EM[0]+vx*k+9*np.sin(ph+t*0.11)*u; y=EM[1]+vy*k-buoy*t
        r=r0+30*u**0.8
        a=st*0.21*min(1,t/2.0)*(1-u)**1.4
        al+=a*np.exp(-((gx-x)**2+(gy-y)**2)/(2*r*r))
    if al.max()<0.003: return o
    nz=_noise[(np.arange(Y1-Y0)[:,None]+int(c*3.0))%700,(np.arange(X1-X0)[None,:]+int(c*0.7))%500]
    al=np.clip(al*np.clip(2.6*nz-0.5,0,2),0,0.5)[...,None]   # torn into wisps
    reg=o[Y0:Y1,X0:X1]; lamp=np.exp(-((gx-950)**2+(gy-800)**2)/(2*190.0**2))[...,None]
    col=np.array([112.,106.,98.])+np.array([120.,78.,28.])*lamp          # grey vapour, warm where the lamp catches it
    o[Y0:Y1,X0:X1]=reg+(col-reg)*al
    return o
_apply=apply
def apply(f,c): return steam(_apply(f,c),c)
if __name__=='__main__':
    src,dst=sys.argv[1],sys.argv[2]; os.makedirs(dst,exist_ok=True)
    for c in [int(x) for x in sys.argv[3:]]:
        f=np.asarray(Image.open(f'{src}/f{c:03d}.png')).astype(np.float32)
        Image.fromarray(apply(f,c).astype(np.uint8)).save(f'{dst}/f{c:03d}.png')
