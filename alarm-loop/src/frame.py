"""One frame of HOLD THE FORT at clock c, at full size (1080x1920)."""
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import look as L, timeline as T
def frame(c):
    c=c%T.N; img=L.PLATE.copy()
    img=L.flags(img,T.flags(c))
    img=L.bellows(img,T.pump(c))
    img=L.heart(img,T.heart(c))
    img=L.guards(img,T.guards(c))
    img=L.jar(img,T.jar(c))
    img=L.bell(img,T.bell(c),T.hammer(c))
    img=L.face(img,T.face(c))
    sp=T.spider(c); fy=L.FOOT_Y
    if sp and sp[0]!='fly': img=L.shadow(img,sp[1],fy(sp[1]),T.shadow(c))
    if sp and sp[0]=='walk':
        if T.silk(c)>0: img=L.silk(img,sp[2],-5,L.attach(L.WALK[6],sp[2],fy(sp[2]))[1]+6,T.silk(c))   # thinning after landing, behind it
        img=L.sprite(img,L.WALK[sp[1]],sp[2],fy(sp[2]))
    elif sp and sp[0]=='fly':
        x0,t=sp[1],sp[2]; x=x0+560*t**1.15; y=fy(x0)-90*np.sin(np.pi*min(1,t)*0.7)
        img=L.sprite(img,L.WALK[6],x,y,deg=-800*t)
    elif sp and sp[0]=='hang':
        x,y,deg=sp[1],sp[2],sp[3]; ax,ay=L.attach(L.HANG,x,y,deg)
        img=L.silk(img,ax,-5,ay+3,1.0); img=L.sprite(img,L.HANG,x,y,deg=deg)
    elif sp and sp[0]=='touch':
        x=sp[1]; y=fy(x); sq=sp[2]/60.0; ax,ay=L.attach(L.LAND,x,y); ay=y-(y-ay)*(1-sq)
        img=L.silk(img,ax,-5,ay+3,1.0); img=L.sprite(img,L.LAND,x,y,squash=sq)
    img=L.puff(img,T.blast(c))
    return L.finish(img)
