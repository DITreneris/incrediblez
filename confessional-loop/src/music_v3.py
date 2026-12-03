"""FULL DISCLOSURE: a babbling brook (bubbles over moving water) under pizzicato strings and a staccato bassoon in D major (v3, 2 Dec; v2 was a harp in D minor), 3/4 at 120 BPM, five bars = 7.5 s, every sound on the picture's clock
(src/timeline.py, frame / 30 = seconds). Over three cycles, the middle kept, a limiter over all three.
The slam and the pour on 0, the sigh, the lattice clack on 45, a drip on every arrival, the crank ratchet, the
false starts on 90 and 135 (scrape and snap), the build in bar 5."""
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
# ---- the brook: a bed of moving water and many small bubbles. One cycle of events, placed in all three
# cycles, and one cycle of noise tiled three times, so the middle cycle closes on itself.
def bubble(f0,d,a):
    t=np.arange(int(SR*d))/SR; f=f0*(1+0.9*(t/d)**1.2); ph=2*np.pi*np.cumsum(f)/SR
    return (a*np.sin(ph)*np.exp(-t/(d/3.2))*np.minimum(t/0.0015,1)).astype(np.float32)
br=np.random.default_rng(5)
t=0.0
while t<L:
    t+=br.exponential(1/95.0)
    if t>=L: break
    f0=float(np.exp(br.uniform(np.log(380),np.log(2400)))); d=br.uniform(0.012,0.05)
    add(bubble(f0,d,br.uniform(0.02,0.09)*(1.0 if f0<1500 else 0.6)),t,br.uniform(-0.7,0.7),1.0)
one=br.normal(0,1,(n,2)).astype(np.float32)
bed=np.tile(one,(3,1))
for c in range(2):
    X=np.fft.rfft(bed[:,c]); f=np.fft.rfftfreq(len(bed),1/SR)
    X*=np.exp(-((np.log(np.maximum(f,1))-np.log(900))/0.9)**2)                 # a soft band around 900 Hz
    x=np.fft.irfft(X,len(bed)); tt=np.arange(len(bed))/SR
    mod=0.75+0.25*np.sin(2*np.pi*tt/L*3+c)+0.12*np.sin(2*np.pi*tt/L*11+2*c)    # whole cycles per loop
    bed[:,c]=x/np.abs(x).max()*mod
buf+=bed*0.085
# ---- over it (grill 4, 2 Dec): playful, in D major. Pizzicato strings and a staccato bassoon, the tune follows the
# picture: a run down as it pours, a note per spurt, a note up per refill drip (the fuller, the higher), the false
# start's held note cut by the clack, the bassoon walking up bar 5 into the slam, which is a spring and a wood block.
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
D2,A2,G2,E3=38,45,43,52
OOM=[(38,45,[62,66,69]),(38,45,[62,66,69]),(43,50,[62,67,71]),(45,52,[61,64,69]),(45,52,[61,64,67])]   # D | D | G | A | A7
for b,(lo,hi,ch) in enumerate(OOM):
    if b==3:                                                   # the false start: a held note, cut by the clack on 144
        add(bassoon(lo,0.30,0.03,swell=True),135*F,-0.15,0.26)
        add(bassoon(hi,0.16),b*BAR+2*BEAT,-0.15,0.20); [add(pz(m,0.4,0.55),b*BAR+2*BEAT,0.3,0.08) for m in ch]
        continue
    if b==4: continue                                          # bar 5 walks instead
    add(bassoon(lo,0.24),b*BAR,-0.15,0.30)
    for k in (1,2):
        add(bassoon(hi,0.14),b*BAR+k*BEAT,-0.15,0.20)
        for m in ch: add(pz(m,0.4,0.55),b*BAR+k*BEAT,0.3,0.08)
for k,m in enumerate([45,47,49,50,52,54,55,56]):                # bar 5: up the scale in eighths into the slam
    add(bassoon(m,0.16),6.0+k*0.1875,-0.15,0.18+0.015*k)
for k,m in enumerate([81,78,76,74,71,69]):                      # the pour: a run down, A5 to A4, to frame ~48
    add(pz(m,0.5,0.7),0.25+k*0.25,0.2,0.22-0.015*k)
for f0,m,g in ((52,66,0.20),(64,64,0.16),(76,62,0.12)):          # a note per spurt, each lower and softer
    add(pz(m,0.45,0.7),f0*F,0.2,g)
SCALE=[57,59,61,62,64,66,67,69,71,73,74,76,78,79,81,83]          # the refill: each drip a step up, A3 to B5
for d,m in enumerate(SCALE): add(pz(m,0.45,0.72),(90+7.5*d+9)*F,(-0.3 if d%2 else 0.3),0.13+0.004*d)
add(pz(74,0.8,0.6),0.0,0.2,0.20); add(pz(62,0.8,0.6),0.0,0.2,0.16)                                # D lands with the slam
add(boing(),0.0,0.1,0.42); add(woodblock(),0.0,0.25,0.40)                                          # the slam on 0: spring and wood block
add(pour(1.75),0.02,-0.1,0.42)                                                                    # the main pour, to frame ~48
add(sigh(),12*F,0.0,0.22)
for f0,g in ((52,0.34),(64,0.25),(76,0.17)):                                                      # three last spurts, each with a wring
    add(pour(0.36),f0*F,-0.1,g); add(ratchet(3),(f0-1)*F,0.45,g*0.6)
for f0 in (92,103,118): add(plink(620),f0*F,-0.05,0.26)                                           # single drops into the full bowl
add(clack(),90*F,0.25,0.35)                                                                       # the lattice shuts
for d in range(16): add(plink(1150+40*(d%3)),(90+7.5*d+9)*F,(-0.35 if d%2 else 0.35),0.20)        # the refill, twice a beat
add(ratchet(5),132*F,0.45,0.30); add(scrape(0.09),135*F,0.25,0.27); add(clack(),144*F,0.25,0.33)  # the false start
add(ratchet(14,0.05),196*F,0.45,0.28)
add(scrape(0.3),214*F,0.25,0.2)
# a small room, on the whole 3-cycle buffer so the tails wrap
ir_t=np.arange(int(SR*0.9))/SR; rev=np.zeros_like(buf)
for c in range(2):
    ir=(rng.normal(0,1,len(ir_t))*np.exp(-ir_t/0.22)).astype(np.float32); ir[:int(SR*0.012)]=0
    nfft=1<<int(np.ceil(np.log2(len(buf)+len(ir)))); rev[:,c]=np.fft.irfft(np.fft.rfft(buf[:,c],nfft)*np.fft.rfft(ir,nfft),nfft)[:len(buf)]
rev/=max(np.abs(rev).max(),1e-9); mix=buf/np.abs(buf).max()*0.8+rev*0.16
# loudness without square waves: a look-ahead limiter over all three cycles, then the middle is kept
import os, subprocess
def save(name,a):
    with wave.open(name,"wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes())
def load(name):
    with wave.open(name,"rb") as w: return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
GAIN=os.environ.get("GAIN","9.6"); LIM=os.environ.get("LIM","0.66")          # limit 0.62 = -4.2 dBFS in the WAV: AAC overshoots it
save(OUT+"/raw3.wav",mix/np.abs(mix).max()*0.5)
subprocess.run(["ffmpeg","-y","-v","error","-i",OUT+"/raw3.wav","-af","highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled"%(GAIN,LIM),OUT+"/lim3.wav"],check=True)
mid=load(OUT+"/lim3.wav")[n:2*n].copy()
print("wrap step in the WAV: %.4f"%float(np.abs(mid[0]-mid[-1]).max()))
save(OUT+"/waltz_loop.wav",mid); save(OUT+"/waltz_loop_x3.wav",np.concatenate([mid,mid,mid]))
