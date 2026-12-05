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
    sp=T.spider(c)
    if T.thread(c)>0 and (not sp or sp[0]!='hang'): img=L.silk(img,T.X0,-5,1100,T.thread(c))   # after landing: down to its back, behind it
    if sp:
        if sp[0]=='walk': img=L.sprite(img,L.WALK[sp[1]],sp[2],L.FOOT_Y(sp[2]))
        elif sp[0]=='fly': img=L.sprite(img,L.WALK[6],sp[1],L.FOOT_Y(T.X1)+sp[2],deg=sp[3])
        else:
            S=L.HANG; h=(S['foot'][1]-S['top'][1])*L.SPS; ytop=sp[2]-h
            img=L.silk(img,sp[1]+(S['top'][0]-S['foot'][0])*L.SPS,-5,ytop+4,sp[3]); img=L.sprite(img,S,sp[1],sp[2])
    img=L.puff(img,T.blast(c))
    return L.finish(img)
