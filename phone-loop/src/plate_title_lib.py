import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import os
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fonts", "Cinzel.ttf")
def maker_plate(img,box=(435,908,605,952),text="PROMPT ANATOMY",glow=0.0):
    """One asset for every frame. glow=1 draws the same plate lit by the boiler: only the light differs."""
    S=4; x0,y0,x1,y1=box; w,h=(x1-x0)*S,(y1-y0)*S; r=np.random.default_rng(31)
    yy_,xx_=np.mgrid[0:h,0:w].astype(np.float32)
    base=np.array([106,80,40],np.float32)*(0.80+0.34*(1-yy_/h))[...,None]             # dark aged brass, lit from above
    tex=cv2.GaussianBlur(r.uniform(0,1,(h,w)).astype(np.float32),(0,0),S*1.4); tex=(tex-tex.min())/(tex.max()-tex.min())
    base*=(0.80+0.40*tex)[...,None]
    pat=cv2.GaussianBlur(r.uniform(0,1,(h,w)).astype(np.float32),(0,0),S*5); pat=np.clip((pat-pat.mean())*11,0,1)
    edge_d=np.minimum.reduce([xx_,yy_,w-1-xx_,h-1-yy_])/float(S); pat=np.clip(pat+np.clip(1-edge_d/7,0,1)*0.55,0,1)[...,None]   # oxidation gathers at the edges
    base=base*(1-0.42*pat)+np.array([58,70,54],np.float32)*0.42*pat
    P=Image.fromarray(base.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(P)
    for _ in range(26):                                                                # fine scratches
        sx,sy=r.uniform(0,w),r.uniform(0,h); ang=r.normal(0.15,0.5); L=r.uniform(8,46)*S; c=int(r.choice([178,60]))
        d.line([(sx,sy),(sx+L*np.cos(ang),sy+L*np.sin(ang))],fill=(c,int(c*0.8),int(c*0.45)),width=1)
    # worn bevel: light on the upper and left edge, dark on the lower and right
    d.rounded_rectangle((0,0,w-1,h-1),radius=3*S,outline=(34,24,10),width=S)
    d.line([(3*S,S*1.4),(w-3*S,S*1.4)],fill=(188,156,94),width=max(1,S//2)); d.line([(S*1.4,3*S),(S*1.4,h-3*S)],fill=(160,130,76),width=max(1,S//2))
    d.rounded_rectangle((3.2*S,3.2*S,w-3.2*S-1,h-3.2*S-1),radius=2*S,outline=(52,37,16),width=max(1,S//2))
    for cx in (8*S,w-8*S):                                                             # two screws, slotted
        cy=h//2; d.ellipse((cx-3*S,cy-3*S,cx+3*S,cy+3*S),fill=(84,64,32),outline=(30,20,8)); d.ellipse((cx-2.2*S,cy-2.5*S,cx+1.0*S,cy+0.4*S),fill=(168,140,86))
        d.line([(cx-2.2*S,cy+1.2*S),(cx+2.2*S,cy-1.2*S)],fill=(30,20,8),width=max(1,S//2))
    fs=10.8
    while True:                                                                        # COLD CALL: shrink the cut letters until they clear both screws
        f=ImageFont.truetype(FONT,int(fs*S))
        try: f.set_variation_by_name("Bold")
        except Exception: pass
        TR=1.17; adv=lambda ch: d.textlength('N',font=f)*0.95 if ch==' ' else d.textlength(ch,font=f)*TR
        tw=sum(adv(ch) for ch in text)
        if tw<=w-26*S or fs<7: break
        fs-=0.3
    x=(w-tw)/2+S; ty=h/2-7.4*S*fs/10.8
    def word(dx,dy,col):
        xx2=x
        for ch in text: d.text((xx2+dx,ty+dy),ch,font=f,fill=col); xx2+=adv(ch)
    lip=(232,150,60) if glow>0 else (190,160,100)                                      # the lower lip of each cut catches the light
    word(S*0.8,S*0.8,lip); word(-S*0.5,-S*0.5,(20,13,5)); word(0,0,(38,26,11))          # recessed: shadow under the upper edge, light on the lower
    p=np.asarray(P.resize((x1-x0,y1-y0),Image.LANCZOS),np.float32)
    if glow>0:                                                                         # the boiler's light: amber, strongest toward the seam above
        gy=np.linspace(1.0,0.55,y1-y0,dtype=np.float32)[:,None,None]
        p=np.clip(p*(1+glow*np.array([0.62,0.26,-0.08],np.float32)*gy)+glow*np.array([26,9,0],np.float32)*gy,0,255)
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),radius=3*S,fill=255)
    m=(np.asarray(m.resize((x1-x0,y1-y0),Image.LANCZOS),np.float32)/255)[...,None]
    out=img.copy()
    sh=np.zeros(img.shape[:2],np.float32); sh[y0+3:y1+4,x0+2:x1+3]=1; sh=cv2.GaussianBlur(sh,(0,0),3)[...,None]*0.42
    out*=(1-sh); out[y0:y1,x0:x1]=out[y0:y1,x0:x1]*(1-m)+p*m
    return out

def font(size,w="Bold"):
    f=ImageFont.truetype(FONT,size)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f

def tracked(d,xy,text,f,fill,track):
    x,y=xy
    for ch in text:
        d.text((x,y),ch,font=f,fill=fill); x+=d.textlength(ch,font=f)*(1+track) if ch!=" " else d.textlength("n",font=f)*0.7
    return x
