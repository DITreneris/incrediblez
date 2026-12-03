"""SWEET TOOTH music: pizzicato and bassoon in D major on the v3 clock, every effect on a picture event.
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
    for i in range(len(x)):                                   # a sweeping resonant band
        w=2*np.pi*f[i]/SR; a=a+w*(x[i]-a-0.35*z); z=z+w*a
        y[i]=z
    y=y/np.abs(y).max()*np.sin(np.pi*np.clip(t/d,0,1))**1.2
    smack=noise(0.03,800,6000,0.006); y[-len(smack):]+=smack*0.8
    return y.astype(np.float32)
def sprinkle_tick(f0):
    t=np.arange(int(SR*0.035))/SR; return ((np.sin(2*np.pi*f0*t)+0.5*np.sin(2*np.pi*f0*1.7*t))*np.exp(-t/0.006)*np.minimum(t/0.0012,1)).astype(np.float32)   # a soft attack: AAC overshoots clicks
def tink(f0=3200):
    t=np.arange(int(SR*0.4))/SR; return ((np.sin(2*np.pi*f0*t)+0.3*np.sin(2*np.pi*f0*2.76*t))*np.exp(-t/0.12)*np.minimum(t/0.003,1)).astype(np.float32)
def whistle(f0,f1,d):
    """the pulse up the cord: a rising sine glide with a soft breath"""
    t=np.arange(int(SR*d))/SR; f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR
    return ((np.sin(ph)*0.8+noise(d,1500,6000,10.0)*0.12)*np.sin(np.pi*np.clip(t/d,0,1))**0.7).astype(np.float32)
def donk():
    """the crown meets the brain: metal on something soft, so a muffled clang"""
    c=clang(0.6); t=np.arange(len(c))/SR; c=c*np.exp(-t/0.10)
    th=thump(140,0.35); th=np.r_[th,np.zeros(max(0,len(c)-len(th)),np.float32)][:len(c)]
    return (c*0.6+th*0.5).astype(np.float32)
def squish(d=0.30):
    """the press: a wet low creak"""
    t=np.arange(int(SR*d))/SR; f=150*np.exp(-t/0.25)+70; ph=2*np.pi*np.cumsum(f)/SR
    x=np.sin(ph)*(0.6+0.4*np.sin(2*np.pi*31*t))+noise(d,200,1800,10.0)*0.4
    return (x*np.sin(np.pi*np.clip(t/d,0,1))).astype(np.float32)
def crunch(d=0.25):
    """the spoon in the sugar: grains grinding"""
    out=np.zeros(int(SR*d),np.float32)
    for k in range(int(d*140)):
        i=int(rng.uniform(0,d-0.01)*SR); s=noise(0.008,2500,9000,0.002)*rng.uniform(0.3,1.0); out[i:i+len(s)]+=s
    return out
def creak(d=1.0):
    """the arm and rod lifting the crown: a slow dry ratchet"""
    return ratchet(int(d/0.06),0.06)
F=1/30.0
# ---- the band: D major, oom-pah-pah. Bar 1 crowned (D), bar 2 the crown goes (G, the line walks down),
# bar 3 craving (A, the bass throbs), bar 4 the near-miss (A held, a tremolo), bar 5 the delivery (walk up into D)
add(bassoon(38,0.26),0.0,-0.15,0.34)                                  # the press on 0: the band's downbeat
for k in (1,2): add(bassoon(45,0.14),k*BEAT,-0.15,0.20); [add(pz(m,0.4,0.55),k*BEAT,0.3,0.085) for m in (62,66,69)]
for k,m in enumerate([74,78,81]): add(pz(m,0.5,0.7),k*BEAT+0.02,0.2,0.17)   # savour: a note up on each beat
for k,m in enumerate([86,83,81,78]): add(pz(m,0.35,0.72),1.0+0.0+k*0.12,0.25,0.07)  # the twinkle of the crown on beat 3
add(bassoon(43,0.24),BAR,-0.15,0.30)
for k,(lo,ch) in enumerate([(50,(62,67,71)),(50,(62,67,71))]): add(bassoon(lo,0.14),BAR+(k+1)*BEAT,-0.15,0.18); [add(pz(m,0.4,0.55),BAR+(k+1)*BEAT,0.3,0.075) for m in ch]
for k,m in enumerate([79,78,76,74,73,71]): add(pz(m,0.45,0.65),BAR+0.1+k*0.22,0.2,0.15-0.012*k)   # the line walks down as the crown goes
for b in (2,3):
    add(bassoon(45,0.24),b*BAR,-0.15,0.30)
    for k in (1,2): add(bassoon(52,0.14),b*BAR+k*BEAT,-0.15,0.18); [add(pz(m,0.4,0.55),b*BAR+k*BEAT,0.3,0.075) for m in (61,64,69)]
for k in range(12): add(pz(76 if k%2 else 73,0.18,0.7),3*BAR+0.5+k*0.0625,0.35,0.06+0.004*k)   # the near-miss: a nervous tremolo
for k,m in enumerate([45,47,49,50,52,54,55,57]): add(bassoon(m,0.15),4*BAR+k*0.1875,-0.15,0.17+0.012*k)   # bar 5 walks up into the press
# ---- the effects, on the picture's events
add(ratchet(6,0.05),10*F,0.45,0.15)                                   # the empty spoon swings home
add(creak(1.1),48*F,-0.35,0.20)                                       # the arm and rod lift the crown off
for i in range(T.NG):                                                 # each grain melts with a tiny glassy tink
    m1=T.G_MELT1[i]%225; add(tink(2800+300*(i%4)),(m1-6)*F,0.25,0.05)
add(woodblock(),98*F,0.4,0.12); add(crunch(0.28),109*F,0.45,0.30); add(crunch(0.18),116*F,0.45,0.22)   # the dip
add(ratchet(5,0.05),141*F,0.45,0.12); add(slurp(0.22),150*F,-0.05,0.15); add(ratchet(4,0.035),162*F,0.45,0.13)   # the spoon comes, the tongue reaches, the spoon is snatched back
add(clang(0.3),156*F,0.0,0.05)                                        # the crown jerks on its rod
add(tink(4200),190*F,0.45,0.10)                                       # the spoon tips: silver on silver
for i in range(T.NG):                                                 # the grains slide off and land
    add(sprinkle_tick(5200-250*i),T.G_LEAVE[i]*F,0.35,0.08)
    add(sprinkle_tick(2400-120*i),(T.G_LEAVE[i]+5)*F,0.15,0.13)
add(slurp(0.34),199*F,-0.05,0.30)                                     # the lick
add(whistle(700,2100,8*F),201*F,-0.45,0.12)                           # the pulse runs up the cord
add(noise(0.30,400,3000,10.0)*np.sin(np.pi*np.linspace(0,1,int(SR*0.30)))**2,209*F,0.0,0.06)   # the crown's fall: air
add(donk(),219*F,0.0,0.30); add(squish(0.22),219.5*F,0.0,0.24)       # contact, and the brain gives
add(boing(0.6),221*F,0.1,0.10)                                        # the cushion's springs
for k,m in enumerate([62,66,69,74]): add(pz(m,0.6,0.6),0.0+k*0.012,0.25,0.12)   # pressed hardest on 0: the chord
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
GAIN=os.environ.get("GAIN","11.6"); LIM=os.environ.get("LIM","0.55")          # limit 0.62 = -4.2 dBFS in the WAV: AAC overshoots it
save(OUT+"/raw3.wav",mix/np.abs(mix).max()*0.5)
subprocess.run(["ffmpeg","-y","-v","error","-i",OUT+"/raw3.wav","-af","highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled"%(GAIN,LIM),OUT+"/lim3.wav"],check=True)
mid=load(OUT+"/lim3.wav")[n:2*n].copy()
print("wrap step in the WAV: %.4f"%float(np.abs(mid[0]-mid[-1]).max()))
save(OUT+"/waltz_loop.wav",mid); save(OUT+"/waltz_loop_x3.wav",np.concatenate([mid,mid,mid]))
