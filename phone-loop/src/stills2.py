"""The four comedy moments, full size, through one frame() so the strips use the same code."""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import look as L, parts as Q, timeline as T

def frame(c):
    P=L.P
    s=T.lump(c)
    inwin=L.S_WIN0-40<s<L.S_WIN1+40
    u=(s-L.S_WIN0)/(L.S_WIN1-L.S_WIN0)*(1-0)+0
    u=L.U_HOME+(s-T.S_HOME)/(L.S_WIN1-L.S_WIN0)
    img=L.window(P,u,show=inwin,ang=180*T.upside_down(c))
    if 0<s<T.PLEN and not inwin: img=L.lump(img,s,1.0)
    img=L.door(img,T.door(c))
    px=T.parlour_x(c)
    if px==px:
        img=Q.lit_salesman(img,px,548)
        img=Q.brochures(img,T.brochures(c),(px+14,500),c)
    dx,dy=T.eyes(c); img=Q.eyes(img,dx,dy)
    src=img.copy()
    if T.gulp(c)!=1.0 or T.lean(c)>0 or T.hop(c)>0:
        img=Q.horn(Q.no_man(img),T.gulp(c))
        img=Q.lean(img,src,T.LEAN_PX*T.lean(c),max(T.hop(c),0))
    return L.finish(img)

if __name__=="__main__":
    os.makedirs('build',exist_ok=True)
    cs=np.arange(100,126,0.05); down=cs[np.argmin([abs(T.lump(c)-T.S_HOME) for c in cs])]
    picks=[('burst',63),('eyeroll',68),('upside_down',float(down)),('gulp',199)]
    for name,c in picks:
        Image.fromarray(np.clip(frame(c),0,255).astype(np.uint8)).save(f'build/still_{name}.png'); print(name,c)
