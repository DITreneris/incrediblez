"""SELF-MADE MAN: a mechanical waltz, 3/4 at 120 BPM, five bars = 7.5 s.
   python3 music.py OUT_DIR
Written over three cycles and the middle one kept, so tails cross the join
(docs/rules-loops.md section 2). Accents sit on the picture's frames:
gulp 0.50 s, descent bars 2-3, boom 4.50 s, steam 5.00 s, the rise in bar 5."""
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
# harmony, one chord a bar: Dm | Dm | Gm | A | A7  (the last bar leans back into Dm at the join)
CH=[(38,[62,65,69]),(38,[62,65,69]),(43,[62,67,70]),(45,[61,64,69]),(45,[61,64,67])]
for b,(root,ch) in enumerate(CH):
    t0=b*BAR
    add(thump(),t0,0,0.5); add(pizz(root,1.2,0.45),t0,0,0.6)                 # oom: the boiler
    for k in (1,2):                                                              # pah pah
        for q,m in enumerate(ch): add(pizz(m,0.5,0.6),t0+k*BEAT,(-0.3,0.0,0.3)[q],0.26)
    for k in range(3): add(tick(),t0+k*BEAT+0.25,0.5,0.05)                       # the ratchet, off the beat
# the tune
TUNE=[(0.0,74,.9),(1.0,77,.5),                       # bar 1: he is offered up ... (gulp on beat 2)
      (1.5,81,.5),(2.0,79,.5),(2.5,77,.5),           # bar 2: down the glass
      (3.0,76,.5),(3.5,74,.5),(4.0,70,.6),           # bar 3: further down
      (5.5,69,.5),                                   # bar 4: (boom, steam) one note as it cools
      (6.0,69,.5),(6.5,73,.5),(7.0,76,.5),(7.25,79,.4)]   # bar 5: the next one rises, upbeat into the join
for t,m,d in TUNE: add(pizz(m,d+0.5,0.7),t,-0.15,0.62); add(pizz(m+12,d+0.3,0.8),t,0.2,0.15)
# what the picture does
add(gulp(),0.50,-0.1,0.75); add(clang(),0.53,-0.25,0.10)
add(noise(0.5,1500,7000,0.12),0.72,0.0,0.05)                                   # a hiss after the swallow
for k,t in enumerate((3.0,3.5,4.0)): add(thump(70-8*k,0.4),t,0.1,0.25)          # going down
add(boom(),4.50,0,0.6); add(noise(0.3,60,400,0.08),4.50,0,0.35)
add(noise(1.6,2500,9000,0.45),5.00,0.15,0.11)                                   # steam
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
GAIN=os.environ.get("GAIN","13.5"); LIM=os.environ.get("LIM","0.62")          # limit 0.62 = -4.2 dBFS in the WAV: AAC overshoots it
save(OUT+"/raw3.wav",mix/np.abs(mix).max()*0.5)
subprocess.run(["ffmpeg","-y","-v","error","-i",OUT+"/raw3.wav","-af","highpass=f=30,lowpass=f=15000,volume=%sdB,alimiter=limit=%s:attack=3:release=60:level=disabled"%(GAIN,LIM),OUT+"/lim3.wav"],check=True)
mid=load(OUT+"/lim3.wav")[n:2*n].copy()
print("wrap step in the WAV: %.4f"%float(np.abs(mid[0]-mid[-1]).max()))
save(OUT+"/waltz_loop.wav",mid); save(OUT+"/waltz_loop_x3.wav",np.concatenate([mid,mid,mid]))
