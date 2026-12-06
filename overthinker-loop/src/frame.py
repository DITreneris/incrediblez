"""One frame of OVERTHINKER at clock c, at full size (1080x1920)."""
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import look as L, timeline as T
def frame(c,title=True):
    c=c%T.N; img=L.face(L.PLATE.copy(),T.face(c))
    m=T.man(c); bx,by=T.ball(c); tr=T.turn(c)
    if m[0]=='hands':                                       # his hands on the ball, wherever it is
        _,pose,rot,gx,gy=m; n=(gx*gx+gy*gy)**0.5
        hx,hy=bx+gx/n*(T.BR-3),by+gy/n*(T.BR-3)
        if c<T.HEAVES[0][1]+2: img=L.man(img,pose,hx,hy,anchor='hand',rot=rot); img=L.ball(img,bx,by,tr)   # from behind it, out of the corner
        else: img=L.ball(img,bx,by,tr); img=L.man(img,pose,hx,hy,anchor='hand',rot=rot)
    else:
        _,pose,mx,my,front=m
        if front: img=L.ball(img,bx,by,tr); img=L.man(img,pose,mx,my)
        else: img=L.man(img,pose,mx,my); img=L.ball(img,bx,by,tr)
    return L.finish(img,title)
