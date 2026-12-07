"""COLD CALL: one frame of the loop, c in [0, 225) (fractional for 60 fps). Every still and strip comes from here."""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, cv2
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
        dd=np.clip((px-T.DOOR_X)/(T.RUG_X-T.DOOR_X),0,1)            # v04: he comes forward from the back-wall door onto the rug, so he grows
        img=Q.lit_salesman(img,px,511+(540-511)*dd,scale=0.6+0.4*dd)  # 0.6 at the door (fits it), 1.0 on the rug (his head about the reader's)
        img=R.door_leaves(img,T.brochures(c),c)                     # the few others stay edge-on by the door
        h=T.hero(c)
        if h>0:
            if T.wrap(c)>=88: img=R.hero(img,min(h,1.0),(px+14,500))   # sucked back the way it came
            else: img=R.hero(img,h,(px+14,500))
    img=R.page(img,T.page(c))
    img=R.eye_pose(img,T.eye_pose(c))                              # painted eyes, switched in one frame
    # the horn and top-hat: the painting's figure while he has his hat; bare_2 from the swallow until it lands back
    g=T.gulp(c); lp=T.LEAN_PX*T.lean(c); hp=T.hop(c); sw=T.hat_swallow(c); cw=T.wrap(c)
    src=img.copy()
    img=R.receiver(img,T.handset(c))
    if g!=1.0 or lp>0 or hp!=0 or sw>0 or T.hat_on(c):
        img=Q.horn(Q.no_man(img),g)
    if T.hat_on(c) and sw==0:                                       # hat on: the painting itself, sheared and dipped
        img=Q.lean(img,src,lp,hp)
    elif sw>0 and cw<T.T_SWAP:                                      # the hat tips toward the horn, his head still
        img=R.tophat_tipped(img,src,lp,hp,sw,g)
        w=np.clip((1470-R.HAT_C[1])/330.0,0,1)**1.15
        hx,hy=R.HAT_C[0]-lp*w,R.HAT_C[1]-hp
        a=np.radians(26*sw)                                             # about the front of the brim: the back lifts
        pv=np.array([R.HB[0]+4-lp*w,R.HB[3]-3-hp]); v=np.array([hx,hy])-pv
        rv=np.array([v[0]*np.cos(a)+v[1]*np.sin(a),-v[0]*np.sin(a)+v[1]*np.cos(a)])
        img,_=L.paste(img,R.HSPR,R.HA,pv[0]+rv[0]-6*sw,pv[1]+rv[1]-3*sw,1.0,26*sw)
    else:                                                           # bareheaded (bare_2)
        img=R.figure(img,lp,hp,None,g)
        if sw>1:                                                    # the hat going down the bell
            v=sw-1; w=np.clip((1470-R.HAT_C[1])/330.0,0,1)**1.15
            hx,hy=R.HAT_C[0]-lp*w-8,R.HAT_C[1]-hp-1
            x=hx+(560-hx)*v; y=hy+(1150-hy)*v
            lay,a=L.paste(np.zeros_like(img),R.HSPR*(1-0.6*v),R.HA,x,y,1-0.55*v,24+70*v)
            # v05: drawn after him (it leaves from his head: behind him it looked bitten), and the rim takes it only as it
            # goes in - at first it is still outside the bell, in front of the rim
            k=T.ss(min(1.0,v/0.45)); m=R.mouth(g); a=a*(m*k+(1-k))
            img=img*(1-a[...,None])+lay*a[...,None]
    fly=T.hat_fly(c)
    if fly[3]: img,_=L.paste(img,R.HSPR,R.HA,fly[0],fly[1],1.0,fly[2])
    # the handset jumps (the earpiece is cut with its cradle arm later; a lift of the whole receiver for now)
    z=T.zoom(c)                                                     # v05: the push into the gulp, about the title's height
    if z>1.0001:
        cx,cy=T.ZOOM_C; M=np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]])
        img=cv2.warpAffine(np.ascontiguousarray(img,dtype=np.float32),M,(L.W,L.H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    return L.finish(img)
