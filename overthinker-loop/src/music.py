"""OVERTHINKER sound: no music. A soft clock tick, and sounds far too big for what happens: the stone's rumble down the
metal rail, one enormous impact, hurried little footsteps, strained grunts, stone grinding over each stair edge, a scrape
and a yelp at the slip, a clank into the top ring, a ridiculously delicate bell, "Finally." and then, over the seam,
"But what if...". Every sound is on an event of src/timeline.py. Helpers from HOLD THE FORT. Voice lines: src/vox.py."""
import sys, numpy as np, wave
OUT=sys.argv[1] if len(sys.argv)>1 else "."
SR=48000; BEAT=0.5; BAR=1.5; L=7.5; n=int(SR*L); buf=np.zeros((3*n,2),np.float32)
rng=np.random.default_rng(11)
def add(sig,t,pan=0.0,g=1.0):
    """place a mono signal at time t (s) in all three cycles, wrapped"""
    l,r=np.sqrt(0.5*(1-pan)),np.sqrt(0.5*(1+pan))
    for k in range(3):
        i=int(round(t*SR))+k*n; j=min(i+len(sig),3*n)
        if i<3*n: buf[i:j,0]+=sig[:j-i]*l*g; buf[i:j,1]+=sig[:j-i]*r*g
        if i+len(sig)>3*n and k==2: pass
def hz(m): return 440.0*2**((m-69)/12.0)
def env(d,a=0.004,tau=0.25):
    t=np.arange(int(SR*d))/SR; return np.minimum(t/a,1)*np.exp(-t/tau)
def pizz(m,d=0.9,bright=0.5):
    """Karplus-Strong pluck"""
    N=int(SR/hz(m)); x=rng.uniform(-1,1,N).astype(np.float32); out=np.zeros(int(SR*d),np.float32)
    for i in range(len(out)):
        out[i]=x[i%N]; x[i%N]=(bright*x[i%N]+(1-bright)*x[(i+1)%N])*0.996
    return out*env(d,0.002,d/2.5)
def thump(f0=58,d=0.6):
    t=np.arange(int(SR*d))/SR; f=f0*(1+1.2*np.exp(-t/0.02)); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)*np.exp(-t/0.16)+0.25*rng.normal(0,1,len(t))*np.exp(-t/0.006)).astype(np.float32)
def noise(d,lo,hi,tau):
    x=rng.normal(0,1,int(SR*d)); X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X[(f<lo)|(f>hi)]=0
    t=np.arange(len(x))/SR; return (np.fft.irfft(X,len(x))*np.minimum(t/0.01,1)*np.exp(-t/tau)).astype(np.float32)
def clang(d=0.9):
    t=np.arange(int(SR*d))/SR; s=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/tau) for f,a,tau in ((523,1,.22),(1318,.6,.15),(2093,.4,.09),(3410,.25,.06)))
    return (s*np.minimum(t/0.001,1)).astype(np.float32)
def gulp():
    t=np.arange(int(SR*0.22))/SR; f=330*np.exp(-t/0.07)+95; ph=2*np.pi*np.cumsum(f)/SR
    a=np.exp(-((t-0.03)/0.035)**2)+0.7*np.exp(-((t-0.13)/0.03)**2)
    return (np.sin(ph)*a).astype(np.float32)
def tick():
    t=np.arange(int(SR*0.03))/SR; return (np.sin(2*np.pi*2600*t)*np.exp(-t/0.004)).astype(np.float32)
def boom():
    t=np.arange(int(SR*1.4))/SR; f=38+60*np.exp(-t/0.09); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)*np.exp(-t/0.45)*np.minimum(t/0.004,1)).astype(np.float32)
def plink(f0=1250):
    """a drip landing in liquid: a short rising sine bubble"""
    t=np.arange(int(SR*0.12))/SR; f=f0*(1+1.6*(t/0.12)); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)*np.exp(-t/0.03)*np.minimum(t/0.002,1)).astype(np.float32)
def clack():
    """iron lattice hitting its stop"""
    c=clang(0.35)*0.3; c[:int(SR*0.18)]+=0.6*noise(0.18,900,6500,0.025); return c.astype(np.float32)
def scrape(d=0.12):
    x=noise(d,1500,7000,1.0); t=np.arange(len(x))/SR; return (x*np.minimum(t/0.01,1)*np.minimum((d-t)/0.01,1)).astype(np.float32)
def ratchet(n_=6,dt=0.035):
    out=np.zeros(int(SR*(n_*dt+0.05)),np.float32); tk=tick()
    for k in range(n_): i=int(k*dt*SR); out[i:i+len(tk)]+=tk*(0.7+0.3*rng.uniform())
    return out
def pour(d=1.1):
    """liquid into a stone bowl: band noise with a gurgle, ending in drops"""
    x=noise(d,300,4000,10.0); t=np.arange(len(x))/SR
    am=(0.75+0.25*np.sin(2*np.pi*7*t+2*np.sin(2*np.pi*1.3*t)))*np.minimum(t/0.02,1)*np.clip((d-t)/0.35,0,1)
    return (x*am).astype(np.float32)
def sigh():
    """a breath out, low and soft"""
    t=np.arange(int(SR*0.9))/SR; x=noise(0.9,180,1400,10.0)
    return (x*np.sin(np.pi*np.clip(t/0.9,0,1))**1.5).astype(np.float32)
F=1/30.0
_pz={}
def pz(m,d=0.5,br=0.6):
    k=(m,d,br)
    if k not in _pz: _pz[k]=pizz(m,d,br)
    return _pz[k]
def bassoon(m,d=0.22,a=0.012,swell=False):
    """a reed: odd-heavy harmonics through a nasal formant near 500 Hz, a breath at the attack"""
    t=np.arange(int(SR*(d+0.06)))/SR; f=hz(m)*(1+0.004*np.sin(2*np.pi*5.5*t)); ph=2*np.pi*np.cumsum(f)/SR; x=np.zeros_like(t)
    for h in range(1,14):
        fh=hz(m)*h; amp=(1.0 if h%2 else 0.55)/h**0.6*np.exp(-((np.log(fh)-np.log(500))/0.75)**2)
        if fh<9000: x+=amp*np.sin(h*ph)
    e=np.minimum(t/a,1)*np.clip((d-t)/0.05+1,0,1)
    if swell: e=e*(0.35+0.65*np.clip(t/d,0,1))
    br_=noise(len(t)/SR,800,3500,0.03)*0.05
    return ((x/np.abs(x).max())*e+br_).astype(np.float32)
def boing(d=0.75):
    """the lattice springs open: a spring's twang, its pitch wobbling down"""
    t=np.arange(int(SR*d))/SR; f=150*(1+0.5*np.exp(-t/0.12))*(1+0.18*np.sin(2*np.pi*17*t)*np.exp(-t/0.35)); ph=2*np.pi*np.cumsum(f)/SR
    x=np.sin(ph)+0.4*np.sin(2*ph)+0.15*np.sin(3*ph)
    return (x*np.exp(-t/0.3)*np.minimum(t/0.002,1)).astype(np.float32)
def woodblock():
    t=np.arange(int(SR*0.12))/SR
    return ((np.sin(2*np.pi*820*t)+0.6*np.sin(2*np.pi*1340*t))*np.exp(-t/0.022)*np.minimum(t/0.0008,1)).astype(np.float32)


# =================== more helpers ===================
def whistle(f0,f1,d):
    """the pulse up the cord: a rising sine glide with a soft breath"""
    t=np.arange(int(SR*d))/SR; f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR
    return ((np.sin(ph)*0.8+noise(d,1500,6000,10.0)*0.12)*np.sin(np.pi*np.clip(t/d,0,1))**0.7).astype(np.float32)
def whoosh(d,f0,f1):
    x=noise(d,200,9000,10.0); t=np.arange(len(x))/SR; f=f0*(f1/f0)**(t/d)
    y=np.zeros_like(x); a=0.0; z=0.0
    for i in range(len(x)):
        w=2*np.pi*f[i]/SR; a=a+w*(x[i]-a-0.6*z); z=z+w*a; y[i]=z
    return (y/np.abs(y).max()*np.sin(np.pi*np.clip(t/d,0,1))**0.8).astype(np.float32)


import os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import timeline as T, soundfile as _sf
F=1/30.0
VOX=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','build','vox')
def vox(name): s,_=_sf.read(os.path.join(VOX,name+'.wav'),dtype='float32'); return s/np.abs(s).max()
def lp(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(f/fc)**4),len(x)).astype(np.float32)
def rumble(d,f0=3.0,f1=17.0,rise=1.6):
    """a stone ball on a metal rail: low noise that swells, bumping faster and faster, with a thin metal sing on top"""
    t=np.arange(int(SR*d))/SR; u=t/d; x=lp(rng.normal(0,1,len(t)).astype(np.float32),420)
    ph=2*np.pi*np.cumsum(f0+(f1-f0)*u**1.5)/SR; x=x*(0.55+0.45*np.sin(ph))
    sing=np.sin(2*np.pi*(1900+500*u)*t)*0.05*u+lp(rng.normal(0,1,len(t)).astype(np.float32),5000)*0.05*u
    y=(x/np.abs(x).max()+sing)*u**rise; return (y*np.minimum((d-t)/0.01,1)).astype(np.float32)
def grind(d=0.28):
    """stone dragged over a stone edge"""
    t=np.arange(int(SR*d))/SR; x=lp(rng.normal(0,1,len(t)).astype(np.float32),900)*(0.6+0.4*np.sin(2*np.pi*31*t)); x/=np.abs(x).max()
    return (x*np.sin(np.pi*t/d)**0.8).astype(np.float32)
def clunk(): 
    a=thump(84,0.35); c=clack()*0.5; out=np.zeros(max(len(a),len(c)),np.float32); out[:len(a)]+=a; out[:len(c)]+=c; return out
def bell(f0=2637.0,d=1.6):
    """a hotel reception bell: one clean high ding with a long thin tail"""
    t=np.arange(int(SR*d))/SR; s=sum(a*np.sin(2*np.pi*f0*r*t)*np.exp(-t/tau) for r,a,tau in ((1,1,.55),(2.76,.35,.25),(5.4,.15,.12)))
    return (s*np.minimum(t/0.001,1)).astype(np.float32)
def step(): w=woodblock(); return (lp(np.pad(w,(0,max(0,2048-len(w)))),1800)[:len(w)]).astype(np.float32)

# =================== the score (frame/30 = s) ===================
for b in range(15): add(tick()*0.5,b*0.5,-0.2 if b%2 else 0.2,0.035)          # the clock: one soft tick a beat
add(clack()*0.6,T.POKE*F,0.2,0.10); add(plink(1900)*0.5,T.POKE*F,0.2,0.05)      # the poke: one small click
d=(T.LAND-T.ROLL0)*F; add(rumble(d),T.ROLL0*F,0.25,0.50)                        # it goes
add(boom(),T.LAND*F,-0.3,0.50); add(thump(44,0.9),T.LAND*F,-0.3,0.40); add(clang(1.2),T.LAND*F,-0.3,0.18); add(noise(0.5,150,2500,0.12),T.LAND*F,-0.3,0.18)   # one enormous impact
# his shoes, on the frames where a foot comes down (motion v4): the turn, four treads down, the steps up, the landings at the top
for f0,pan,g in [(16,0.25,0.05),(20,0.2,0.06)]+[(22+11*k+3,0.1-0.08*k,0.08) for k in range(4)]+[(108,-0.3,0.07),(160,-0.1,0.07),(171.5,0.05,0.07),(214,0.2,0.05),(217,0.22,0.05)]:
    add(step(),f0*F,pan,g)
for f0 in (194,): add(thump(95,0.25),f0*F,0.2,0.22); add(step(),f0*F,0.2,0.08)   # the jump lands
add(grind(0.12)[::-1].copy(),119*F,-0.2,0.12)                                        # the ball sags back a little: a short stone creak
STR=[]                                                                           # the heaves: strain, then it gives, then it lands
for i,(a,b,s0,s1) in enumerate(T.HEAVES):
    if (a,b)==T.SLIP: continue
    if s1==5:                                                                    # across the top: a low roll, then the clank into the ring
        add(rumble((b-a)*F,5,9,0.3),a*F,0.2,0.16); add(clang(0.9),b*F,0.25,0.20); add(thump(70,0.4),b*F,0.25,0.3); continue
    g=a+T.STRAIN*(b-a); STR.append(a)
    add(grind((b-g)*F*0.9),g*F,-0.25+0.1*s0,0.22)
    if s1-s0==2: add(clunk(),(g+(b-g)/2)*F,0.0,0.22)
    add(clunk(),b*F,-0.25+0.1*s1,0.26)
a,b=T.SLIP; SLIP=T.SLIP; add(grind((b-a)*F)[::-1].copy(),a*F,-0.1,0.26); add(thump(60,0.5),b*F,-0.15,0.42); add(clack(),b*F,-0.15,0.15)   # the slip: a scrape back, and the catch
add(sigh()*1.0,(T.RELIEF[0]+1)*F,0.1,0.16)                                         # the long breath out
add(bell(),(T.TOPPED+3)*F,0.3,0.16)                                              # a ridiculously delicate bell

# ---- the tiny man's voice; everything else ducks 6 dB under the words
LINES=[(14,'no',0.50),(T.SLIP[0],'whoa',0.55),(T.SLIP[1]+1,'oof',0.40),(T.VICTORY[0]+2,'finally',0.62),(T.DOUBT+1,'whatif',0.60)]
GRUNT=[(STR[0]+1,'ugh2'),(STR[1]+1,'ugh1'),(STR[2]+1,'ugh2'),(STR[3]+1,'ugh1'),(STR[3]+7,'ugh2')]
hush=np.ones(3*n,np.float32)                                                         # a held breath before the slip: nearly silent 130-133
for k in range(3):
    i0=int(130*F*SR)+k*n; i1=int(SLIP[0]*F*SR)+k*n; hush[i0:i1]=0.12
hush=np.convolve(hush,np.ones(int(0.03*SR))/int(0.03*SR),mode='same').astype(np.float32); buf*=hush[:,None]
duck=np.ones(3*n,np.float32)
for f0,w,g in LINES:
    dd=len(vox(w))
    for k in range(3):
        i=int(f0*F*SR)+k*n; duck[max(0,i-int(0.03*SR)):min(3*n,i+dd+int(0.05*SR))]=10**(-6/20)
duck=np.convolve(duck,np.ones(int(0.04*SR))/int(0.04*SR),mode='same').astype(np.float32); buf*=duck[:,None]
if not os.environ.get('NOVOX'):
    for f0,w,g in LINES: add(vox(w),f0*F,0.12,g)
    for f0,w in GRUNT: add(vox(w),f0*F,-0.1,0.42)

# the inside of a skull: a small hard room, on the whole 3-cycle buffer so the tails wrap
ir_t=np.arange(int(SR*0.9))/SR; rev=np.zeros_like(buf)
for ch in range(2):
    ir=(rng.normal(0,1,len(ir_t))*np.exp(-ir_t/0.22)).astype(np.float32); ir[:int(SR*0.012)]=0
    nfft=1<<int(np.ceil(np.log2(len(buf)+len(ir)))); rev[:,ch]=np.fft.irfft(np.fft.rfft(buf[:,ch],nfft)*np.fft.rfft(ir,nfft),nfft)[:len(buf)]
rev/=max(np.abs(rev).max(),1e-9); mix=buf/np.abs(buf).max()*0.82+rev*0.18
import subprocess
def save(name,a):
    with wave.open(name,"wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes())
def load(name):
    with wave.open(name,"rb") as w: return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
GAIN=os.environ.get("GAIN","13.0"); LIM=os.environ.get("LIM","0.62")
save(OUT+"/raw3.wav",mix/np.abs(mix).max()*0.5)
subprocess.run(["ffmpeg","-y","-v","error","-i",OUT+"/raw3.wav","-af","highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled"%(GAIN,LIM),OUT+"/lim3.wav"],check=True)
mid=load(OUT+"/lim3.wav")[n:2*n].copy()
print("wrap step in the WAV: %.4f"%float(np.abs(mid[0]-mid[-1]).max()))
save(OUT+"/over_loop.wav",mid); save(OUT+"/over_loop_x3.wav",np.concatenate([mid,mid,mid]))
