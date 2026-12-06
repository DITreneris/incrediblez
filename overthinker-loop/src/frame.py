"""One frame of OVERTHINKER at clock c, at full size (1080x1920)."""
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import look as L, timeline as T
R=T.BR-3
def _hand(j,bx,by):
    rot,(gx,gy)=T.GRIP[j]; return rot,bx+gx*R,by+gy*R
REST={j: L.feet_of('push_2',*_hand(j,*T.S[j])[1:],T.GRIP[j][0]) for j in range(1,5)}     # where he stands braced below each step
def frame(c,title=True):
    c=c%T.N; img=L.PLATE.copy()
    m=T.man(c); bx,by=T.ball(c); tr=T.turn(c)
    if m[0]=='hands':                                       # his hands on the ball, wherever it is
        _,pose,rot,gx,gy=m; n=(gx*gx+gy*gy)**0.5
        img=L.ball(img,bx,by,tr); img=L.man(img,pose,bx+gx/n*R,by+gy/n*R,anchor='hand',rot=rot)
    elif m[0]=='plant':                                     # braced: his feet do not move
        _,pose,j=m; fx,fy=REST[j]; rot=T.GRIP[j][0]
        img=L.ball(img,bx,by,tr); img=L.man(img,pose,fx+(1.2*np.sin(c*2.6) if pose=='push_1' else 0),fy,rot=rot)
    elif m[0]=='behind':                                    # seen from the back, arms round it; he rises with it
        img=L.ball(img,bx,by,tr); img=L.man(img,'behind',bx+8,min(by+128,770))
    else:
        _,pose,mx,my,front=m
        if front: img=L.ball(img,bx,by,tr); img=L.man(img,pose,mx,my)
        else: img=L.man(img,pose,mx,my); img=L.ball(img,bx,by,tr)
    img=L.dust(img,T.BOT[0]+10,T.BOT[1]+T.BR-6,T.dust(c))
    img=L.shake(img,T.jolt(c))
    img=L.face(img,T.face(c))
    return L.finish(img,title)
