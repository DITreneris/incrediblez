"""WATERWORKS: one frame of the loop, c in [0, 225) (fractional for 60 fps)."""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import look as L, timeline as T
P=L.P; H,W=L.H,L.W; xx,yy=L.xx,L.yy

def _alpha(k,z,thr=10.0,soft=10.0):
    F=L.R[k]; g=P[z>0.5].mean(0)/F[z>0.5].mean(0); F=F*g
    d=cv2.GaussianBlur(np.abs(F-P).mean(2),(0,0),2.0)
    return F,np.clip((d-thr)/soft,0,1)*z
# the gush: its shape found by its look (pale, unsaturated, bright), not by difference:
# the generator redrew the face under the water, so a difference takes the whole cheek.
def _water(k,z):
    F=np.clip(L.R[k],0,255).astype(np.uint8); hsv=cv2.cvtColor(F,cv2.COLOR_RGB2HSV).astype(np.float32)
    w=np.clip((95-hsv[...,1])/35,0,1)*np.clip((hsv[...,2]-110)/40,0,1)*z
    env=np.clip((cv2.GaussianBlur(w,(0,0),7)-0.07)/0.1,0,1)
    return w,cv2.GaussianBlur(env,(0,0),2)*z
GUSH=[]
for k in (7,8):
    w,env=_water(k,L.Z_FALL); g=P[env>0.5].mean(0)/L.R[k][env>0.5].mean(0)
    GUSH.append((L.R[k]*np.sqrt(g),env,w))
GENV=np.maximum.reduce([e for _,e,_ in GUSH])
GUSH=[(F,GENV,w) for F,_,w in GUSH]        # one shape for both: frame 7's stream has gaps
# the front is a rounded tongue, not a cut: lower in the middle of each stream
FRONT_DROP=np.minimum(((xx-T.TEAR_TIP[0][0]-8)/55)**2,((xx-T.TEAR_TIP[1][0]-8)/55)**2)*38
_w8=GUSH[1][2]; HI=cv2.GaussianBlur(_w8,(0,0),0.8)   # the glints, which travel down the stream
THIN=[]                                 # the thinning stream, by its look as well (frames 9 and 10)
for _k in (9,10):
    _w,_e=_water(_k,L.Z_FALL); THIN.append((L.R[_k]*np.sqrt(P[_e>0.5].mean(0)/L.R[_k][_e>0.5].mean(0)),_e,_w))
def _foam(k):
    F=np.clip(L.R[k],0,255).astype(np.uint8); hsv=cv2.cvtColor(F,cv2.COLOR_RGB2HSV).astype(np.float32)
    w=np.clip((80-hsv[...,1])/30,0,1)*np.clip((hsv[...,2]-120)/40,0,1)*L.Z_BASIN
    a=np.clip(cv2.GaussianBlur(w,(0,0),2.5)*2.2,0,1)*L.Z_BASIN
    g=P[L.Z_BASIN>0.5].mean(0)/L.R[k][L.Z_BASIN>0.5].mean(0)
    return L.R[k]*np.sqrt(g),a
SPL=[_foam(k) for k in (6,7,8)]; SET9=_alpha(9,L.Z_BASIN,8,10)
_hz=L.zone([(170,1190),(830,1190),(830,1280),(170,1280)],4)*np.clip(1.25-np.sqrt(((xx-500)/322)**2+((yy-1236)/46)**2),0,1).clip(0,1)
_hz=np.clip(_hz*4,0,1)
_h=L.R[11].copy()                  # frame 11's frozen drip splashes, cloned over from the water beside them
for _x in (381,681):
    _m=np.exp(-(((xx-_x)/15)**2+((yy-1207)/22)**2)**2)[...,None]
    _h=_h*(1-_m)+np.roll(_h,48,axis=1)*_m
HIGHW=(_h*np.sqrt(P[_hz>0.5].mean(0)/_h[_hz>0.5].mean(0)),_hz)
EYES8=_alpha(8,L.Z_EYES,8,8)
LEVZ=L.zone([(492,196),(570,196),(770,214),(852,214),(850,322),(806,392),(712,340),(568,282),(492,282)],5)
def _lever(k):                 # a one-frame swap of the wedge both arms sweep: no half-transparent arm left behind
    F=L.R[k]*(P[LEVZ>0.5].mean(0)/L.R[k][LEVZ>0.5].mean(0))
    return F,LEVZ
LEV={k:_lever(k) for k in (5,8)}
PUMPZ=L.zone([(860,1000),(1010,1000),(1010,1290),(860,1290)],4)
PUMPS={k:_alpha(k,PUMPZ,8,8) for k in (3,6,13)}
MANZ=L.zone([(50,880),(282,880),(282,1215),(50,1215)],5)
MAN={k:_alpha(k,MANZ,8,10) for k in (6,7,8)}
# bar 3: two Gemini edits of the bent cavalier, registered to frame 14 (src/reg_edits.py)
BAILZ=L.zone([(40,880),(372,880),(372,1252),(40,1252)],6)
def _alpha_img(F,z,thr=9.0,soft=10.0):
    g=P[z>0.5].mean(0)/F[z>0.5].mean(0); F=F*np.sqrt(g)
    d=cv2.GaussianBlur(np.abs(F-P).mean(2),(0,0),2.0)
    return F,np.clip((d-thr)/soft,0,1)*z
BENT={T.SCOOP:_alpha_img(np.load('build/scoop_3_reg.npy'),BAILZ),
      T.BAIL:_alpha_img(np.load('build/bail_2_reg.npy'),BAILZ),
      T.MID:_alpha_img(np.load('build/mid_2_reg.npy'),BAILZ)}
TUBEZ=L.zone([(900,600),(940,600),(940,990),(900,990)],1.5)
# the noble's eyes: only the openings under the shutters (Gemini redrew the shutters themselves)
EYEOPEN=np.clip(np.maximum(1.15-np.sqrt(((xx-428)/64)**2+((yy-697)/17)**2),1.15-np.sqrt(((xx-636)/58)**2+((yy-697)/17)**2))*4,0,1)
EYEOPEN=cv2.GaussianBlur(EYEOPEN.astype(np.float32),(0,0),1.5)
def _eyes(n):
    F=np.load(f'build/{n}_reg.npy'); ring=(EYEOPEN>0.05)&(EYEOPEN<0.6)
    return F*(P[ring].mean(0)/F[ring].mean(0)),EYEOPEN
EYEPOSE={T.GLANCE:_eyes('eye_5'),T.BLINK:_eyes('eye_3')}
TUBEIN=L.zone([(915,600),(942,600),(942,990),(915,990)],1.0)   # the glass's inside, for the meniscus
GLASS8=L.R[8]*(P[TUBEZ>0.5].mean(0)/L.R[8][TUBEZ>0.5].mean(0))

def comp(img,F,a,k=1.0):
    a=(a*k)[...,None]; return img*(1-a)+F*a

def flowing(tex,c,v=26.0):
    """the water texture moved down by v px a frame inside the fall zone (wrapping in its span)."""
    y0,y1=int(T.EYE_Y)-5,int(T.BASIN_Y)+10; span=y1-y0
    v=round(v*T.N/span)*span/T.N            # a whole number of wraps per loop: no jump at the seam
    sy=(yy-y0-v*c)%span+y0
    return cv2.remap(tex,xx,sy.astype(np.float32),cv2.INTER_LINEAR)

def water_drop(img,x,y,r):
    """a bead of water: a dark rim, a bright core, a highlight up-left."""
    d=np.sqrt(((xx-x)/r)**2+((yy-y)/(r*1.25))**2)
    a=np.clip(1.4-d,0,1)[...,None]
    body=np.array([175,182,185],np.float32)*(0.75+0.25*np.clip(1-d,0,1))[...,None]
    img=img*(1-0.85*a)+body*0.85*a
    h=np.exp(-(((xx-x+r*0.35)/(r*0.35))**2+((yy-y+r*0.45)/(r*0.35))**2))[...,None]
    return img*(1-0.8*h)+255*0.8*h

def ripple(img,x,y,age):
    r=6+age*4.0; fade=max(0.0,1-age/12)
    ring=np.exp(-((np.sqrt(((xx-x)/r)**2+((yy-y)/(r*0.28))**2)-1)*r/2.2)**2)*fade*0.45
    return img*(1-ring[...,None])+np.array([225,225,220],np.float32)*ring[...,None]

# the basin's water, an ellipse inside the copper rim
BWATER=np.clip(1.15-np.sqrt(((xx-500)/298)**2+((yy-1238)/21)**2),0,1)
BWATER=np.clip(BWATER*6,0,1)
def slosh(img,c,a):
    """rings out from the two places the water lands: a displacement field, 30 waves a loop."""
    ph=2*np.pi*30*c/T.N; dx=np.zeros_like(xx); dy=np.zeros_like(yy)
    for cx in (395,705):
        r=np.sqrt(((xx-cx)/1.0)**2+((yy-1238)*7.0)**2)+1
        w=np.sin(r/22.0-ph)*np.exp(-r/260)
        dx+=a*w*(xx-cx)/r; dy+=a*0.35*w
    m=BWATER[...,None]
    moved=cv2.remap(img,(xx+dx).astype(np.float32),(yy+dy).astype(np.float32),cv2.INTER_LINEAR)
    glint=np.clip(np.sin(np.sqrt(((xx-395))**2+((yy-1238)*7)**2)/22-ph)*np.sin(np.sqrt(((xx-705))**2+((yy-1238)*7)**2)/22-ph),0,1)**3
    moved=moved+(255-moved)*(0.10*a/5*glint*BWATER)[...,None]
    return img*(1-m)+moved*m

BAIL_IN=(316,1228)                 # bail_2: the stream meets the water
LIPSTREAM=np.clip(L.zone([(296,1146),(334,1146),(334,1232),(296,1232)],3)-np.clip(1.2-np.sqrt(((xx-270)/34)**2+((yy-1178)/36)**2),0,1)*3,0,1)

def _disk(cx,cy,r): return ((xx-cx)**2+(yy-cy)**2<=r*r).astype(np.float32)
def _poly(pts): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],1); return m.astype(np.float32)
def _feather(m,s=1.2): return np.clip(cv2.GaussianBlur(m,(0,0),s),0,1)
# the float arm: the plate's hub, arm and ball, turned about the pivot; behind it, frame 8's view of that place
PIVOT=(520,232)
ARM=_feather(np.maximum.reduce([_disk(520,232,31),_poly([(528,206),(742,254),(742,302),(528,262)]),
                                _disk(781,278,53),_poly([(764,214),(800,214),(800,232),(764,232)])]))
_f8=L.R[8]*(P[ARM>0.5].mean(0)/L.R[8][ARM>0.5].mean(0))
_R=cv2.getRotationMatrix2D(PIVOT,-T.LEVER_DOWN,1.0)
ARM8=cv2.warpAffine(ARM,_R,(W,H))                      # where frame 8's own arm and ball lie
_both=((ARM>0.05)&(cv2.dilate(ARM8,np.ones((19,19),np.uint8))>0.05)).astype(np.uint8)*255
_bg=P*(1-ARM[...,None])+_f8*ARM[...,None]              # frame 8 shows the wall behind the plate's arm...
ARM_BG=cv2.inpaint(np.clip(_bg,0,255).astype(np.uint8),cv2.dilate(_both,np.ones((5,5),np.uint8)),9,cv2.INPAINT_TELEA).astype(np.float32)
# ...except where its own arm lies: painted in from around
CRANK_AX=(1032,1188)
CRK=_feather(np.maximum.reduce([_disk(1032,1188,18),_poly([(1012,1096),(1042,1092),(1050,1186),(1016,1192)]),
                                _disk(1027,1098,16),_poly([(1036,1088),(1062,1084),(1084,1090),(1086,1112),(1062,1118),(1036,1110)])]),1.0)
_hole=(cv2.dilate((CRK>0.05).astype(np.uint8),np.ones((5,5),np.uint8))*255).astype(np.uint8)
CRK_BG=cv2.inpaint(np.clip(P,0,255).astype(np.uint8),_hole,9,cv2.INPAINT_TELEA).astype(np.float32)
def turned(img,base,m,bg,centre,deg):
    """lay the part (base*m) turned by deg about centre over bg-filled img."""
    if abs(deg)<1e-3: return img
    img=img*(1-m[...,None])+bg*m[...,None]
    R=cv2.getRotationMatrix2D(centre,-deg,1.0)
    part=cv2.warpAffine(base,R,(W,H),flags=cv2.INTER_LINEAR); a=cv2.warpAffine(m,R,(W,H),flags=cv2.INTER_LINEAR)
    return img*(1-a[...,None])+part*a[...,None]

def frame(c):
    cw=T.wrap(c); img=P.copy()
    # the float lever, the pump, the tube
    img=turned(img,P,ARM,ARM_BG,PIVOT,T.lever_angle(c))
    img=turned(img,P,CRK,CRK_BG,CRANK_AX,T.crank_angle(c))
    pk=T.pump(c)
    if pk!=14: img=comp(img,*PUMPS[pk])
    lvl=T.tube(c)
    if lvl<T.TUBE_EMPTY-1:
        m=(cv2.GaussianBlur((yy>lvl).astype(np.float32),(0,0),1.2)*TUBEZ)[...,None]
        img=img*(1-m)+GLASS8*m
        men=(np.exp(-((yy-lvl)/1.6)**2)*TUBEIN)[...,None]*0.6
        img=img*(1-men)+np.array([235,240,240],np.float32)*men
    for x,y,r in T.bubbles(c): img=water_drop(img,x,y,r)
    # the shutters and the sniff
    sh=T.shutters(c)
    if sh>0: img=comp(img,*EYES8,sh)
    gz=T.gaze(c)
    if gz: img=comp(img,*EYEPOSE[gz])
    sn=T.sniff(c)
    if sn>0: img=L.sniff(img,sn)
    bd=T.bead(c)
    if bd>0:
        for x,_ in T.TEAR_TIP: img=water_drop(img,x+6,T.EYE_Y+14+bd*0.6,bd)
    # the gush: flowing texture between the stream's top and its front
    yt,yf=T.stream(c)
    if yt==yt:
        band=np.clip((yy-yt)/8+1,0,1)*np.clip((yf-FRONT_DROP-yy)/14+1,0,1)
        k=int(cw/2.5)%2; w=(cw/2.5)%1.0
        F0,env,_=GUSH[k]; F1,_,_=GUSH[1-k]
        img=comp(img,F0*(1-w)+F1*w,env*band)
        hi=flowing(HI,cw,24.0)*GENV*band
        img=img+(255-img)*0.55*hi[...,None]
    th=T.thin(c)
    if th>0:                                    # it flows, alternates its two shapes, and tapers from the top
        k=int(cw/2.5)%2; w=(cw/2.5)%1.0
        F=THIN[k][0]*(1-w)+THIN[1-k][0]*w; e=np.maximum(THIN[0][1],THIN[1][1])
        top=T.EYE_Y+(T.BASIN_Y-T.EYE_Y)*(1-th)**1.5
        cut=np.clip((yy-top)/12,0,1)
        img=comp(img,F,e*cut*min(1,th*3))
        img=img+(255-img)*(0.5*flowing(np.maximum(THIN[0][2],THIN[1][2]),cw,22.0)*e*cut*th)[...,None]
    for x,y,r in T.thin_drops(c): img=water_drop(img,x,y,r)
    s8,s9=T.splash(c)
    if s8>0:
        k=int(cw/2.5)%3; w=(cw/2.5)%1.0
        F=SPL[k][0]*(1-w)+SPL[(k+1)%3][0]*w; a=np.maximum(SPL[k][1],SPL[(k+1)%3][1])
        img=comp(img,F,a,s8)
    lv_b=T.basin(c)
    if lv_b>0:
        line=T.LOW_Y-(T.LOW_Y-T.HIGH_Y)*lv_b
        F,a=HIGHW; img=comp(img,F,a*np.clip((yy-line)/3+1,0,1)*np.clip(lv_b*3,0,1))
    img=slosh(img,cw,T.slosh(c))
    # tears on the beats, ripples
    drops,rips=T.tear_drops(c)
    for x,y,a in rips: img=ripple(img,x,y,a)
    for x,y,r in drops: img=water_drop(img,x,y,r)
    # the cavalier: pose, the stagger, the spray into his mug, the dribble from its holes
    pose=T.cavalier(c)
    if pose in BENT: img=comp(img,*BENT[pose])
    elif pose!=14: img=comp(img,*MAN[pose])
    if pose==T.BAIL:
        lip,holes=T.bail_flow(c)
        if lip<1: img=img*(1-((1-lip)*LIPSTREAM)[...,None])+P*((1-lip)*LIPSTREAM)[...,None]
        for j in range(4):                       # beads running down the lip stream
            u=((cw*0.22+j*0.25)%1.0)
            if lip>0.2: img=water_drop(img,300+16*u,1152+76*u*u,3.0*lip+0.5)
        if lip>0.1:
            for k in range(3): img=ripple(img,BAIL_IN[0],BAIL_IN[1],((cw%6)+2*k)%6*2*lip)
        for hx,ph,sp in ((244,0.1,0.34),(253,0.55,0.27),(262,0.3,0.38),(271,0.8,0.30),(280,0.45,0.33),(289,0.05,0.25)):
            u=((cw*sp+ph)%1.0)                   # one drop per hole, each on its own clock
            if holes>0.05 and (holes>0.45 or ph<0.35): img=water_drop(img,hx-3*u,1204+(hx-244)*0.12+26*u*u,0.9+1.3*holes)
        if holes>0.05: img=ripple(img,265,1232,(cw%5)*1.6)
    st=T.stagger(c)
    if abs(st)>0.05:
        m=MANZ[...,None]; moved=cv2.remap(img,xx,(yy-st*np.clip((1210-yy)/200,0,1)).astype(np.float32),cv2.INTER_LINEAR)
        img=img*(1-m)+moved*m
    for x,y,r in T.splash_drops(c): img=water_drop(img,x,y,r)
    for x,y,r in T.dribble(c): img=water_drop(img,x,y,r)
    return L.finish(img)
