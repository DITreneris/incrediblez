"""FULL DISCLOSURE: a babbling brook (bubbles over moving water) under a harp rippling in D minor, 3/4 at 120 BPM, five bars = 7.5 s, every sound on the picture's clock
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
# ---- over it, a harp rippling like the water: six notes a beat, one chord a bar (Dm | Dm | Gm | A | A7)
CH=[[50,57,62,65,69,74],[50,57,62,65,69,74],[55,58,62,67,70,74],[57,61,64,69,73,76],[57,61,64,67,73,79]]
for b,notes in enumerate(CH):
    pat=notes+notes[-2:0:-1]
    for k in range(18):
        t0=b*BAR+k*(BEAT/6); m=pat[k%len(pat)]
        add(pizz(m,0.7,0.82),t0,-0.35+0.7*(k%6)/5,0.10+0.02*b+(0.05 if k%6==0 else 0.0))
    add(pizz(notes[0]-12,1.3,0.5),b*BAR,0,0.28)                                    # a low string on each downbeat
TUNE=[(0.5,74,.6),(1.0,72,.5),(2.0,69,.6),(3.5,72,.4),(4.0,74,.5),(5.0,73,.4),(5.5,76,.5),(6.5,77,.3),(7.0,81,.4)]
def bell(m,d=1.2):
    t_=np.arange(int(SR*d))/SR; f=hz(m)
    return ((np.sin(2*np.pi*f*t_)+0.35*np.sin(2*np.pi*2.76*f*t_)*np.exp(-t_/0.2))*np.exp(-t_/0.5)*np.minimum(t_/0.002,1)).astype(np.float32)
for tt_,m,d in TUNE: add(bell(m+12,d+0.8),tt_,0.15,0.09)                           # a celesta line, high and light
# ---- what the picture does (frames from timeline.py, v3 clock)
add(boom(),0.0,0,0.40); add(clack(),0.0,0.25,0.45); add(noise(0.25,60,500,0.06),0.0,0,0.3)      # the slam on 0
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
GAIN=os.environ.get("GAIN","8.4"); LIM=os.environ.get("LIM","0.66")          # limit 0.62 = -4.2 dBFS in the WAV: AAC overshoots it
save(OUT+"/raw3.wav",mix/np.abs(mix).max()*0.5)
subprocess.run(["ffmpeg","-y","-v","error","-i",OUT+"/raw3.wav","-af","highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled"%(GAIN,LIM),OUT+"/lim3.wav"],check=True)
mid=load(OUT+"/lim3.wav")[n:2*n].copy()
print("wrap step in the WAV: %.4f"%float(np.abs(mid[0]-mid[-1]).max()))
save(OUT+"/waltz_loop.wav",mid); save(OUT+"/waltz_loop_x3.wav",np.concatenate([mid,mid,mid]))
