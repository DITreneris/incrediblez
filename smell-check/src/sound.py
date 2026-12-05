"""SMELL CHECK. sound, on the picture's clock (30 fps, 225 frames = five bars of 3/4 at 120 BPM).
Grill pick: three different sniffs, three different exits, belt ticks, a quiet bassoon-and-pizzicato tune.
The gag reads on mute; the sound only supports it. Written over three cycles, middle kept."""
import os, re, subprocess, wave, numpy as np
from scipy.signal import lfilter, butter, resample_poly
from scipy.ndimage import maximum_filter1d
SR=48000; FPS=30; N=225; DUR=N/FPS; L=int(DUR*SR)
rng=np.random.default_rng(7)
T=lambda d: np.arange(int(d*SR))/SR
env=lambda t,a,tau: np.minimum(1,t/max(a,1e-6))*np.exp(-t/tau)
def bp(x,lo,hi): b,a=butter(2,[lo/(SR/2),hi/(SR/2)],'band'); return lfilter(b,a,x)
def lp(x,fc): b,a=butter(2,fc/(SR/2)); return lfilter(b,a,x)
def hp(x,fc): b,a=butter(2,fc/(SR/2),'high'); return lfilter(b,a,x)
def tick(amp,f=2400.):
    t=T(0.08); n=rng.normal(0,1,len(t))
    return amp*(np.sin(2*np.pi*f*t)*env(t,3e-4,0.007)+0.5*np.sin(2*np.pi*f*1.87*t)*env(t,3e-4,0.004)+0.7*hp(n,1500)*env(t,2e-4,0.003))
def thud(amp,f0=62.,tau=0.11):
    t=T(0.6); f=f0+45*np.exp(-t*30)
    return amp*np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,0.004,tau)
def clank(amp,base=310):
    t=T(1.0); y=0
    for m,a,tau in ((1,1.0,0.28),(2.4,0.7,0.18),(4.15,0.5,0.12),(6.5,0.3,0.07)):
        y=y+a*np.sin(2*np.pi*base*m*t+m)*env(t,5e-4,tau)
    return amp*0.6*(y+1.2*hp(rng.normal(0,1,len(t)),900)*env(t,2e-4,0.01))
def creak(amp,dur):
    """a lever turning hard in its bearing: a slow stick-slip saw through a wooden-metal body"""
    t=T(dur); f=95+40*t/dur; ph=np.cumsum(f*(1+0.08*np.sin(2*np.pi*7*t)))/SR
    saw=2*(ph%1)-1; y=bp(saw,300,2600)+0.4*bp(saw,900,1400)
    e=np.minimum(1,t/0.08)*np.clip((dur-t)/0.05,0,1)*(0.7+0.3*np.sin(2*np.pi*3.3*t)**2)
    return amp*y/np.abs(y).max()*e
def twang(amp):
    t=T(0.7); f=180*(1+0.25*np.exp(-t*12)); y=np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,0.002,0.16)*(1+0.5*np.sin(2*np.pi*22*t))
    return amp*(y+0.5*tick(1,1300)[:len(t)].sum()*0)
def hiss(amp,dur):
    t=T(dur); n=bp(rng.normal(0,1,len(t)),2500,9000)
    e=np.minimum(1,t/0.15)*np.clip((dur-t)/(dur*0.5),0,1)
    return amp*n/np.abs(n).max()*e
def plip(amp,f=1400.):
    t=T(0.12); fr=f*(1+1.6*np.exp(-t*60)); return amp*np.sin(2*np.pi*np.cumsum(fr)/SR)*env(t,0.002,0.025)
def wet(amp):
    t=T(0.15); n=bp(rng.normal(0,1,len(t)),700,3500); p=np.pad(plip(0.6,900),(0,len(t)))[:len(t)]; return amp*(n/np.abs(n).max()*env(t,0.002,0.02)+p)
def sting(amp):
    """the comic hit when the drop touches the lashes: a pinched brass stab and a snap"""
    t=T(0.9); y=0
    for f,a in ((523.3,1.0),(554.4,0.8),(830.6,0.6),(1108.7,0.35)):
        y=y+a*np.sin(2*np.pi*f*t*(1-0.04*np.minimum(t/0.5,1)))*env(t,0.004,0.18)
    return amp*(0.5*y+0.9*hp(rng.normal(0,1,len(t)),2000)*env(t,1e-4,0.01))
def plink(amp,f=2100.):
    t=T(0.5); y=sum(a*np.sin(2*np.pi*f*m*t)*env(t,2e-4,tau) for m,a,tau in ((1,1,0.12),(2.76,0.5,0.06),(5.4,0.25,0.03)))
    return amp*y
def pat(amp):
    t=T(0.06); n=bp(rng.normal(0,1,len(t)),400,3000); return amp*n/np.abs(n).max()*env(t,5e-4,0.012)

import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import anim as A
def sniff(amp,dur,lo=1800,hi=5200,rise=1.0):
    """an inhale through the nose: filtered breath that swells and lifts in pitch"""
    t=T(dur); n=rng.normal(0,1,len(t)); y=bp(n,lo,hi)+0.6*bp(n,lo*1.6,hi*1.2)*np.clip(t/dur,0,1)*rise
    e=np.clip(t/(dur*0.7),0,1)**1.5*np.clip((dur-t)/0.04,0,1)
    return amp*y/np.abs(y).max()*e
def urgh(amp):
    """the fish: a sour brass blat bending down"""
    t=T(0.45); f=233*(1-0.18*np.clip(t/0.4,0,1)); ph=2*np.pi*np.cumsum(f)/SR
    y=np.sign(np.sin(ph))*0.5+np.sin(2*ph)*0.3; y=lp(y,1800)
    return amp*y*env(t,0.01,0.22)
def squeak(amp):
    t=T(0.09); f=2600*(1+0.4*np.sin(np.pi*t/0.09)); return amp*np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/0.09)
def rattle(amp):
    """fish bones landing in the brass bin: a dry clatter"""
    y=np.zeros(int(0.35*SR))
    for k in range(7):
        c=tick(rng.uniform(0.4,1.0),rng.uniform(1800,3600)); i=int(rng.uniform(0,0.18)*SR); n=min(len(c),len(y)-i); y[i:i+n]+=c[:n]
    return amp*y
def glass(amp):
    t=T(1.2); y=sum(a*np.sin(2*np.pi*f*t)*env(t,3e-4,tau) for f,a,tau in ((2350,1,0.5),(3720,0.6,0.3),(5480,0.35,0.18)))
    return amp*y
def whoosh(amp,dur=0.35):
    t=T(dur); n=bp(rng.normal(0,1,len(t)),500,2500); return amp*n/np.abs(n).max()*np.sin(np.pi*t/dur)**2
def zap(amp):
    """the lamp's verdict: a short electric flicker"""
    t=T(0.18); y=np.sign(np.sin(2*np.pi*120*t))*bp(rng.normal(0,1,len(t)),3000,8000)
    return amp*y*env(t,0.002,0.05)
def events():
    s=lambda fr: fr/FPS; ev=[]
    for k in range(5): ev.append((s(45*k),thud(0.10,50.,0.16)))           # the machine's slow beat, one a bar
    for k,(st,L) in enumerate(zip(A.START,A.LEN)):                         # each belt step: three ratchet clicks, a jolt on arrival
        m0=st+L-15
        for j in range(3): ev.append((s(m0+2+4*j),tick(0.12,1500+120*j)))
        ev.append((s(st+L-1),thud(0.16,90.,0.05)))
        ev.append((s(st+L-29),zap(0.14)))                                  # the lamp flashes the verdict
    # fish: short dreamy sniff, the stink hits, eyes pop, pinch, recoil, bones into the bin
    ev.append((s(0),sniff(0.16,0.18)))
    ev.append((s(6),urgh(0.30)))
    ev.append((s(12),squeak(0.16)))
    ev.append((s(21),creak(0.16,0.25)))
    ev.append((s(41),rattle(0.30))); ev.append((s(41),thud(0.20,140.,0.06)))
    # rose: one long sniff, then it slides through the gate
    r0=A.START[1]; ev.append((s(r0+14),sniff(0.20,1.0,1400,4200)))
    ev.append((s(r0+48),whoosh(0.10)))
    # perfume: three rising sniffs, it slides through with a glassy chime
    p0=A.START[2]
    for i,(t0,a) in enumerate(((6,0.13),(15,0.17),(24,0.22))): ev.append((s(p0+t0),sniff(a,0.24,1900+400*i,5600+600*i)))
    ev.append((s(p0+63),glass(0.12))); ev.append((s(p0+63),whoosh(0.08)))
    for k,a in enumerate(A.ENTRY_AT): ev.append((s(A.START[k]+a),whoosh(0.07,0.4)))    # the next item sucked in
    return ev
MUSIC_GAIN=0.45
def hz(n): return 440*2**((n-69)/12)
def flute(note,dur,amp):
    t=T(dur+0.25); f=hz(note)*(1+0.004*np.sin(2*np.pi*5.2*t)*np.clip((t-0.12)/0.2,0,1))
    ph=2*np.pi*np.cumsum(f)/SR; y=np.sin(ph)+0.22*np.sin(2*ph)+0.07*np.sin(3*ph)
    br=bp(rng.normal(0,1,len(t)),1500,6000)*0.05
    e=np.clip(t/0.045,0,1)*np.clip((dur+0.06-t)/0.12,0,1)
    return amp*(y+br)*e
def pizz(note,amp):
    f=hz(note); p=max(2,int(SR/f)); n=int(0.9*SR)
    x=np.zeros(n); x[:p]=rng.uniform(-1,1,p)
    for i in range(p,n): x[i]=0.497*(x[i-p]+x[i-p+1]) if i-p+1<n else x[i]
    return amp*lp(x,3000)*np.exp(-np.arange(n)/SR/0.35)
def bassoon(note,dur,amp):
    t=T(dur+0.2); f=hz(note)*(1+0.005*np.sin(2*np.pi*5*t)*np.clip((t-0.1)/0.2,0,1))
    ph=np.cumsum(f)/SR; saw=2*(ph%1)-1; y=lp(saw,900)+0.3*bp(saw,400,1200)
    e=np.clip(t/0.05,0,1)*np.clip((dur+0.05-t)/0.12,0,1)
    return amp*y/np.abs(y).max()*e
def music():
    b=0.5; ev=[]
    mel=[(0,55,1),(1,50,1),(2,47,1),                      # bar 1 (G): a sour drop for the fish
         (3,52,.5),(3.5,54,.5),(4,55,1),(5,57,1),        # bar 2: picks itself up
         (6,59,1),(7,62,1),(8,59,1),                      # bar 3: the rose
         (9,60,1),(10,64,1),(11,62,1),                    # bar 4: the perfume climbs
         (12,59,1),(13,57,.5),(13.5,55,.5),(14,54,1)]     # bar 5: sinks into the swoon, the F# leads back to G
    for beat,n,d in mel: ev.append((beat*b,bassoon(n,d*b,0.30)))
    bass=[(0,43),(3,48),(6,40),(9,45),(12,38)]
    chords=[(1,(59,62)),(2,(59,62)),(4,(60,64)),(5,(60,64)),(7,(59,64)),(8,(59,64)),(10,(60,64)),(11,(57,60)),(13,(57,62)),(14,(57,60))]
    for beat,n in bass: ev.append((beat*b,pizz(n,0.5)))
    for beat,ns in chords:
        for n in ns: ev.append((beat*b,pizz(n,0.18)))
    return ev
def lufs_tp(path):
    r=subprocess.run(["ffmpeg","-v","info","-i",path,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr[-2500:]
    return float(re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS",r)[-1]), float(re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS",r)[-1])
def build():
    mus=np.zeros(3*L); buf=np.zeros(3*L); keep=np.zeros(3*L); EV=events(); MU=music()
    for cyc in range(3):
        for e in EV:
            t0,snd=e[0],e[1]; dst=keep if len(e)>2 else buf
            i=int(round((cyc*DUR+t0)*SR)); n=min(len(snd),len(dst)-i); dst[i:i+n]+=snd[:n]
        for t0,snd in MU:
            i=int(round((cyc*DUR+t0)*SR)); n=min(len(snd),len(buf)-i); mus[i:i+n]+=snd[:n]
    t=np.arange(L)/SR; fr=t*FPS
    hum=0
    for cyc,a in ((450,0.45),(675,0.25),(900,0.15),(1350,0.06)):        # 60, 90, 120, 180 Hz: whole cycles per 7.5 s
        hum=hum+a*np.sin(2*np.pi*(cyc/DUR)*t+cyc)
    hum=0.12*hum
    mono=buf+keep+np.tile(hum,3)+MUSIC_GAIN*mus
    it=T(1.2); ir=rng.normal(0,1,len(it))*np.exp(-it/0.30); ir[0]=0; ir/=np.abs(ir).sum()/4
    n2=len(mono)+len(ir); wet_=np.fft.irfft(np.fft.rfft(mono,n2)*np.fft.rfft(ir,n2))[:len(mono)]
    mono=lp(mono+0.25*wet_,15000)
    st3=np.stack([mono,np.roll(mono,int(0.008*SR))*0.85+mono*0.15],1); st3/=np.abs(st3).max()
    os.makedirs('build',exist_ok=True); path='build/smell_check.wav'
    pk=maximum_filter1d(np.abs(st3).max(1),int(0.006*SR)); a_rel=np.exp(-1/(0.08*SR))
    def smooth(g):
        out=np.empty_like(g); p=1.0
        for i in range(len(g)):
            p=g[i] if g[i]<p else a_rel*p+(1-a_rel)*g[i]; out[i]=p
        return out
    pk_s=pk[::16]
    for thr in (0.6,0.45,0.34,0.26,0.20,0.16,0.13,0.10,0.08,0.065):
        g=smooth(np.minimum(1,thr/np.maximum(pk_s,1e-6))); g=np.repeat(g,16)[:len(st3)]; g=np.roll(g,-int(0.003*SR))
        st=(st3*g[:,None])[L:2*L]
        tp=np.abs(resample_poly(np.vstack([st,st,st]),4,1,axis=0)).max(); st=st/tp*10**(-3.2/20)                       # headroom for the AAC encoder (it overshot to 0 dBFS at -1.5)
        pcm=(st*32767).astype(np.int16)
        with wave.open(path,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
        lu,tpm=lufs_tp(path)
        if lu>=-14.9: break
    with wave.open(path.replace('.wav','_x3.wav'),'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate([pcm]*3).tobytes())
    c2=(buf[L:2*L]); c3=buf[2*L:3*L]
    print('%s limit %.2f  %.1f LUFS  true peak %.1f dBFS  wrap step %.4f  cycles 2/3 differ %.2e'%(path,thr,lu,tpm,float(np.abs(st[0]-st[-1]).max()),float(np.abs(c2-c3).max())))
if __name__=='__main__': build()
