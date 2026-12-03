import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
D=sys.argv[1]; TAG=sys.argv[2]
FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fonts", "Cinzel.ttf")
f=ImageFont.truetype(FONT,15)
def fr(c): return Image.open(D+"/f_%03d.png"%c)
def sheet(cs,name,cols,tw,th,box=None):
    rows=(len(cs)+cols-1)//cols; S=Image.new("RGB",(cols*(tw+4)+4,rows*(th+22)+4),(14,11,9)); d=ImageDraw.Draw(S)
    for k,c in enumerate(cs):
        x=4+(k%cols)*(tw+4); y=4+(k//cols)*(th+22); im=fr(c); im=im.crop(box) if box else im
        S.paste(im.resize((tw,th),Image.LANCZOS),(x,y+18)); d.text((x+2,y),"%03d  %.2fs"%(c,c/30),font=f,fill=(232,200,140))
    S.save("build/%s_%s.jpg"%(TAG,name),quality=88)
sheet(list(range(0,225,3)),"strip_10fps",15,176,313)
sheet(list(range(14,38,2)),"throat",6,400,260,(60,300,860,820))
sheet(list(range(36,138,6)),"glass_push",9,216,384)
sheet(list(range(132,180,4)),"steam_wake",6,300,533)
sm=[np.asarray(fr(c).resize((266,266),Image.LANCZOS),np.float32) for c in range(225)]
st=[float(np.abs(sm[i+1]-sm[i]).mean()) for i in range(224)]
print("steps: median %.2f max %.2f (c=%d)  join %.2f"%(np.median(st),max(st),int(np.argmax(st)),float(np.abs(sm[224]-sm[0]).mean())))
