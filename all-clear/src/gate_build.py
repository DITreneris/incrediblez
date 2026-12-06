"""One gate, one lever, one netter pose, one germ: cut once from key 06 (gate/lever/netter) and key 12 (germ)."""
import cv2,numpy as np,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=lambda p:os.path.join(R,p)
K6=cv2.imread(P('sources/inv_06.png')); K12=cv2.imread(P('sources/inv_12.png')); H,W=K6.shape[:2]
BARS=[151,204,257,309,360,411,461]; HW=7
TOP0,TOP1=644,673; BOT0,BOT1=1138,1167; X0,X1=96,506
def soft(m,s=1.0): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
# ---- netter of key 06 (in front of the gate) by GrabCut -------------------------------------------------------
poly=np.array([(338,556),(350,528),(385,518),(434,528),(420,560),(415,585),(450,598),(492,620),(507,642),(514,670),(492,702),(472,706),(472,760),(482,800),(467,832),(472,872),(498,935),(482,948),(443,942),(447,882),(418,842),(397,872),(383,942),(328,948),(345,880),(350,832),(338,800),(328,760),(324,720),(320,662),(335,620),(360,600),(376,586),(366,570)],np.int32)+(0,250)
gm=np.full((H,W),cv2.GC_BGD,np.uint8)
pr=np.zeros((H,W),np.uint8); cv2.fillPoly(pr,[poly],1)
cv2.ellipse(pr,(294,1162),(42,46),-8,0,360,1,-1); cv2.line(pr,(334,1022),(300,1122),1,9)   # the net and its handle
gm[cv2.dilate(pr,np.ones((25,25),np.uint8))>0]=cv2.GC_PR_BGD; gm[pr>0]=cv2.GC_PR_FGD; gm[cv2.erode(pr,np.ones((17,17),np.uint8))>0]=cv2.GC_FGD
bgd=np.zeros((1,65),np.float64); fgd=np.zeros((1,65),np.float64)
cv2.grabCut(K6,gm,None,bgd,fgd,6,cv2.GC_INIT_WITH_MASK)
net=((gm==1)|(gm==3)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(net); net=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
net=cv2.morphologyEx(net,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
cv2.imwrite(P('build/netter6.png'),net*255)
# ---- the gate as a layer: the rest-state gate of keys 01-05 and 13-15, built from the locked plate ---------------
PL=cv2.imread(P('build/plate_median.png'))
GBARS=[152,205,256,306,361,414,464]; GHW=6; RT0,RT1=675,717; BEND=1177
lay=np.zeros((H,W,3),np.float32); al=np.zeros((H,W),np.float32)
lay[RT0:RT1,93:513]=PL[RT0:RT1,93:513]; al[RT0:RT1,93:513]=1                       # top rail
def column(cx,hw,end_piece=True):
    piece=PL[RT1:790,cx-hw-3:cx+hw+4].astype(np.float32); L=piece.shape[0]; y=RT1
    stop=1110 if end_piece else BEND
    while y<stop:
        h=min(L,stop-y)
        if y==RT1: lay[y:y+h,cx-hw-3:cx+hw+4]=piece[:h]
        else:
            w=np.ones((h,1,1),np.float32); w[:min(10,h)]=np.linspace(0,1,10)[:min(10,h),None,None]
            lay[y:y+h,cx-hw-3:cx+hw+4]=lay[y:y+h,cx-hw-3:cx+hw+4]*(1-w)+piece[:h]*w
        y+=L-10
    if end_piece:
        e=PL[1080:BEND,414-hw-3:414+hw+4].astype(np.float32); e*=lay[1060:1080,cx-hw-3:cx+hw+4].mean()/max(e[:20].mean(),1)
        w=np.ones((BEND-1080,1,1),np.float32); w[:30]=np.linspace(0,1,30)[:,None,None]
        lay[1080:BEND,cx-hw-3:cx+hw+4]=lay[1080:BEND,cx-hw-3:cx+hw+4]*(1-w)+e*w
    m=np.zeros((H,W),np.float32); m[RT1:BEND-3,cx-hw:cx+hw+1]=1; cv2.ellipse(m,(cx,BEND-5),(hw,4),0,0,180,1,-1)
    al[:]=np.maximum(al,soft(m,1.0))
for cx in GBARS: column(cx,GHW)
column(100,7,False); column(505,7,False)                                              # the gate's own side pieces
irn=lambda y0,y1,x0,x1:(lambda hs:((hs[...,1]<175)|(hs[...,2]<60)))(cv2.cvtColor(PL[y0:y1,x0:x1],cv2.COLOR_BGR2HSV))
rg=irn(632,RT0,246,318).astype(np.uint8); rg=cv2.morphologyEx(rg,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
lay[632:RT0,246:318]=np.where(rg[...,None]>0,PL[632:RT0,246:318],lay[632:RT0,246:318]); al[632:RT0,246:318]=np.maximum(al[632:RT0,246:318],rg)
al=np.clip(al,0,1)
np.save(P('build/gate_layer.npy'),np.dstack([lay,al]).astype(np.float16))
hsC=cv2.cvtColor(PL[326:634,258:306],cv2.COLOR_BGR2HSV).astype(int)
cmask=(((hsC[...,2]<150)&(hsC[...,1]<165))|((hsC[...,0]>=9)&(hsC[...,0]<=28)&(hsC[...,2]<200))).astype(np.uint8)
ch=np.zeros((H,W),np.float32); cmask=cmask; cmask=cv2.morphologyEx(cmask,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
ch[326:634,258:306]=cmask; ch=soft(ch,0.8)
np.save(P('build/chain_layer.npy'),np.dstack([PL.astype(np.float32),ch]).astype(np.float16))
hs=cv2.cvtColor(K6,cv2.COLOR_BGR2HSV)
# ---- the lever: cut, turned about its bolt in the animation; the bracket stays in front ---------------------------
top=[(258,318),(292,326),(330,350),(380,373),(430,398),(480,428),(530,448),(595,490),(650,515),(704,538)]
bot=[(704,572),(698,590),(668,592),(640,560),(590,534),(530,505),(480,482),(430,457),(380,430),(330,400),(298,382),(282,368),(258,370)]
lv=np.zeros((H,W),np.uint8); cv2.fillPoly(lv,[np.array(top+bot,np.int32)],255)
br=np.zeros((H,W),np.uint8); cv2.fillPoly(br,[np.array([(500,440),(520,428),(552,428),(572,440),(580,500),(600,505),(600,565),(465,565),(465,505),(495,500)],np.int32)],255)
np.save(P('build/lever.npy'),np.dstack([K6.astype(np.float32),soft(lv>0,0.8)]).astype(np.float16))
cv2.imwrite(P('build/bracket.png'),(soft(br>0,0.8)*255).astype(np.uint8))
# ---- the background behind it all: key 06 without gate, chain, lever, lever rope and its germ --------------------
rmv=np.zeros((H,W),np.uint8)
rmv[TOP0-3:TOP1+3,X0-9:X1+7]=255; rmv[BOT0-3:BOT1+4,X0-9:X1+7]=255; rmv[TOP0:BOT1,86:108]=255; rmv[TOP0:BOT1,486:512]=255
for bx in BARS: rmv[TOP1:BOT0,bx-HW-3:bx+HW+4]=255
rmv[588:678,246:320]=255; rmv[322:604,258:305]=255
rmv|=cv2.dilate(lv,np.ones((11,11),np.uint8))
rope=np.zeros((H,W),np.uint8); cv2.line(rope,(672,532),(838,764),255,20); rmv|=rope
g6=np.zeros((H,W),np.uint8); hh=hs.astype(int)
gg=((hh[...,0]>=19)&(hh[...,0]<=36)&(hh[...,1]>110)&(hh[...,2]>100)); gg[:1030]=0; gg[1175:]=0; gg[:,:110]=0; gg[:,260:]=0
rmv|=cv2.dilate(gg.astype(np.uint8)*255,np.ones((49,49),np.uint8))
rmv[net>0]=0; rmv=cv2.bitwise_and(rmv,cv2.bitwise_not(br))
K7=cv2.imread(P('sources/inv_07.png')).astype(np.float32); K4=cv2.imread(P('sources/inv_04.png')).astype(np.float32)
src=K6.astype(np.float32).copy()
K7*=K6.mean()/K7.mean(); K4*=K6.mean()/K4.mean()
lvh=(cv2.dilate(lv,np.ones((11,11),np.uint8))>0)&(br==0)
M7=cv2.getRotationMatrix2D((535,475),-18.0,1.0)
lev7=cv2.dilate((cv2.warpAffine(lv,M7,(W,H))>0).astype(np.uint8),np.ones((15,15),np.uint8))>0
free7=lvh&~lev7; free7[:,250:318]=False
src[free7]=K7[free7]
def vfill(img,hole,gap=4):
    """fill a hole column by column with the rows just above it (walls, posts and tunnel run downwards)"""
    out=img.copy(); hh=hole.copy()
    for x in np.nonzero(hh.any(0))[0]:
        col=hh[:,x]; y=0
        while y<len(col):
            if col[y]:
                y1=y
                while y1<len(col) and col[y1]: y1+=1
                n=y1-y; s0=max(0,y-n-gap)
                out[y:y1,x]=img[s0:s0+n,x] if s0+n<=y else img[s0:y,x].repeat(int(np.ceil(n/max(1,y-s0))),0)[:n]
                y=y1
            else: y+=1
    return out
gh=cv2.dilate(gg.astype(np.uint8),np.ones((49,49),np.uint8))>0
src[gh]=K4[gh]
fill=rmv.copy(); fill[free7]=0
fill[gh]=0; 
for bx in BARS: fill[1030:1175,bx-HW-3:bx+HW+4][gh[1030:1175,bx-HW-3:bx+HW+4]]=255   # K4's own bars sit on the same columns
# bars: thin, filled sideways; rails, ring, chain and the rest of the lever: copied down from above
barm=np.zeros((H,W),bool)
for bx in BARS: barm[TOP1:BOT0,bx-HW-3:bx+HW+4]=True
barm|=np.zeros((H,W),bool); barm[TOP0:BOT1,86:108]=True; barm[TOP0:BOT1,486:512]=True
chm=np.zeros((H,W),bool); chm[322:648,246:320]=True
vert=(fill>0)&~barm&~chm
src=vfill(src,vert)
src=cv2.inpaint(np.clip(src,0,255).astype(np.uint8),((fill>0)&(barm|chm)).astype(np.uint8)*255,7,cv2.INPAINT_TELEA).astype(np.float32)
sm=cv2.GaussianBlur(src,(0,0),2.0); edge=cv2.GaussianBlur(vert.astype(np.float32),(0,0),2)[...,None]; edge=np.clip(edge*(1-edge)*4,0,1)
bg=np.clip(src*(1-edge)+sm*edge,0,255).astype(np.uint8)
cv2.imwrite(P('build/gate_bg.png'),bg); cv2.imwrite(P('build/gate_rmv.png'),rmv)
# ---- germ sprite from key 12 (the frame-0 germ, inside at the gate) -----------------------------------------------
h12=cv2.cvtColor(K12,cv2.COLOR_BGR2HSV).astype(int)
g=((h12[...,0]>=19)&(h12[...,0]<=36)&(h12[...,1]>110)&(h12[...,2]>100)).astype(np.uint8); g[:950]=0; g[1150:]=0; g[:,:60]=0; g[:,300:]=0
g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(g); g=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
g=cv2.dilate(g,np.ones((7,7),np.uint8))
ys,xs=np.nonzero(g); y0,y1,x0,x1=ys.min()-4,ys.max()+5,xs.min()-4,xs.max()+5
np.save(P('build/germ_sprite.npy'),np.dstack([K12[y0:y1,x0:x1].astype(np.float32),soft(g[y0:y1,x0:x1],1.2)]).astype(np.float16))
open(P('build/germ_sprite.txt'),'w').write(f'{x0} {y0}')
print('germ at',x0,y0,x1-x0,y1-y0,'netter px',net.sum())
