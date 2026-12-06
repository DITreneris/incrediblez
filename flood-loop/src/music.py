"""WATERWORKS sound: a harpsichord lament in D minor; every water and machine sound on an event of src/timeline.py.
Instruments from COLD CALL / SWEET TOOTH.
Over three cycles, the middle kept, a limiter over all three.  python3 src/music.py OUTDIR"""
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

# =================== SWEET TOOTH score (on src/timeline.py v3; frame/30 = s) ===================
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import timeline as T
def slurp(d=0.32):
    """the lick: a wet, rising, filtered noise with a lip-smack at the end"""
    t=np.arange(int(SR*d))/SR; x=noise(d,250,5000,10.0)
    f=np.exp(np.linspace(np.log(500),np.log(2300),len(t)))
    y=np.zeros_like(x); a=0.0; z=0.0

# =================== WATERWORKS score (on src/timeline.py; frame/30 = s) ===================
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import timeline as T
F=1/30.0
def tink(f0=3200):
    t=np.arange(int(SR*0.4))/SR; return ((np.sin(2*np.pi*f0*t)+0.3*np.sin(2*np.pi*f0*2.76*t))*np.exp(-t/0.12)*np.minimum(t/0.003,1)).astype(np.float32)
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
def pomp(): return thump(210,0.25)
def harpsichord(m,d=1.2):
    """a plucked string, bright, with the jack's click and a faint octave (the 4' stop)"""
    a=pizz(m,d,0.82); b=pizz(m+12,d*0.7,0.85)*0.35
    out=a.copy(); out[:len(b)]+=b; out[:int(SR*0.004)]+=noise(0.004,2000,8000,0.002)*0.3
    return out.astype(np.float32)
_hc={}
def hc(m,d=1.2):
    if (m,d) not in _hc: _hc[(m,d)]=harpsichord(m,d)
    return _hc[(m,d)]
def rush(d,lo=250,hi=6000):
    """a stream of water: band noise that breathes"""
    x=noise(d,lo,hi,1e3); t=np.arange(len(x))/SR
    am=(0.8+0.2*np.sin(2*np.pi*5.3*t+1.7*np.sin(2*np.pi*0.9*t)))*np.minimum(t/0.05,1)
    return (x*am).astype(np.float32)
def sniffle():
    t=np.arange(int(SR*0.35))/SR; x=whoosh(0.35,700,2600)
    return (x*np.minimum(t/0.04,1)).astype(np.float32)
def creak2(d=0.2):
    t=np.arange(int(SR*d))/SR; f=420+260*np.sin(np.pi*t/d); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sign(np.sin(ph))*0.3*np.exp(-((t-d/2)/(d/2.5))**2)+noise(d,1200,5000,10.0)*0.15).astype(np.float32)
def splash(d=0.5):
    x=noise(d,400,9000,0.12); x[:int(SR*0.05)]+=thump(90,0.05)[:int(SR*0.05)]*0.8; return x.astype(np.float32)

# ---- the lament: harpsichord, D minor, the descending tetrachord D C Bb A, the dominant into the seam
bass=[50,48,46,45,45]
chords=[(62,65,69),(60,64,67),(58,62,65),(57,61,64),(57,61,64)]
mel=[81,77,74, 79,76,72, 77,74,70, 76,73,69, 74,73,76]
for b in range(5):
    fr=b*45; add(hc(bass[b]-12,2.4),fr*F,-0.2,0.30); add(hc(bass[b],1.6),fr*F,-0.15,0.16)
    for k in (1,2):
        for j,m in enumerate(chords[b]): add(hc(m,0.7),(fr+15*k+j*0.9)*F,0.0,0.07)   # a rolled chord on 2 and 3
for k,m in enumerate(mel): add(hc(m,1.0),k*15*F,0.25,0.20)
# ---- the flood: it bursts on 212, roars across the seam, stops at 30, thins out to 70
gush_len=(T.T_STOP-T.T_FRONT0)%T.N+4
add(rush(gush_len*F,250,3800)*np.minimum(1,np.linspace(4,0,int(SR*gush_len*F)).clip(0,1)*3).astype(np.float32),T.T_FRONT0*F,0.0,0.30)
add(splash(0.6),T.T_FRONT1*F,0.0,0.36); add(thump(55,0.6),T.T_FRONT1*F,0.0,0.30)                    # it lands
add(clack(),T.T_OPEN*F,0.0,0.26); add(clack(),34*F,0.0,0.18)                                          # the shutters
add(whistle(300,900,0.25),204*F,0.0,0.08)                                                             # the bead swells
thin=rush(30*F,800,5000); thin*=np.linspace(1,0,len(thin)).astype(np.float32)**1.5; add(thin,34*F,0.0,0.12)
for t0 in range(44,70,3): add(plink(1100+7*t0),(t0+8)*F,rng.uniform(-0.3,0.3),0.12)                   # the drops
for t0,jx in T.SPLASH_DROPS: add(plink(1600),(t0+9)*F,-0.55,0.10)                                     # spray into his mug
add(boing(0.5),18*F,-0.55,0.10)                                                                       # he sags under it
for k in range(6): add(gulp(),(50+k*8)*F,0.0,0.16*(1-k/7))                                            # the basin drains away
add(sniffle(),72*F,0.0,0.22)                                                                          # the sniff
for k,t0 in enumerate(range(75,206,15)): add(plink(1350 if k%2 else 1200),(t0+9)*F,-0.25 if k%2==0 else 0.25,0.14)   # tears
for t0 in range(22,86,5): add(plink(2200),(t0+6)*F,-0.6,0.035)                                       # his mug dribbles
# ---- the bail
add(gulp(),90*F,-0.55,0.26); add(gulp(),93*F,-0.55,0.16)                                              # the mug goes under
add(pour(1.3),105*F,-0.55,0.24)                                                                       # and it all runs out
for k in range(14): add(plink(1900+rng.uniform(-300,300)),(110+k*1.4)*F,-0.55,0.06)
add(bassoon(50,0.5,swell=True),107*F,0.2,0.16); add(bassoon(45,0.7,swell=True),116*F,0.2,0.16)       # his look: a sigh
add(pour(1.0),131*F,-0.5,0.28)                                                                        # he pours his mug in
# ---- the machine
for k in range(11): add(pomp(),(160+4*k)*F,0.6,0.16); add(gulp(),(162+4*k)*F,0.6,0.10)               # the piston and the tube
add(ratchet(30,0.048),158*F,0.65,0.07)                                                                # the crank
add(creak2(0.2),198*F,0.35,0.16); add(tink(2400),204*F,0.35,0.12); add(tink(2600),209*F,0.35,0.06)   # the float drops, bounces
# a small room, on the whole 3-cycle buffer so the tails wrap
ir_t=np.arange(int(SR*1.1))/SR; rev=np.zeros_like(buf)
for c in range(2):
    ir=(rng.normal(0,1,len(ir_t))*np.exp(-ir_t/0.28)).astype(np.float32); ir[:int(SR*0.014)]=0
    nfft=1<<int(np.ceil(np.log2(len(buf)+len(ir)))); rev[:,c]=np.fft.irfft(np.fft.rfft(buf[:,c],nfft)*np.fft.rfft(ir,nfft),nfft)[:len(buf)]
rev/=max(np.abs(rev).max(),1e-9); mix=buf/np.abs(buf).max()*0.8+rev*0.18
import os, subprocess
def save(name,a):
    with wave.open(name,"wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes())
def load(name):
    with wave.open(name,"rb") as w: return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
GAIN=os.environ.get("GAIN","8.0"); LIM=os.environ.get("LIM","0.55")
save(OUT+"/raw3.wav",mix/np.abs(mix).max()*0.5)
subprocess.run(["ffmpeg","-y","-v","error","-i",OUT+"/raw3.wav","-af","highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled"%(GAIN,LIM),OUT+"/lim3.wav"],check=True)
mid=load(OUT+"/lim3.wav")[n:2*n].copy()
print("wrap step in the WAV: %.4f"%float(np.abs(mid[0]-mid[-1]).max()))
save(OUT+"/waterworks_loop.wav",mid); save(OUT+"/waterworks_loop_x3.wav",np.concatenate([mid,mid,mid]))
