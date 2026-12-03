"""COLD CALL sound: parlour calm (music box, fire) vs racket (bell, whirr, paper) while the salesman is inside.
Instruments shared with SWEET TOOTH; every effect on a picture event of src/timeline.py.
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
# =================== COLD CALL score ===================
def bell(d=0.5):
    """the telephone bell: two clappers on two gongs, a fast trill"""
    t=np.arange(int(SR*d))/SR; g=sum(a*np.sin(2*np.pi*f*t) for f,a in ((1180,1),(1240,.8),(2960,.35),(4100,.2)))
    trill=(0.55+0.45*np.sign(np.sin(2*np.pi*22*t)))
    return (g*trill*np.minimum(t/0.004,1)*np.clip((d-t)/0.06,0,1)*np.exp(-t/0.9)).astype(np.float32)
def musicbox(m,d=0.9):
    t=np.arange(int(SR*d))/SR; f=hz(m)
    x=np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*f*3.01*t)*np.exp(-t/0.08)+0.12*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/0.04)
    return (x*np.exp(-t/0.35)*np.minimum(t/0.0015,1)).astype(np.float32)
def whoosh(d,f0,f1):
    x=noise(d,200,9000,10.0); t=np.arange(len(x))/SR; f=f0*(f1/f0)**(t/d)
    y=np.zeros_like(x); a=0.0; z=0.0
    for i in range(len(x)):
        w=2*np.pi*f[i]/SR; a=a+w*(x[i]-a-0.6*z); z=z+w*a; y[i]=z
    return (y/np.abs(y).max()*np.sin(np.pi*np.clip(t/d,0,1))**0.8).astype(np.float32)
def flutter(d=0.35):
    x=noise(d,900,7000,10.0); t=np.arange(len(x))/SR
    return (x*(0.4+0.6*np.abs(np.sin(2*np.pi*13*t)))*np.sin(np.pi*np.clip(t/d,0,1))).astype(np.float32)
def pap(): return (noise(0.06,500,4000,0.012)).astype(np.float32)
def pfft(): x=noise(0.18,300,5000,0.05); return x.astype(np.float32)
def pomp(): return thump(210,0.25)
def wah(m,d=0.5):
    """a muted horn: the bassoon reed opened and closed by a mute"""
    b=bassoon(m,d,0.02); t=np.arange(len(b))/SR
    return (b*(0.35+0.65*np.sin(np.pi*np.clip(t/d,0,1))**0.6)).astype(np.float32)
INSIDE=(22,100)
def duck(fr): return 0.25 if INSIDE[0]<=fr%225<INSIDE[1] else 1.0
# ---- the parlour: a music box in D, a fire, on every beat; ducked while the salesman is inside
mel=[74,78,81, 79,78,76, 74,76,78, 81,79,76, 74,73,74]
bass=[50,45,50,43,45]
for k,m in enumerate(mel):
    fr=k*15; add(musicbox(m,0.9),fr*F,0.25,0.20*duck(fr+1))
for b,m in enumerate(bass):
    fr=b*45; add(pz(m,0.6,0.5),fr*F,-0.25,0.16*duck(fr+1))
    for k in (1,2): add(pz(m+12,0.35,0.55),(fr+15*k)*F,-0.2,0.07*duck(fr+15*k+1))
for i in range(60):                                                   # the fire: soft crackle all loop
    fr=rng.uniform(0,225); add(noise(0.02,1500,7000,0.004)*rng.uniform(0.3,1),fr*F,0.5,0.05*duck(fr))
# ---- the racket while he is inside: the bell on the beats
for fr in (30,45,60,75,90): add(bell(0.32),fr*F,0.1,0.13)
# ---- events on the clock
add(whoosh(0.75,300,2400),T.T_LAUNCH*F,-0.55,0.26); add(thump(70,0.3),T.T_LAUNCH*F,-0.3,0.22)   # fired up the cord
add(donk(),T.T_ARRIVE*F,-0.4,0.16)                                                     # he arrives at the door

add(musicbox(76,0.6),22*F,-0.3,0.30); add(musicbox(72,0.8),26*F,-0.3,0.30)            # the doorbell: ding-dong
add(ratchet(8,0.03),22*F,-0.3,0.14)                                                    # the door spins open
for k in range(4): add(tick(),(30+k*2.5)*F,-0.2,0.10)                                 # the trolley squeaks in
add(woodblock(),52*F,-0.1,0.22); add(flutter(0.35),52*F,0.0,0.16)                     # snap, and the leaflets fly
add(pap(),62*F,0.1,0.25)                                                               # one lands on his paper
add(bassoon(52,0.28,swell=True),70*F,0.15,0.18); add(bassoon(47,0.45,swell=True),79*F,0.15,0.18)   # the eye-roll: a sigh
add(whoosh(0.4,2400,300),88*F,-0.3,0.20); add(ratchet(10,0.028),88*F,-0.3,0.12)       # the door sucks him out
add(whistle(1800,420,(T.T_JAM0-T.T_EJECT)*F),T.T_EJECT*F,-0.55,0.16)                  # the fall
add(donk(),T.T_JAM0*F,-0.55,0.22); add(tink(2600),(T.T_JAM0+0.5)*F,-0.55,0.06)        # stuck in the glass
add(woodblock(),(T.T_JAM0+6)*F,-0.55,0.20)                                             # the case on his face
add(tink(1800),(T.T_JAM0+8)*F,-0.55,0.07)                                              # the bowler
add(whistle(900,300,(T.T_LAND-T.T_JAM1)*F),T.T_JAM1*F,-0.55,0.12)
add(thump(60,0.5),T.T_LAND*F,-0.4,0.30); add(clang(0.4),T.T_LAND*F,-0.4,0.06)        # clunk into the phone
add(ratchet(6,0.04),(T.T_LAND+1)*F,-0.45,0.10)                                         # the receiver swings
add(pfft(),T.T_COUGH*F,-0.45,0.20); add(plink(900),(T.T_COUGH+0.5)*F,-0.45,0.10)       # the cough
add(whistle(500,1400,(T.T_HATLAND-T.T_COUGH)*F*0.5),T.T_COUGH*F,-0.2,0.11)             # the hat up...
add(whistle(1400,700,(T.T_HATLAND-T.T_COUGH)*F*0.5),(T.T_COUGH+10)*F,0.2,0.11)        # ...and down
add(pomp(),T.T_HATLAND*F,0.35,0.24)                                                    # onto his head
add(bell(0.45),192*F,-0.1,0.10)                                                        # the phone rings as he shouts
add(wah(57,0.42),186*F,0.35,0.22)                                                      # the shout into the horn
add(gulp(),199*F,0.25,0.34)                                                            # the horn swallows his hat
add(flutter(0.3),206*F,0.0,0.07)                                                       # he turns a page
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
save(OUT+"/cold_call_loop.wav",mid); save(OUT+"/cold_call_loop_x3.wav",np.concatenate([mid,mid,mid]))
