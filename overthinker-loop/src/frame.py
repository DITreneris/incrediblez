"""One frame of OVERTHINKER at clock c, at full size (1080x1920)."""
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import look as L, timeline as T
R=T.BR-3
def _hand(j,bx,by):
    rot,(gx,gy)=T.GRIP[j]; return rot,bx+gx*R,by+gy*R
REST={j: L.feet_of('push_2',*_hand(j,*T.S[j])[1:],T.GRIP[j][0]) for j in range(1,5)}     # where he stands braced below each step
def place(c):
    """How the man is drawn at c: (pose, anchor, x, y, tip, in front of the ball) and where his feet are."""
    m=T.man(c); bx,by=T.ball(c)
    if m[0]=='hands':
        _,pose,rot,gx,gy=m; n=(gx*gx+gy*gy)**0.5; x,y=bx+gx/n*R,by+gy/n*R
        return (pose,'hand',x,y,rot,True),L.feet_of(pose,x,y,rot)
    if m[0]=='plant':
        _,pose,j=m; fx,fy=REST[j]; fx+=1.2*np.sin(c*2.6) if pose=='push_1' else 0
        return (pose,'foot',fx,fy,T.GRIP[j][0],True),(fx,fy)
    if m[0]=='behind':
        x,y=bx+8,min(by+128,770); return ('behind','foot',x,y,0.0,True),(x,y)
    _,pose,mx,my,front=m; return (pose,'foot',mx,my,0.0,front),(mx,my)
# moments at which his footing jumps (a change of pose or of grip): found by sampling, so none is missed
SWITCH=[]
_p=place(92.0)[1]
for _c in np.arange(92.25,T.TOPPED,0.25):
    _q=place(_c)[1]
    if np.hypot(_q[0]-_p[0],_q[1]-_p[1])>12: SWITCH.append(float(_c))
    _p=_q
def frame(c,title=True):
    c=c%T.N; img=L.PLATE.copy()
    (pose,anchor,x,y,rot,front),feet=place(c); bx,by=T.ball(c); tr=T.turn(c)
    for ts in SWITCH:                                       # just after a switch his feet are carried over, not jumped
        if ts<=c<ts+4:
            f0=place(ts-0.25)[1]; f1=place(ts)[1]; k=1-T.ease((c-ts)/4.0)
            x+=(f0[0]-f1[0])*k; y+=(f0[1]-f1[1])*k-4*np.sin(np.pi*(c-ts)/4.0)      # with a small lift of the step
    if front: img=L.ball(img,bx,by,tr); img=L.man(img,pose,x,y,anchor=anchor,rot=rot)
    else: img=L.man(img,pose,x,y,anchor=anchor,rot=rot); img=L.ball(img,bx,by,tr)
    img=L.dust(img,T.BOT[0]+10,T.BOT[1]+T.BR-6,T.dust(c))
    img=L.shake(img,T.jolt(c))
    img=L.face(img,T.face(c))
    img=L.bead(img,T.bead(c))
    return L.finish(img,title)
