import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
out=sys.argv[1]; P=sys.argv[2:]
ims=[Image.open(p).convert("RGB") for p in P]
# clean plate: median of the four empty frames 09-12
plate=np.median(np.stack([np.asarray(ims[i],np.float32) for i in (8,9,10,11)]),0).astype(np.uint8)
Image.fromarray(plate).resize((540,960),Image.LANCZOS).save(out+"/plate_v0_540.png")
tw,th=270,480; pad=6; lab=26
W=8*(tw+pad)+pad; H=2*(th+lab+pad)+pad
sheet=Image.new("RGB",(W,H),(24,20,16)); d=ImageDraw.Draw(sheet)
try: f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",17)
except: f=ImageFont.load_default()
cl=["A FEED"]*4+["B GULP"]*2+["C DESCENT"]*2+["D MACHINE"]*4+["E RETURN"]*4
for i,im in enumerate(ims):
    x=pad+(i%8)*(tw+pad); y=pad+(i//8)*(th+lab+pad)
    sheet.paste(im.resize((tw,th),Image.LANCZOS),(x,y+lab))
    d.text((x+2,y+3),"IMG_%02d  %s"%(i+1,cl[i]),fill=(232,200,140),font=f)
sheet.save(out+"/contact_sheet_16.jpg", quality=86)
# the action zone at full size: bowl+mouth+tube for 4 key frames
keys=[0,4,5,7]; crop=(120,200,760,860)
z=Image.new("RGB",(4*640+5*pad,660+2*pad),(24,20,16))
for k,i in enumerate(keys): z.paste(ims[i].crop(crop),(pad+k*(640+pad),pad))
z.resize((z.width//2,z.height//2),Image.LANCZOS).save(out+"/action_zone_01_05_06_08.png")
print(sheet.size)
