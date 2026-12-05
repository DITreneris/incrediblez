"""The still board: frame 0 at full size with the title, the same at phone size, the four faces, the two guard poses,
the jar at three levels, the spider grown and darkened."""
import os,sys,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import look as L
from PIL import Image
f0=L.finish(L.spider(L.PLATE.copy(),*L.SP_HOME,scale=1.3))
Image.fromarray(f0.astype(np.uint8)).save('build/still_frame0.png')
print('spider box',L.SP_BOX,'foot',L.SP_FOOT,'title box',L.TBOX)
def lab(a,t):
    a=np.ascontiguousarray(a.clip(0,255).astype(np.uint8)); cv2.putText(a,t,(8,34),cv2.FONT_HERSHEY_SIMPLEX,1.0,(255,255,255),2); return a
faces=[lab(L.face(L.PLATE,w)[260:640,330:700].copy(),w) for w in ('terror','right','up','relief')]
g=[lab(L.guards(L.PLATE,p)[840:1040,320:710].copy(),p[0]) for p in (('stand',)*3,('lunge',)*3)]
j=[lab(cv2.resize(L.jar(L.PLATE,v)[1050:1160,430:600],None,fx=2,fy=2),'jar %.0f%%'%(v*100)) for v in (1,.5,0)]
sp=[lab(cv2.resize(L.spider(L.PLATE.copy(),*L.SP_HOME,scale=s)[1060:1170,800:990] if s else L.F[1][1060:1170,800:990],None,fx=2,fy=2),'spider x%.1f'%s if s else 'painted') for s in (0,1.3)]
row=lambda xs,h: np.hstack([cv2.resize(x,(int(x.shape[1]*h/x.shape[0]),h)) for x in xs])
pb=L.finish(L.PLATE.copy())[960:1070,170:380]
board=[row(faces,300),row(g+sp,220),row(j+[lab(cv2.resize(pb,None,fx=2,fy=2),'maker plate')],220)]
wd=max(b.shape[1] for b in board); board=np.vstack([np.pad(b,((0,8),(0,wd-b.shape[1]),(0,0))) for b in board])
Image.fromarray(board.clip(0,255).astype(np.uint8)).save('build/still_parts.jpg',quality=88)
# phone size and the grid crops
ph=cv2.resize(f0,(270,480),interpolation=cv2.INTER_AREA); big=cv2.resize(f0,(540,960),interpolation=cv2.INTER_AREA).copy()
for y0,y1,c in ((240,1680,(255,80,80)),(285,1635,(80,160,255))): cv2.rectangle(big,(2,y0//2),(537,y1//2),c,2)
side=np.vstack([cv2.resize(ph,(540,960),interpolation=cv2.INTER_NEAREST)])
Image.fromarray(np.hstack([big,side]).clip(0,255).astype(np.uint8)).save('build/still_phone.jpg',quality=88)
