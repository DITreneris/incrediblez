"""COLD CALL: one frame of the loop, c in [0, 225) (fractional for 60 fps). Every still and strip comes from here."""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import look as L, parts as Q, parts2 as R, timeline as T
WINW=L.S_WIN1-L.S_WIN0

def frame(c):
    img=L.P
    s=T.lump(c)
    inwin=L.S_WIN0-40<s<L.S_WIN1+40
    up=T.upside_down(c)
    u=L.U_HOME+(s-T.S_HOME)/WINW
    if up:                                                       # falling: the fall_2 pose; his case and bowler a beat behind
        cw=T.wrap(c)
        def drop(t0,t1,y0,y1,x,a0,a1):
            if cw<t0: return None
            k=np.clip((cw-t0)/(t1-t0),0,1); y=y0+(y1-y0)*k*k
            if k>=1: y=y1-5*abs(np.sin(np.pi*(cw-t1)/3))*np.exp(-(cw-t1)/2.5)   # a small bounce on landing
            return (x,y,a0+(a1-a0)*k)
        case=drop(T.T_JAM0+2,T.T_JAM0+6,660,838,100,40,-20)            # onto his face
        bowl=drop(T.T_JAM0+4,T.T_JAM0+8,660,812,52,0,200)
        img=R.window_fall(img,s,T.S_JAM,(case,bowl)) if inwin else L.window(img,u,show=False)
    else:
        img=L.window(img,u,show=inwin)
    if 0<s<T.PLEN and not inwin: img=L.lump(img,s,1.0)
    img=L.door(img,T.door(c))
    px=T.parlour_x(c)
    if px==px:
        img=Q.lit_salesman(img,px,548)
        img=R.door_leaves(img,T.brochures(c),c)                     # the few others stay edge-on by the door
        h=T.hero(c)
        if h>0:
            if T.wrap(c)>=88: img=R.hero(img,min(h,1.0),(px+14,500))   # sucked back the way it came
            else: img=R.hero(img,h,(px+14,500))
    img=R.page(img,T.page(c))
    dx,dy=T.eyes(c); img=Q.eyes(img,dx,dy)
    # the horn and top-hat
    g=T.gulp(c); lp=T.LEAN_PX*T.lean(c); hp=T.hop(c)
    hat=None
    if T.hat_on(c): hat=R.hat_on_head(lp,hp)
    sw=T.hat_swallow(c)
    if sw>0:
        hx,hy,ha=R.hat_on_head(lp,hp)
        if sw<=1: hat=(hx-6*sw,hy+2*sw,ha+28*sw)                   # tipped toward the horn, his head still
        else:
            v=sw-1; tx,ty=560.0,1150.0                               # into the bell: smaller, darker, gone at the throat
            hat=(hx+(tx-hx)*v,hy+(ty-hy)*v,ha+28+60*v)
    img=R.receiver(img,T.handset(c))
    fly=T.hat_fly(c)
    img=Q.horn(Q.no_man(img),g) if g!=1.0 else img
    if sw>1:                                                        # the hat inside the bell, under the figure
        v=sw-1; img,_=L.paste(img,R.HSPR*(1-0.75*v),R.HA*(1-np.clip((v-0.7)/0.3,0,1)),hat[0],hat[1],1-0.6*v,hat[2]); hat=None
    img=R.figure(img,lp,hp,hat)
    if fly[3]: img,_=L.paste(img,R.HSPR,R.HA,fly[0],fly[1],1.0,fly[2])
    # the handset jumps (the earpiece is cut with its cradle arm later; a lift of the whole receiver for now)
    return L.finish(img)
