"""ECHO CHAMBER clock: 225 frames, five bars of 45 (3/4 at 120 BPM), one strike per bar on the downbeat.
Per bar (u = c % 45): strike at 0 with the bell swung out past the rope (slack); it falls back until the rope is
taut (u 10); rest; the rings reach the ear (u 24); the eardrum presses the stirrup, the pan tips (u 27-34: wind-up,
the bell swings back on the taut rope); release (u 36-40): the pan's rope end comes down, yanks the lever; the bell
flies out past the rope and strikes at 45 = 0. Bar 4 (picked later) can stall the pan; timing only."""
import numpy as np
N=225; BAR=45
def cyc(keys,u):
    """periodic Catmull-Rom through (u, value) keys over one bar"""
    ks=sorted(keys); us=[k[0] for k in ks]; vs=[k[1] for k in ks]; n=len(ks)
    U=us+[us[0]+BAR]; V=vs+[vs[0]]
    for i in range(n):
        if U[i]<=u<U[i+1]:
            t=(u-U[i])/(U[i+1]-U[i]); p0=V[i-1]; p1=V[i]; p2=V[i+1]; p3=V[(i+2)%n] if i+2<=n else V[(i+2)%n]
            return 0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)
    return vs[0]
PAN=[(0,-0.7),(8,0.4),(14,0.0),(26,0.0),(30,2.4),(35,2.6),(39,-2.0),(42,-1.4)]
FREE=[(0,4.6),(5,2.2),(10,0.0),(36,0.0),(39,0.15),(42,2.6)]
def pan(c): return cyc(PAN,c%BAR)
def free(c): return max(0.0,cyc(FREE,c%BAR))
def clapper(theta,gain=5.0):
    """relative clapper angle: a damped pendulum driven by the bell's angular acceleration, hitting the wall at +-LIM.
    Integrated over six loops; the last loop is periodic. Gain 5 at 10 deg: exactly one hit per bar, on the downbeat."""
    LIM=10.0; G=np.broadcast_to(np.asarray(gain,float),(len(theta),)); w=2*np.pi/16.0; z=0.12; sub=8; th=np.array(theta); n=len(th)
    acc=np.array([th[(i+1)%n]-2*th[i]+th[i-1] for i in range(n)])
    x=v=0.0; out=np.zeros(n)
    for loop in range(6):
        for i in range(n):
            for _ in range(sub):
                a=-w*w*x-2*z*w*v-G[i]*acc[i]; v+=a/sub; x+=v/sub
                if x>LIM: x=LIM; v=-0.45*v
                if x<-LIM: x=-LIM; v=-0.45*v
            out[i]=x
    return out
