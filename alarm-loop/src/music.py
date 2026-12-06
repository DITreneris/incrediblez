"""HOLD THE FORT sound: a military alarm out of all proportion to a spider. A snare that builds over the three surges,
the alarm bell on the hammer's hits, a heartbeat drum that doubles and triples, the bellows' wheeze, armour clanking,
a ridiculous brass fanfare on the blast; then silence, a soft exhale, one tiny tap when the new spider lands, and the
heartbeat coming back. Every sound is on an event of src/timeline.py. Helpers from SLIP OF THE TONGUE."""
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


# =================== instruments for the fort ===================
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

sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import timeline as T
F=1/30.0
def snare(g=1.0):
    t=np.arange(int(SR*0.18))/SR; body=np.sin(2*np.pi*190*t)*np.exp(-t/0.03)
    return ((noise(0.18,1800,9000,0.05)*0.9+body*0.5)*g).astype(np.float32)
def alarm_bell(d=1.6):
    """the fort's bell: a heavier clang than a hand bell, inharmonic partials, long ring"""
    t=np.arange(int(SR*d))/SR
    s=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/tau) for f,a,tau in ((392,1,.7),(784*1.01,.5,.45),(1180,.45,.3),(1610,.3,.2),(2340,.22,.12)))
    s=s*(1+0.08*np.sin(2*np.pi*4.5*t))                                   # the swing's beating
    return (s*np.minimum(t/0.0015,1)).astype(np.float32)
def heartbeat(g=1.0):
    """lub-dub on a low drum"""
    a=thump(52,0.35); b=thump(64,0.3)*0.7; out=np.zeros(int(SR*0.5),np.float32)
    out[:len(a)]+=a; i=int(SR*0.16); out[i:i+len(b)]+=b[:len(out)-i]; return out*g
def brass(m,d,g=1.0):
    """a valveless herald horn: a bright saw through a brassy formant, a fast blat on the attack"""
    t=np.arange(int(SR*(d+0.1)))/SR; f=hz(m)*(1+0.004*np.sin(2*np.pi*5*t)*np.minimum(t/0.2,1))*(1-0.03*np.exp(-t/0.03))
    ph=2*np.pi*np.cumsum(f)/SR; x=np.zeros_like(t)
    br=np.minimum(t/0.04,1)                                               # the tone brightens as the lips buzz up
    for h in range(1,24):
        fh=hz(m)*h
        if fh<10000: x+=np.sin(h*ph)/h**(1.25-0.45*br)*np.exp(-((np.log(fh)-np.log(1300))/0.9)**2)
    e=np.minimum(t/0.025,1)*np.clip((d-t)/0.08+1,0,1)
    return (x/np.abs(x).max()*e*g).astype(np.float32)
def clank():
    """a tin soldier's armour"""
    c=clang(0.25)*0.5; c[:int(SR*0.06)]+=noise(0.06,2500,9000,0.015)*0.8; return c.astype(np.float32)
def wheeze(d,g=1.0):
    x=noise(d,250,2200,1e3); t=np.arange(len(x))/SR; return (x*np.sin(np.pi*np.clip(t/d,0,1))**1.2*g).astype(np.float32)
def skitter(d=0.3,g=1.0):
    out=np.zeros(int(SR*d),np.float32); tk=tick()*0.5
    for k in range(int(d/0.028)): i=int(k*0.028*SR); out[i:i+len(tk)]+=tk[:len(out)-i]*(0.6+0.4*rng.uniform())
    return out*g

# =================== the score (frame/30 = s) ===================
# ---- the spider's steps: a dry skitter, tiny
for a,b,_,_ in T.STEPS: add(skitter((b-a)*F),a*F,0.55,0.05)
# ---- the alarm bell on every hammer hit; the first one with the heart's leap
for k,h in enumerate(T.HITS): add(alarm_bell(1.4),h*F,-0.05,0.20 if k<2 else 0.13+0.06*k/len(T.HITS))
# ---- the heartbeat drum: once a beat at rest, twice after step 1, three times after step 3; silent in the relief;
# back at 210 (terror) so it runs over the seam into frame 0
c=0.0
while c<225:
    per=T.heart_rate(c)
    if not (150<=c<210):
        g=0.42 if 13<=c<17 else (0.28 if c<135 else 0.26)
        add(heartbeat(g),c*F,0.0,1.0)
    c+=per
add(thump(40,0.7)*1.0,13*F,0.0,0.36)                                     # the leap: a deep boom under the first ding
# ---- armour: the snap to arms; the hiding (a clank and a small sliding whimper down)
for k,(snap,hide) in enumerate(((19,108),(17,98),(21,118))):
    add(clank(),snap*F,(-0.4,0.0,0.4)[k],0.14)
    add(clank()*0.6,hide*F,(-0.4,0.0,0.4)[k],0.12); add(whistle(1300,600,0.18),hide*F,(-0.4,0.0,0.4)[k],0.05)
for k in range(3): add(clank()*0.5,(175+3*k)*F,(0.0,-0.4,0.4)[k],0.08)  # back up, sheepishly
for k in range(3): add(clank()*0.45,(211+0.5*k)*F,(-0.4,0.0,0.4)[k],0.10)  # the flinch at 211
# ---- the snare: a tap on each step's answer, a march from step 2, a roll building from step 3 to the slam
for t0 in (13,17,21): add(snare(0.6),t0*F,0.2,0.10)
for b in range(52,90,15):
    for o in (0,5,10): add(snare(1.0 if o==0 else 0.6),(b+o)*F,0.2,0.10)
nroll=int((T.SLAM-90)/1.5)
for k in range(nroll):
    t0=90+k*1.5; add(snare(0.5+0.5*k/nroll),t0*F,0.2,0.04+0.05*k/nroll)
# ---- bellows: a wheeze on each pump; the gasp on step 1; the slam
c=13.0; add(wheeze(0.35),c*F,-0.5,0.10); add(wheeze(0.35),c*F,0.5,0.10)
for b in np.arange(52,T.SLAM,15.0):
    per=15 if b<97 else 7.5
    for o in np.arange(0,15,per): add(wheeze(per*F*0.8),(b+o)*F,-0.5,0.07); add(wheeze(per*F*0.8),(b+o)*F,0.5,0.07)
add(thump(70,0.4),T.SLAM*F,0.0,0.4); add(boom(),T.SLAM*F,0.0,0.45); add(noise(0.5,200,3000,0.15),T.SLAM*F,0.0,0.18)
# ---- the jar: a glug on each step down
for k in range(5): add(gulp(),(97+k*36/5)*F,0.0,0.10)
# ---- the fanfare: both horns, a D major blast with a rising flourish into it, absurdly grand
for m,dl in ((62,0.0),(66,0.0),(69,0.0),(74,0.0),(50,0.0)):
    add(brass(m,0.9),T.SLAM*F+dl,-0.6,0.22); add(brass(m+0.07,1.1),T.SLAM*F+dl+0.012,0.6,0.22)
for i,m in enumerate((57,62,66)): add(brass(m,0.09),(T.SLAM-6+2*i)*F,0.0,0.07)
add(whistle(900,2600,0.35),(T.SLAM+2)*F,0.6,0.08)                         # the spider sails off
add(whoosh(0.5,600,2400),(T.SLAM+1)*F,0.6,0.08)
# ---- the relief: the bellows let go, a long soft exhale, then nothing at all
add(noise(0.8,500,4000,0.4),150*F,0.0,0.07); add(sigh()*1.2,157*F,0.0,0.30)
add(tick()*0.6,189*F,0.25,0.06)                                           # one eye opens: the faintest tick
add(tick()*0.35,T.TOUCH*F,0.4,0.10); add(tick()*0.25,(T.TOUCH+2)*F,0.4,0.08)   # the landing: almost inaudible

# ---- the garrison shouts (grill 3): three tin soldiers, each its own voice from its own side (natural British voices,
# pitched up 5 semitones, tin filter; build/vox, made by src/vox.py). The music ducks 5 dB under each shout.
import soundfile as _sf, os as _os
VOX=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','build','vox')
PAN={'L':-0.5,'C':0.0,'R':0.5}
SHOUTS=[(18,'L','attack'),(19.5,'C','attack'),(21,'R','attack'),      # snap to arms
        (47,'C','holdfast'),                                          # step 2
        (96,'C','takecover'),(106,'L','huge'),(116,'R','saveme'),     # hiding one by one, each just before he ducks
        (127,'L','killit'),                                           # all hidden; the fort fires anyway
        (210,'L','run'),(211.5,'C','run'),(213,'R','run')]            # terror again, over the seam
duck=np.ones(3*n,np.float32)
for f0,g,w in SHOUTS:
    s,_=_sf.read(_os.path.join(VOX,f'{g}_{w}.wav'),dtype='float32'); d=len(s)
    for k in range(3):
        i=int(f0*F*SR)+k*n; a,b=max(0,i-int(0.03*SR)),min(3*n,i+d+int(0.05*SR))
        duck[a:b]=np.minimum(duck[a:b],10**((-11 if w=='killit' else -5)/20))   # KILL IT! sits on the end of the roll
duck=np.convolve(duck,np.ones(int(0.04*SR))/int(0.04*SR),mode='same').astype(np.float32)   # 40 ms ramps
buf*=duck[:,None]
for f0,g,w in ([] if _os.environ.get('NOVOX') else SHOUTS):
    s,_=_sf.read(_os.path.join(VOX,f'{g}_{w}.wav'),dtype='float32')
    add(s/np.abs(s).max(),f0*F,PAN[g],0.55 if w in ('attack','run') else (0.9 if w=='killit' else 0.7))

# a small stone room, on the whole 3-cycle buffer so the tails wrap
ir_t=np.arange(int(SR*1.3))/SR; rev=np.zeros_like(buf)
for ch in range(2):
    ir=(rng.normal(0,1,len(ir_t))*np.exp(-ir_t/0.34)).astype(np.float32); ir[:int(SR*0.018)]=0
    nfft=1<<int(np.ceil(np.log2(len(buf)+len(ir)))); rev[:,ch]=np.fft.irfft(np.fft.rfft(buf[:,ch],nfft)*np.fft.rfft(ir,nfft),nfft)[:len(buf)]
rev/=max(np.abs(rev).max(),1e-9); mix=buf/np.abs(buf).max()*0.8+rev*0.2
import os, subprocess
def save(name,a):
    with wave.open(name,"wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes())
def load(name):
    with wave.open(name,"rb") as w: return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
GAIN=os.environ.get("GAIN","8.3"); LIM=os.environ.get("LIM","0.55")
save(OUT+"/raw3.wav",mix/np.abs(mix).max()*0.5)
subprocess.run(["ffmpeg","-y","-v","error","-i",OUT+"/raw3.wav","-af","highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled"%(GAIN,LIM),OUT+"/lim3.wav"],check=True)
mid=load(OUT+"/lim3.wav")[n:2*n].copy()
print("wrap step in the WAV: %.4f"%float(np.abs(mid[0]-mid[-1]).max()))
save(OUT+"/fort_loop.wav",mid); save(OUT+"/fort_loop_x3.wav",np.concatenate([mid,mid,mid]))
