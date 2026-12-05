"""NO SWEAT sound, on the picture's clock (30 fps, 225 frames, five bars of 3/4 at 120 BPM).
The cue list from the audits: the lever creaks under strain, the piston thumps when it lands, the first valve clicks,
the lever springs back, the valve bank clicks in four groups left to right, pressure hisses, beads plip as they
appear, a wet tick when the drop catches under the brow, a sharp comic hit when it touches the lashes, the machine
stops dead while the eye is squeezed, the drips plink on the works, the hum comes back.
Written over three cycles with the middle kept, so the tails cross the seam; events made once."""
import os, re, subprocess, wave, numpy as np
import timeline as clock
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
def events():
    s=lambda fr: fr/FPS; ev=[]
    for k in range(5): ev.append((s(45*k),thud(0.16,48.,0.2)))         # the works' slow beat, one a bar
    ev.append((s(11),creak(0.20,0.27)))                                # he takes the knob
    ph=np.array([clock.pump_phase(c) for c in np.arange(0,N,0.25)])    # the cylinder chuffs once a stroke
    for k in range(1,clock.PUMPS):
        i=int(np.argmax(ph>=k)); ev.append((s(i*0.25),thud(0.13,85.,0.045)))
    for c0 in clock.CLAPS: ev.append((s(c0),pat(0.16)))                # he dusts off his hands
    ev.append((s(25),creak(0.30,0.68)))                                # the push under strain
    ev.append((s(46)-0.01,thud(0.95,52.))); ev.append((s(46),clank(0.45,260)))   # the lever lands, the piston jumps
    ev.append((s(48),tick(0.34,2300)))                                 # one valve opens
    ev.append((s(50),plip(0.22,1250)))                                 # the bead swelling above it
    ev.append((s(66),twang(0.30))); ev.append((s(66),tick(0.22,1600))) # the lever springs back
    for g in range(4):                                                 # the bank clicks open, left to right
        for j in range(4): ev.append((s(80+5*g)+0.012*j,tick(0.20-0.03*j,2000+180*g+90*j)))
    ev.append((s(82),hiss(0.16,2.2)))                                  # pressure behind the outlets
    r=np.random.default_rng(3)
    for t0 in np.sort(r.uniform(s(84),s(128),26)): ev.append((t0,plip(r.uniform(0.05,0.11),r.uniform(1100,2300))))
    ev.append((s(114),plip(0.18,700)))                                 # two beads merge
    ev.append((s(146),wet(0.30)))                                      # caught under the brow
    ev.append((s(155),sting(0.55),1))                                  # the comic hit on the lashes (not ducked)
    for k,fr in enumerate((176,180,184)): ev.append((s(fr),plink(0.22-0.04*k,2100+260*k),1))   # drips land on the works (not ducked)
    return ev
# ---- the tune (grill: flute and pizzicato, quiet; it climbs a semitone a bar in the flood and breaks off at the lashes)
MUSIC_GAIN=0.5                                        # about 6 dB under the effects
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
def music():
    b=0.5; ev=[]                                      # one beat = 0.5 s = 15 frames; five bars of 3/4
    mel=[(0,69,1),(1,72,1),(2,77,1),                  # bar 1 (F): A C F
         (3,76,1),(4,74,.5),(4.5,72,.5),(5,69,1),     # bar 2: E D-C A
         (6,70,1),(7,73,1),(8,78,1),                  # bar 3: the flood, a semitone up
         (9,71,1),(10,74,1)]                          # bar 4: up again; it breaks off at 5.27 s on the D
    mel+=[(13,64,.5),(13.5,65,.5),(14,67,1)]          # bar 5: a pickup E F G back into the A of frame 0
    for beat,n,d in mel: ev.append((beat*b,flute(n,d*b,0.30)))
    bass=[(0,41),(3,36),(6,42),(9,43),(14,36)]        # F, C, F#, G; a C to lead back in
    chords=[(1,(57,60)),(2,(57,60)),(4,(58,64)),(5,(58,64)),(7,(58,61)),(8,(58,61)),(10,(59,62))]
    for beat,n in bass: ev.append((beat*b,pizz(n,0.55)))
    for beat,ns in chords:
        for n in ns: ev.append((beat*b,pizz(n,0.22)))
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
    heat=0.6+0.4*np.clip(fr/46,0,1)*(1-np.clip((fr-60)/60,0,1))
    stop=np.clip((fr-157.9)/0.45,0,1)*(1-np.clip((fr-170)/14,0,1))       # the machine stops dead while the eye is squeezed (15 ms)
    hum=0.22*hum*heat*(1-stop)
    buf=buf*np.tile(1-0.85*stop,3)                                       # and so do the works' own sounds
    cut=clock.tune_cut(fr)                                               # shut through the squeeze; open on the frame the eye opens
    mus=mus*np.tile(cut,3)
    mono=buf+keep+np.tile(hum,3)+MUSIC_GAIN*mus
    it=T(1.2); ir=rng.normal(0,1,len(it))*np.exp(-it/0.30); ir[0]=0; ir/=np.abs(ir).sum()/4
    n2=len(mono)+len(ir); wet_=np.fft.irfft(np.fft.rfft(mono,n2)*np.fft.rfft(ir,n2))[:len(mono)]
    mono=lp(mono+0.25*wet_,15000)
    st3=np.stack([mono,np.roll(mono,int(0.008*SR))*0.85+mono*0.15],1); st3/=np.abs(st3).max()
    os.makedirs('build',exist_ok=True); path='build/no_sweat.wav'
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
