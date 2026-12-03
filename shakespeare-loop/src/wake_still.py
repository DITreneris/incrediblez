import os, sys, numpy as np
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fonts", "Cinzel.ttf")
from PIL import Image, ImageDraw, ImageFont, ImageFilter
new=Image.open(sys.argv[1]).convert("RGB").resize((1080,1920),Image.LANCZOS)
P=[Image.open(p).convert("RGB") for p in sys.argv[2:6]]
plate=np.median(np.stack([np.asarray(p,np.float32) for p in P]),0)
n=np.asarray(new,np.float32)
# register on still structure (collar + chair posts + robe shoulders)
box=(250,400,900,700); best=None
for dy in range(-14,15):
    for dx in range(-14,15):
        s=np.roll(np.roll(n,dy,0),dx,1)
        e=np.abs(s[box[1]:box[3],box[0]:box[2]]-plate[box[1]:box[3],box[0]:box[2]]).mean()
        if best is None or e<best[0]: best=(e,dx,dy)
e,dx,dy=best; print("registration shift dx %d dy %d, residual %.2f"%(dx,dy,e))
n=np.roll(np.roll(n,dy,0),dx,1)
# soft masks: the head (eyes, brow, jaw) and the chest (glow)
m=Image.new("L",(1080,1920),0); d=ImageDraw.Draw(m)
d.ellipse((440,95,790,440),fill=255)          # head
d.ellipse((330,430,810,1110),fill=255)        # chest cavity + tube + glow
m=np.asarray(m.filter(ImageFilter.GaussianBlur(26)),np.float32)[...,None]/255
wake=plate*(1-m)+n*m
Image.fromarray(wake.astype(np.uint8)).save("sl_wake_full_1080.png")
def frame(a,title=True):
    im=Image.fromarray(a.astype(np.uint8)).crop((90,0,810,1280)).resize((1080,1920),Image.LANCZOS)
    if title:
        d=ImageDraw.Draw(im)
        try:
            f1=ImageFont.truetype(FONT,40); f2=ImageFont.truetype(FONT,86); f3=ImageFont.truetype(FONT,22)
            for f in (f1,f2,f3):
                try: f.set_variation_by_name("Bold")
                except Exception: pass
        except Exception:
            p="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; f1=ImageFont.truetype(p,36); f2=ImageFont.truetype(p,76); f3=ImageFont.truetype(p,20)
        gold=(214,178,104); x=70
        for t,f,y in (("SELF-MADE",f1,58),("MAN",f2,96),("PROMPTANATOMY.APP",f3,196)):
            d.text((x+2,y+2),t,font=f,fill=(20,14,8)); d.text((x,y),t,font=f,fill=gold if f is not f3 else (190,165,120))
    return im
a=frame(plate); b=frame(wake)
a.save("sl_still_machine_1080.png"); b.save("sl_still_wake_1080.png")
pair=Image.new("RGB",(1090,960),(20,16,12)); pair.paste(a.resize((540,960),Image.LANCZOS),(0,0)); pair.paste(b.resize((540,960),Image.LANCZOS),(550,0)); pair.save("sl_pair_540.png")
ph=Image.new("RGB",(550,480),(20,16,12)); ph.paste(a.resize((270,480),Image.LANCZOS),(0,0)); ph.paste(b.resize((270,480),Image.LANCZOS),(280,0)); ph.save("sl_pair_phone_270.png")
