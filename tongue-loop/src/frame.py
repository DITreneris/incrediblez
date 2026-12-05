"""SLIP OF THE TONGUE: one frame of the loop, c in [0, 225) (fractional for 60 fps)."""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import look as L, timeline as T

def frame(c):
    cw=T.wrap(c); img=L.P.copy()
    # the operator and his lever
    k=T.operator(c)
    if k!=1: img=L.put(img,L.F[k],L.Z_OP)
    # the band: playing (its 16 poses, faster as the strokes get faster), frozen, or glaring
    b=T.band(c)
    if b>=2: img=L.put(img,L.GESTURE if (b==3 and L.GESTURE is not None) else L.GLARE,L.Z_GLARE)
    else:
        k=1+int(16*(T.band_phase(c)%1.0))%16
        if k!=1: img=L.put(img,L.F[k],L.Z_BAND)
    # the mouth: the source frame whose baton is at the clock's angle, or the limp tongue
    if T.held(c):
        k=T.pose(c)
        if k!=1: img=L.put(img,L.F[k],L.Z_MOUTH)
    else:
        img=L.limp_tongue(img,T.swing(c))
        for dx_,dy_,dr_,da_ in T.drips(c): img=L.drop(img,dx_,dy_,dr_,da_)
    # the eye, the larynx strings
    e=T.eye(c)
    if e: img=L.put(img,*L.EYES[e])
    img=L.strings(img,T.strings(c))
    # the bellows
    img=L.bellows(img,0.5-0.5*np.cos(2*np.pi*T.breath(c)))
    # the baton in the air: one crisp stick (three sub-samples read as three batons)
    x,y,a,on=T.flight(c)
    if on: img=L.stick(img,x,y,a)
    img=L.finish(img)
    for nx,ny,na,nt,nb,nk in T.notes(c): img=L.note(img,nx,ny,na,nt,nb,nk)
    return np.clip(img,0,255)
