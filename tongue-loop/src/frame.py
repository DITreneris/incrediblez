"""SLIP OF THE TONGUE: one frame of the loop, c in [0, 225) (fractional for 60 fps)."""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import look as L, timeline as T

def frame(c):
    cw=T.wrap(c); img=L.P.copy()
    # the operator and his lever
    k=T.operator(c)
    if k!=1: img=L.put(img,L.F[k],L.Z_OP)
    # the band: each player playing (the 16 poses, faster as the strokes get faster), frozen, glaring or gesturing;
    # the viol player reacts a few frames after the lute player
    k=1+int(16*(T.band_phase(c)%1.0))%16
    for who,z in (("viol",L.Z_VIOL),("lute",L.Z_LUTE)):
        b=T.band_of(c,who)
        if b==3 and L.GESTURE is not None: img=L.put(img,L.GESTURE,z)
        elif b>=2: img=L.put(img,L.GLARE,z)
        elif k!=1: img=L.put(img,L.F[k],np.minimum(z,L.Z_BAND))
    if T.band(c)<2 and k!=1: img=L.put(img,L.F[k],np.clip(L.Z_BAND-L.Z_GLARE,0,1))     # the rest of the band zone (the tongue under them)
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
    # (the gasp's air streaks are out: pale lines the baton's size read as a second baton flying in)
    img=L.finish(img)
    for nx,ny,na,nt,nb,nk in T.notes(c): img=L.note(img,nx,ny,na,nt,nb,nk)
    return np.clip(img,0,255)
