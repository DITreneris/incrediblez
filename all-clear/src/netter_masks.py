"""Net-guard masks for the sigh edit and keys 12-15: traced outline as GrabCut prior (as for key 06)."""
import cv2,numpy as np,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=lambda p:os.path.join(R,p)
def T(pts): return (np.array(pts,np.float32)*1.5+(150,740)).astype(np.int32)
READY=dict(poly=[(108,48),(140,30),(192,30),(200,62),(218,85),(236,102),(240,125),(262,146),(262,156),(230,160),(238,200),(244,262),(240,282),(256,302),(212,304),(208,262),(196,240),(176,244),(164,282),(146,304),(102,304),(118,282),(124,240),(128,200),(118,165),(110,150),(122,104),(112,86),(104,62)],
           ell=((76,166),(34,42)),line=((100,152),(236,150)))
SIGH=dict(poly=[(98,72),(128,22),(178,24),(188,52),(214,86),(236,120),(238,170),(244,205),(246,250),(258,296),(226,300),(222,262),(200,232),(176,236),(164,262),(162,298),(126,298),(132,262),(136,226),(130,190),(128,150),(124,120),(112,96)],
          ell=((80,292),(45,22)),line=((205,185),(100,285)))
def mask(img,spec):
    H,W=img.shape[:2]; pr=np.zeros((H,W),np.uint8); cv2.fillPoly(pr,[T(spec['poly'])],1)
    (cx,cy),(ax,ay)=spec['ell']; cv2.ellipse(pr,(int(150+cx*1.5),int(740+cy*1.5)),(int(ax*1.5),int(ay*1.5)),0,0,360,1,-1)
    (x0,y0),(x1,y1)=spec['line']; cv2.line(pr,(int(150+x0*1.5),int(740+y0*1.5)),(int(150+x1*1.5),int(740+y1*1.5)),1,9)
    gm=np.full((H,W),cv2.GC_BGD,np.uint8)
    gm[cv2.dilate(pr,np.ones((25,25),np.uint8))>0]=cv2.GC_PR_BGD; gm[pr>0]=cv2.GC_PR_FGD; gm[cv2.erode(pr,np.ones((17,17),np.uint8))>0]=cv2.GC_FGD
    b=np.zeros((1,65)); f=np.zeros((1,65)); cv2.grabCut(img,gm,None,b,f,6,cv2.GC_INIT_WITH_MASK)
    m=((gm==1)|(gm==3)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m); return np.isin(lab,[i for i in range(1,n) if st[i,4]>1500]).astype(np.uint8)
for name,path,spec in (('17','build/net_sigh_A.png',SIGH),('12','sources/inv_12.png',READY),('13','sources/inv_13.png',READY),('14','sources/inv_14.png',READY),('15','sources/inv_15.png',READY)):
    m=mask(cv2.imread(P(path)),spec); cv2.imwrite(P(f'build/netter_k{name}.png'),m*255); print(name,m.sum())
