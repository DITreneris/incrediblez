"""ECHO CHAMBER: a waltz with a bell that grows, 3/4 at 120 BPM, five bars = 7.5 s.
   python3 music.py OUT_DIR
Over three cycles, the middle kept. The bell strikes on every downbeat at the picture's levels (frame 0 the loudest);
the bell landing back on the rope is a soft thud on beats 1.5 and 2.5; the last bar thins out and holds its breath."""
import sys, numpy as np, wave
OUT=sys.argv[1] if len(sys.argv)>1 else "."
SR=48000; BEAT=0.5; BAR=1.5; L=7.5; n=int(SR*L); buf=np.zeros((3*n,2),np.float32)
rng=np.random.default_rng(11)
def add(sig,t,pan=0.0,g=1.0):
    """place a mono signal at time t (s) in all three cycles, wrapped"""
    l,r=np.sqrt(0.5*(1-pan)),np.sqrt(0.5*(1+pan))
    for k in range(3):
        i=int((t+k*L)*SR); j=min(i+len(sig),3*n)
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
LVL=[1.0,0.45,0.60,0.75,0.88]
def bell(L,d=2.6):
    t=np.arange(int(SR*d))/SR; f0=220.0
    P=((0.5,.5,1.6),(1.0,1.0,1.2),(1.19,.8,.9),(1.5,.5,.7),(2.0,.7,.55),(2.51,.35+.4*L,.35),(3.01,.2+.4*L,.25),(4.1,.25*L,.14))
    s_=sum(a*np.sin(2*np.pi*f0*r*t+k)*np.exp(-t/(tau*(0.7+0.5*Lv))) for k,(r,a,tau) in enumerate(P))
    hit=rng.normal(0,1,len(t))*np.exp(-t/0.004)*0.6
    return ((s_+hit)*np.minimum(t/0.0008,1)).astype(np.float32)
CH=[(38,[62,65,69]),(38,[62,65,69]),(43,[62,67,70]),(45,[61,64,69]),(45,[61,64,67])]
for b,(root,ch) in enumerate(CH):
    t0=b*BAR; Lv=LVL[b]; thin=0.35 if b==4 else 1.0
    add(bell(Lv),t0,0.0,0.55*Lv**1.3)                                             # the strike
    add(thump(52,0.5),t0,0,0.35*Lv); add(pizz(root,1.2,0.45),t0,0,0.5)
    for k in (1,2):
        if b==4 and k==2: continue                                              # the held breath: beat 3 of the last bar is empty
        for q,m in enumerate(ch): add(pizz(m,0.5,0.6),t0+k*BEAT,(-0.3,0.0,0.3)[q],0.22*thin*(0.7+0.5*Lv))
    add(thump(90,0.18),t0+0.25,0.2,0.16*Lv); add(thump(100,0.14),t0+0.75,0.2,0.08*Lv)   # the bell lands on the rope
    add(noise(0.5,1800,6000,0.10),t0+0.80,-0.3,0.035*Lv)                         # the rings reach the ear
# the tune: the same small phrase, a step higher and fuller each bar; nothing in the hold
TUNE=[(0.5,69,.4),(1.0,65,.4),(2.0,69,.4),(2.5,67,.4),(3.5,70,.4),(4.0,67,.4),(5.0,73,.4),(5.5,69,.4),(6.5,76,.5)]
for t,m,d in TUNE:
    Lv=LVL[int(t//BAR)]; add(pizz(m,d+0.5,0.7),t,-0.15,0.35+0.3*Lv); add(pizz(m+12,d+0.3,0.8),t,0.2,0.12*Lv)
# the hold in the last bar: a thin rising tone, cut by the strike on frame 0
t=np.arange(int(SR*0.85))/SR; rise=(np.sin(2*np.pi*np.cumsum(440+500*(t/0.85)**2)/SR)*(t/0.85)**2*np.minimum((0.85-t)/0.01,1)).astype(np.float32)
add(rise,6.65,0.0,0.10)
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
GAIN=os.environ.get("GAIN","9.8"); LIM=os.environ.get("LIM","0.66")          # limit 0.62 = -4.2 dBFS in the WAV: AAC overshoots it
save(OUT+"/raw3.wav",mix/np.abs(mix).max()*0.5)
subprocess.run(["ffmpeg","-y","-v","error","-i",OUT+"/raw3.wav","-af","highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled"%(GAIN,LIM),OUT+"/lim3.wav"],check=True)
mid=load(OUT+"/lim3.wav")[n:2*n].copy()
print("wrap step in the WAV: %.4f"%float(np.abs(mid[0]-mid[-1]).max()))
save(OUT+"/waltz_loop.wav",mid); save(OUT+"/waltz_loop_x3.wav",np.concatenate([mid,mid,mid]))
