"""FULL DISCLOSURE stage A: plate, cell from edit E3, masks and underlay. Master space 1080x1920 (the 16 frames).
   python3 stage_a.py  -> build/stageA.npz + debug PNGs"""
import cv2, numpy as np, os
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE,'..'))
P=[l.strip() for l in open('paths.txt')]
F=[cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB).astype(np.float32) for p in P]
H,W=F[0].shape[:2]
PL=F[4].copy()                                    # frame 05: rest, pixel-identical with every still area of the set
E3=cv2.cvtColor(cv2.imread('66cf8c38_reg.png'),cv2.COLOR_BGR2RGB).astype(np.float32)   # registered to frame 01 (affine ECC)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
lum=lambda im: im.mean(2)
def rect(x0,y0,x1,y1): m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1; return m
def soft(m,s): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
def disc(c,r): return (((xx-c[0])**2+(yy-c[1])**2)<=r*r).astype(np.float32)
def big(m):
    n,lb,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); 
    if n<2: return m
    k=1+int(np.argmax(st[1:,4])); return (lb==k).astype(np.float32)
def fill(m):
    cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); o=np.zeros((H,W),np.uint8); cv2.drawContours(o,cs,-1,1,-1); return o.astype(np.float32)
def grab(img,core,region,it=6):
    """GrabCut seeded by a rough mask: core eroded = sure fg, outside the dilated region = sure bg"""
    m=np.full((H,W),cv2.GC_BGD,np.uint8)
    m[region>0]=cv2.GC_PR_BGD
    m[cv2.dilate(core.astype(np.uint8),np.ones((9,9),np.uint8))>0]=cv2.GC_PR_FGD
    m[cv2.erode(core.astype(np.uint8),np.ones((5,5),np.uint8))>0]=cv2.GC_FGD
    m[region==0]=cv2.GC_BGD
    ys,xs=np.where(region>0); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    sub=m[y0:y1,x0:x1].copy(); bg=np.zeros((1,65),np.float64); fg=np.zeros((1,65),np.float64)
    cv2.grabCut(np.clip(img[y0:y1,x0:x1],0,255).astype(np.uint8),sub,None,bg,fg,it,cv2.GC_INIT_WITH_MASK)
    out=np.zeros((H,W),np.float32); out[y0:y1,x0:x1]=((sub==cv2.GC_FGD)|(sub==cv2.GC_PR_FGD)).astype(np.float32)
    return big(fill(cv2.morphologyEx(out.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))))
# ---------------- the window: static outer frame (iron ring) over the cell; the lattice slides
OUT=(409,149,681,371); INN=(430,170,660,350)
RING=rect(*OUT)-rect(*INN)
CELLR=rect(412,152,679,369)                       # where the cell comes from E3 (behind the ring)
# lattice in frame 05: two vertical bars and one horizontal, with rivets where they cross and meet the ring
L=lum(PL)
win=rect(*INN)
iron=((L<95)&(PL[...,0]-PL[...,2]<55)).astype(np.float32)*win      # dark iron; the brain is pale, the cell black
dark=(L<38).astype(np.float32)*win
lat_geo=np.maximum.reduce([rect(495,165,517,355),rect(572,165,594,355),rect(425,245,665,267)])
for c in [(505,256),(583,256),(505,170),(583,170),(505,350),(583,350),(431,256),(659,256)]: lat_geo=np.maximum(lat_geo,disc(c,12))
LAT=lat_geo*win
LAT=np.clip(LAT*(1-dark*0.0),0,1)
# ---------------- tone-match E3 inside the cell to the master
cellin=win>0
brainM=((L>105)&(PL[...,0]>150)).astype(np.float32)*win*(1-cv2.dilate(lat_geo,np.ones((7,7),np.uint8)))
LE=lum(E3); brainE=((LE>105)&(E3[...,0]>150)).astype(np.float32)*win
darkM=((L<30)).astype(np.float32)*win*(1-cv2.dilate(lat_geo,np.ones((7,7),np.uint8))); darkE=(LE<30).astype(np.float32)*win
def stats(im,m): v=im[m>0]; return v.mean(0),v.std(0)
mb,sb=stats(PL,brainM); me,se=stats(E3,brainE)
print('brain master mean',mb.round(1),'E3',me.round(1),'| std',sb.round(1),se.round(1))
E3b=(E3-me)/se*sb+mb
md,sd=stats(PL,darkM); mde,sde=stats(E3,darkE); print('dark master',md.round(1),'E3',mde.round(1))
# blend: brain colour where E3 is pale, dark colour where it is dark (by E3 luminance)
t=np.clip((LE-40)/60,0,1)[...,None]
E3d=E3-mde+md
CELL=E3d*(1-t)+E3b*t
CELL=np.clip(CELL,0,255)
# sharpen the cell to the master's detail (E3 is softer)
bl=cv2.GaussianBlur(CELL,(0,0),1.2); CELL=np.clip(CELL+1.0*(CELL-bl),0,255)
# brain mask in E3 (one brain for the whole film), its pivot at the bottom of the cell
BR=((LE>32)).astype(np.float32)*rect(422,176,667,368)
BR=big(fill(cv2.morphologyEx(BR.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))))
BRS=soft(cv2.erode(BR,np.ones((3,3),np.uint8)),1.2)
# the empty cell (brain inpainted with the cell's darkness), so a smaller brain never shows a hole
top=CELL[178:205,440:650].reshape(-1,3).mean(0)
EMPTY=CELL.copy(); hole=cv2.dilate(BR.astype(np.uint8),np.ones((9,9),np.uint8))*rect(420,174,668,368).astype(np.uint8)
g=np.clip((yy-175)/190,0,1)[...,None]; dk=top*(1-0.25*g)+np.random.default_rng(3).normal(0,1.2,(H,W,1)).astype(np.float32)
hs=soft(hole,3)[...,None]; EMPTY=EMPTY*(1-hs)+dk*hs
# ---------------- pointer: brass hand on its cuff, with the L of the rod; and the rod down to the bladder
box=rect(486,412,668,486)
br=((L>70)&(PL[...,0]>PL[...,2]+40)).astype(np.float32)*box
hp=np.zeros((H,W),np.uint8); cv2.fillPoly(hp,[np.array([(486,414),(520,412),(600,413),(664,418),(664,432),(640,440),(625,470),(600,474),(520,476),(488,476)],np.int32)],1)
HAND=big(fill(cv2.morphologyEx(((L>44)&(hp>0)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))))
ROD=rect(477,458,495,938)*((PL[...,0]>PL[...,2]+25)&(L>45)).astype(np.float32)
ROD=fill(cv2.morphologyEx(ROD.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,3),np.uint8)))
BRACK=np.maximum.reduce([rect(452,500,522,532),rect(452,640,522,672),rect(452,812,522,846)])   # brackets stay
ROD=ROD*(1-BRACK)
# ---------------- crank arm + cuff + fist, turning about the screw of the hub
PIV=(622.,1180.)
reg=rect(596,995,884,1214)
bright=((L>58)).astype(np.float32)*reg
armpoly=np.zeros((H,W),np.uint8); cv2.line(armpoly,(622,1180),(700,1088),1,40)
plate_zone=rect(560,1140,720,1240)*(1-disc(PIV,29))*(1-armpoly)
CRANK=bright*(1-plate_zone)*(1-rect(556,1095,603,1180))
CRANK=np.maximum(CRANK*((xx>690)|(armpoly>0)|(disc(PIV,29)>0)).astype(np.float32),disc(PIV,28))
CRANK0=big(fill(cv2.morphologyEx(CRANK.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))))
CRANK=np.maximum(grab(PL,CRANK0,cv2.dilate(CRANK0.astype(np.uint8),np.ones((31,31),np.uint8))*(1-plate_zone).astype(np.uint8)*(1-rect(540,1090,603,1180)).astype(np.uint8)),disc(PIV,28))
# ---------------- tap: the two arms of the cross handle turn about the hub; the hub stays
TAPC=(412.,1441.)
arms=((L>55)&(PL[...,0]>PL[...,2]+30)).astype(np.float32)*rect(320,1414,502,1472)*(1-disc(TAPC,25))*(1-rect(386,1400,440,1480))
TAP0=fill(cv2.morphologyEx(arms.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)))
TAP=fill(cv2.morphologyEx(((L>38)&(PL[...,0]>PL[...,2]+18)).astype(np.uint8)*cv2.dilate(TAP0.astype(np.uint8),np.ones((9,9),np.uint8)),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)))*(1-disc(TAPC,23))*(1-rect(388,1400,438,1480))
# ---------------- underlay: the plate with every moving shape removed (wall rebuilt), cell from E3
def shadowed(m,dx,dy,k): return cv2.dilate(np.maximum(m,np.roll(np.roll(m,dy,0),dx,1)),np.ones((k,k),np.uint8))
moving=np.maximum.reduce([shadowed(HAND,-4,10,11),cv2.dilate(ROD,np.ones((7,7),np.uint8)),
                          shadowed(CRANK,-14,18,15),shadowed(TAP,-3,8,9)])
moving=moving*(1-BRACK)
p8=np.clip(PL,0,255).astype(np.uint8)
inp=cv2.inpaint(p8,moving.astype(np.uint8),11,cv2.INPAINT_TELEA).astype(np.float32)
grain=(PL-cv2.GaussianBlur(PL,(0,0),2.5))[1250:1500,560:860]
reps=np.tile(grain,(H//grain.shape[0]+1,W//grain.shape[1]+1,1))[:H,:W]
UNDER=PL*(1-moving[...,None])+(inp+reps*0.85)*moving[...,None]
# the pipe column behind the tap arms is brass, not wall: copy it down from the rows above the handle
col=PL[1396:1412,384:442].mean(0,keepdims=True)
hubm=disc(TAPC,24)
for y in range(1412,1472): UNDER[y,384:442]=UNDER[y,384:442]*0.25+col[0]*0.75
UNDER=UNDER*(1-hubm[...,None])+PL*hubm[...,None]                      # the knob stays
# the wall's grain runs vertically: rebuild the fist's and the arm's area from the same columns higher up,
# tone-corrected by the ratio of heavy blurs, so no dark ghost of the old shadow is left
def column_copy(U,m,dy):
    keep=(1-cv2.dilate(m.astype(np.uint8),np.ones((9,9),np.uint8))).astype(np.float32)
    Bw=cv2.GaussianBlur(PL*keep[...,None],(0,0),30)/(cv2.GaussianBlur(keep,(0,0),30)[...,None]+1e-3)   # wall tone without the fist
    B=cv2.GaussianBlur(PL,(0,0),30)
    ys,xs=np.where(m>0); src=np.clip(ys+dy,0,H-1)
    U[ys,xs]=PL[src,xs]*(Bw[ys,xs]+4)/(B[src,xs]+4)
    return U
PLATE=rect(567,1148,714,1237)
sh_=np.maximum.reduce([np.roll(np.roll(CRANK,dy,0),dx,1) for dx,dy in ((0,0),(-8,14),(-16,28),(-22,42))])
cm=cv2.dilate(sh_,np.ones((15,15),np.uint8))*(1-rect(556,1095,604,1240))*(1-PLATE)*(xx>598)*(yy<1245)
cm=np.maximum(cm*(1-disc(PIV,30)),0)
U2=column_copy(PL.copy(),cm,-190)
# the shadow itself was part of the old picture: lighten the rebuilt area to the wall's level around it
ring_=cv2.dilate(cm.astype(np.uint8),np.ones((41,41),np.uint8))-cv2.dilate(cm.astype(np.uint8),np.ones((15,15),np.uint8))
cms=soft(cm,2.5)[...,None]; UNDER=UNDER*(1-cms)+U2*cms
# the base plate under the arm: brass, rebuilt from the plate around it, not wall
pm=(cv2.dilate(CRANK.astype(np.uint8),np.ones((15,15),np.uint8))*PLATE.astype(np.uint8))*(1-disc(PIV,27)).astype(np.uint8)
pin=cv2.inpaint(np.clip(PL,0,255).astype(np.uint8),pm,9,cv2.INPAINT_TELEA).astype(np.float32)
pgrain=(PL-cv2.GaussianBlur(PL,(0,0),2))[1200:1232,575:610]
pt=np.tile(pgrain,(H//pgrain.shape[0]+1,W//pgrain.shape[1]+1,1))[:H,:W]
pms=soft(pm,1.2)[...,None]; UNDER=UNDER*(1-pms)+(pin+pt*0.8)*pms
# the pointer's recess: one smooth dark back, the old hand and its shadow gone
rec=rect(486,410,668,474)
rb=cv2.inpaint(np.clip(PL,0,255).astype(np.uint8),(rec*1).astype(np.uint8),15,cv2.INPAINT_TELEA).astype(np.float32)
rb=cv2.GaussianBlur(rb,(0,0),6)+reps*0.5
rs=soft(rec*(1-rect(486,410,668,414))*(1-rect(486,470,668,474)),1.5)[...,None]
keep_rod=soft(ROD,1.0)[...,None]
UNDER=UNDER*(1-rs)+rb*rs
cs=soft(CELLR,1.0)[...,None]
UNDER=UNDER*(1-cs)+EMPTY*cs
np.savez_compressed('build/stageA.npz',PL=PL.astype(np.uint8),UNDER=np.clip(UNDER,0,255).astype(np.uint8),CELL=CELL.astype(np.uint8),
    EMPTY=EMPTY.astype(np.uint8),BR=BR,LAT=LAT,RING=RING,HAND=HAND,ROD=ROD,CRANK=CRANK,TAP=TAP,CELLR=CELLR,F10=F[9].astype(np.uint8))
dbg=PL.copy()
for m,c in ((LAT,(0,255,255)),(HAND,(255,0,255)),(ROD,(0,255,0)),(CRANK,(255,128,0)),(TAP,(0,128,255)),(BR*0.6,(255,0,0)),(RING*0.5,(255,255,0))):
    dbg=dbg*(1-0.55*m[...,None])+np.array(c,np.float32)*0.55*m[...,None]
cv2.imwrite('build/dbg_masks.jpg',cv2.cvtColor(np.clip(dbg,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,90])
cv2.imwrite('build/dbg_under.jpg',cv2.cvtColor(np.clip(UNDER,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,90])
print('masks px: lat',int(LAT.sum()),'hand',int(HAND.sum()),'rod',int(ROD.sum()),'crank',int(CRANK.sum()),'tap',int(TAP.sum()),'brain',int(BR.sum()))
