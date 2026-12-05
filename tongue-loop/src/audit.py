"""Motion audit on the rendered frames (rules §8, checklist 13): step per frame at 266 px, the join, near-still
share per bar, and the seam close-up. Writes board strips: one per bar at 10 fps."""
import os, sys, glob, numpy as np, cv2
from PIL import Image, ImageDraw
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
fs=sorted(glob.glob('build/frames/f*.png')); N=len(fs)
assert N==225, N
newest=max(os.path.getmtime(p) for p in glob.glob('src/*.py') if not p.endswith(('audit.py','render.py')))
stale=[f for f in fs if os.path.getmtime(f)<newest]
small=[cv2.resize(np.asarray(Image.open(f).convert('RGB')).astype(np.float32),(266,473),interpolation=cv2.INTER_AREA) for f in fs]
st=np.array([np.abs(small[(i+1)%N]-small[i]).mean() for i in range(N)])
join=st[-1]; inner=st[:-1]
print('frames %d, stale %d' % (N,len(stale)))
print('join %.3f  median %.3f  p80 %.3f  worst %.3f (at %d)' % (join,np.median(inner),np.percentile(inner,80),inner.max(),inner.argmax()))
near=st<0.15
print('near-still (step<0.15): %d of %d;' % (near.sum(),N), ' bars:', ' / '.join('%d' % near[b*45:(b+1)*45].sum() for b in range(5)))
for b in range(5):
    tiles=[Image.open(fs[k]).resize((216,384),Image.LANCZOS) for k in range(b*45,(b+1)*45,3)]
    sh=Image.new('RGB',(8*216+7*6,2*384+6+2*20),(16,12,10)); d=ImageDraw.Draw(sh)
    for i,t in enumerate(tiles):
        x=(i%8)*(222); y=(i//8)*(404)+20; sh.paste(t,(x,y)); d.text((x+4,y-16),str(b*45+i*3),fill=(255,230,120))
    sh.save(f'board/strip_bar{b+1}_v1.jpg',quality=85)
