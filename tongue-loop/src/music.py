"""SLIP OF THE TONGUE sound: a Renaissance dance in 3/4 for lute and viol that speeds up with the baton and breaks
off at the hit; the silence has only the baton, the tongue, the band's protest, the lever and the gasp.
Every sound is on an event of src/timeline.py. Instruments from COLD CALL / SWEET TOOTH / WATERWORKS."""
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

# =================== the score (on src/timeline.py; frame/30 = s) ===================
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

def slurp(d=0.3):
    """a wet flop: band noise sweeping down with a smack at the start"""
    t=np.arange(int(SR*d))/SR; x=noise(d,300,4000,10.0)[:len(t)]; sw=np.sin(2*np.pi*np.cumsum(np.exp(np.linspace(np.log(900),np.log(260),len(t))))/SR)
    y=(x*(0.5+0.5*sw)*np.exp(-t/0.12)).astype(np.float32); y[:int(SR*0.03)]+=thump(140,0.03)[:int(SR*0.03)]*0.6
    return y
def viol(m,d,g=1.0,sour=0.0):
    """a bowed string: a bright saw through a body resonance, a slow bow attack, a little vibrato"""
    t=np.arange(int(SR*(d+0.08)))/SR; f=hz(m)*(1+0.006*np.sin(2*np.pi*5.8*t)*np.minimum(t/0.15,1))*(1+sour*t)
    ph=2*np.pi*np.cumsum(f)/SR; x=np.zeros_like(t)
    for h in range(1,18):
        fh=hz(m)*h
        if fh<9000: x+=np.sin(h*ph)/h*(0.5+np.exp(-((np.log(fh)-np.log(700))/0.6)**2)+0.6*np.exp(-((np.log(fh)-np.log(2400))/0.4)**2))
    e=np.minimum(t/0.035,1)*np.clip((d-t)/0.06+1,0,1)
    return (x*e*g+noise(len(t)/SR,1500,6000,0.02)[:len(t)]*0.04).astype(np.float32)
def lute(m,d=0.8): return pizz(m,d,0.62)
lows=[t for t,_ in T.LOWS]
# ---- the dance: D dorian; the viol has the tune, one note to each low; the lute a bass note and a rolled chord
tune=[62,65,69,67, 69,70,69,67,65,64, 74,76,77,79,81,82,84]
bassn=[38,38,45,43, 38,43,45,43,41,45, 38,40,41,43,45,46,48]
for i,(t0,m) in enumerate(zip(lows[:-1],tune)):
    nxt=lows[i+1]; d=(nxt-t0)*F; soft=0.55 if i==0 else 1.0              # the first note after the catch is timid
    add(viol(m,d*0.95),t0*F,-0.3,0.16*soft)
    add(lute(bassn[i],1.2),t0*F,-0.1,0.26*soft)
    for j,c in enumerate((m-12,m-8 if i%2 else m-9,m-5)): add(lute(c,0.6),(t0+0.6*j)*F+0.004,-0.05,0.10*soft)
    if d>0.3: add(lute(m-5,0.5),(t0+7.5)*F,-0.05,0.08*soft)            # the off-beat in the slow bars
# ---- the hit: the tune's top note goes sour and slides off; a string snaps
add(viol(85,0.42,1.0,sour=-0.55),T.HIT*F,-0.3,0.26); add(viol(86.4,0.3,1.0,sour=-0.8),(T.HIT+0.5)*F,-0.3,0.18)
add(lute(49,0.25)*np.linspace(1,0,int(SR*0.25))**2,(T.HIT+1)*F,-0.1,0.3); add(clack(),T.HIT*F,0.3,0.30)       # baton on the lip
add(whistle(900,2200,0.22),(T.HIT+1)*F,0.5,0.10)                                                             # it leaves
add(slurp(0.3),(T.HIT+2)*F,0.2,0.22); add(boing(0.6),(T.HIT+3)*F,0.2,0.10)                                   # the tongue flops out
for k in range(5): add(whoosh(0.12,500,900),(T.HIT+6+k*3.6)*F,0.5,0.05*(1-k/6))                              # the baton tumbling
add(woodblock(),(T.HIT+T.T_LAND)*F,0.3,0.20); add(boing(0.35),(T.HIT+T.T_LAND+1)*F,0.3,0.06)                 # it lands on the tongue
for t0 in (0,15,30): add(plink(1700),(t0+8)*F,0.35,0.05)                                                     # a drop
# ---- the protest: the lute player first, the viol player 4 frames later
add(lute(57,0.3),218*F,-0.3,0.10); add(scrape(0.14),222*F,-0.5,0.14)
add(lute(64,0.25),15*F,-0.3,0.12); add(lute(60,0.25),16.5*F,-0.3,0.10); add(scrape(0.2),19*F,-0.5,0.22); add(viol(50,0.28,1.0,sour=-0.3),19*F,-0.5,0.10)
# ---- the lever, the gasp, the catch
for t0 in (34,39): add(tick(),t0*F,-0.2,0.16); add(tick(),(t0+1)*F,-0.2,0.10)
add(ratchet(5,0.03),(T.PULL-1)*F,-0.2,0.16); add(clack(),(T.PULL+1)*F,-0.2,0.26)
gl=(T.CATCH-T.GASP0)*F; g_=noise(gl,500,5000,1e3); tt=np.arange(len(g_))/SR
add((g_*np.sin(np.pi*tt/gl)**0.7*(0.5+tt/gl)).astype(np.float32),T.GASP0*F,0.0,0.30); add(creak2(0.3),T.GASP0*F,0.0,0.12)
add(whistle(2000,700,0.2),(T.CATCH-6)*F,0.4,0.07)
add(woodblock(),T.CATCH*F,0.25,0.34); add(tick(),T.CATCH*F,0.25,0.2); add(gulp(),(T.CATCH+1)*F,0.2,0.12)   # the wooden tick of the catch
for t0 in (90,135,180): add(tick(),t0*F,-0.2,0.10)                                                           # the operator beats the bar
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
GAIN=os.environ.get("GAIN","5.5"); LIM=os.environ.get("LIM","0.55")
save(OUT+"/raw3.wav",mix/np.abs(mix).max()*0.5)
subprocess.run(["ffmpeg","-y","-v","error","-i",OUT+"/raw3.wav","-af","highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled"%(GAIN,LIM),OUT+"/lim3.wav"],check=True)
mid=load(OUT+"/lim3.wav")[n:2*n].copy()
print("wrap step in the WAV: %.4f"%float(np.abs(mid[0]-mid[-1]).max()))
save(OUT+"/slip_loop.wav",mid); save(OUT+"/slip_loop_x3.wav",np.concatenate([mid,mid,mid]))
