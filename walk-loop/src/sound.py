"""AUTOPILOT. sound, on the picture's clock (30 fps, 225 frames = five bars of 3/4 at 120 BPM).
Grill picks: muffled "pf" puffs (the user's own recording, take 5, alternating with 3 and 6), mechanical ticks,
the brain's squish, pop and klonk, the propeller's whirr, a quiet music-box waltz. The waltz stops dead when the
brain pops, the runaway gets a broken double-speed scramble, and after the klonk the tune is back on its own clock.
The gag reads on mute; the sound only supports it. Written over three cycles, middle kept."""
import os, re, subprocess, sys, wave, numpy as np
from scipy.signal import lfilter, butter, resample_poly
from scipy.ndimage import maximum_filter1d
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL
from paths import data
SR=48000; FPS=30; N=225; DUR=N/FPS; L=int(DUR*SR)
rng=np.random.default_rng(11)
T=lambda d: np.arange(int(d*SR))/SR
env=lambda t,a,tau: np.minimum(1,t/max(a,1e-6))*np.exp(-t/tau)
def bp(x,lo,hi): b,a=butter(2,[lo/(SR/2),hi/(SR/2)],'band'); return lfilter(b,a,x)
def lp(x,fc): b,a=butter(2,fc/(SR/2)); return lfilter(b,a,x)
def hp(x,fc): b,a=butter(2,fc/(SR/2),'high'); return lfilter(b,a,x)
def wav(name):
    with wave.open(data('snd/'+name)) as w: x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768
    return x/np.abs(x).max()
PF={k:wav('pf_%d.wav'%k) for k in (3,5,6)}
# ---- the machine
def tock(amp,f=900.):                                   # a heel on the wooden slats: a short hollow knock
    t=T(0.12); y=np.sin(2*np.pi*f*t)*env(t,4e-4,0.018)+0.6*np.sin(2*np.pi*f*2.3*t)*env(t,3e-4,0.008)
    return amp*(y+0.5*bp(rng.normal(0,1,len(t)),600,2500)*env(t,2e-4,0.006))
def tick(amp,f=2600.):
    t=T(0.06); return amp*(np.sin(2*np.pi*f*t)*env(t,3e-4,0.006)+0.6*hp(rng.normal(0,1,len(t)),2000)*env(t,2e-4,0.003))
def squish(amp,dur=0.14):                              # the brain squats in its tray
    t=T(dur); n=bp(rng.normal(0,1,len(t)),300,1800); f=220*(1-0.3*t/dur)
    return amp*(0.7*n/np.abs(n).max()+0.5*np.sin(2*np.pi*np.cumsum(f)/SR))*np.sin(np.pi*t/dur)**1.5
def pop(amp):                                           # off it goes: a cork pop and a rising slide-whistle blip
    t=T(0.35); f=500+1400*np.clip(t/0.25,0,1)**0.7
    y=0.8*bp(rng.normal(0,1,len(t)),800,4000)*env(t,2e-4,0.012)+0.45*np.sin(2*np.pi*np.cumsum(f)/SR)*np.clip(t/0.02,0,1)*np.clip((0.3-t)/0.08,0,1)
    return amp*y
def klonk(amp,base=196.):                              # the brain lands in the brass tray
    t=T(1.0); y=sum(a*np.sin(2*np.pi*base*m*t+m)*env(t,6e-4,tau) for m,a,tau in ((1,1,0.35),(2.76,0.6,0.2),(5.4,0.35,0.1),(8.9,0.2,0.05)))
    thump=np.sin(2*np.pi*np.cumsum(70+60*np.exp(-t*40))/SR)*env(t,0.003,0.08)
    return amp*(0.55*y+0.8*thump+0.4*bp(rng.normal(0,1,len(t)),300,1500)*env(t,3e-4,0.02))
def whirr(speed):                                       # the propeller: blade-pass buzz whose pitch follows its speed
    t=np.arange(L)/SR; c=t*FPS
    w=np.array([TL._prop_speed(x) for x in c[::48]]); w=np.interp(np.arange(L),np.arange(0,L,48),w)
    bpf=w*FPS/np.pi*2                                   # two blades: passes a second
    ph=2*np.pi*np.cumsum(bpf)/SR; buzz=np.sin(ph)+0.5*np.sin(2*ph)+0.25*np.sign(np.sin(ph))
    air=bp(rng.normal(0,1,L),400,3000)
    a=np.clip(w/0.9,0,1)
    return speed*(lp(buzz,1800)*0.6+0.5*air*a)*a
def chain_rattle(amp):                                  # the chain: tiny clicks at link rate, louder and faster in the run
    t=np.arange(L)/SR; c=t*FPS
    v=np.array([TL.belt(x+0.5)-TL.belt(x-0.5) for x in c[::160]]); v=np.interp(np.arange(L),np.arange(0,L,160),v)
    rate=v*FPS/24.6                                     # one link (24.6 px) a click
    ph=np.cumsum(rate)/SR; idx=np.where(np.diff(np.floor(ph))>0)[0]
    y=np.zeros(L); cl=tick(1,3400)
    for i in idx:
        n=min(len(cl),L-i); y[i:i+n]+=cl[:n]*rng.uniform(0.5,1)
    return amp*y*(0.5+0.5*np.clip((v-8)/20,0,1))
def strikes():
    out=[]; prev=TL.phases(0.0)
    for c in np.arange(0.25,N+0.25,0.25):
        ph=TL.phases(c)
        for k in (0,1):
            if ph[k]<prev[k]: out.append((c%N,k))
        prev=ph
    return out
def events():
    s=lambda fr: fr/FPS; ev=[]
    for c,k in strikes():
        run=TL.bump(c); ev.append((s(c),tock(0.10+0.05*run,820+120*k+60*run)))
    # gas: take 5 is the engine; 3 and 6 between; the two starters and the last little one quieter
    order=[3,6,5,5,3,5,6,5]
    for i,t0 in enumerate(TL.PUFFS):
        a=0.42 if i<2 else 0.60; ev.append((s(t0)-0.03,a*PF[order[i%len(order)]]))
    ev.append((s(TL.TEASE_PUFF)-0.03,0.30*PF[6]))
    # the brain: squat, pop, klonk, two small bounces; on the tray it fidgets near the end
    ev.append((s(8),squish(0.22))); ev.append((s(12),pop(0.30)))
    ev.append((s(TL.LAND),klonk(0.42))); ev.append((s(TL.LAND+8),klonk(0.16,233.))); ev.append((s(TL.LAND+14),klonk(0.07,262.)))
    for t0,top in TL.TEASE:
        ev.append((s(t0-4),squish(0.10,0.10))); ev.append((s(t0+9),klonk(0.05+top/400,262.)))
    return ev
# ---- the music box: a small waltz in G, comb-tines and a soft low tine on each downbeat
def hz(n): return 440*2**((n-69)/12)
def tine(note,amp,detune=0.0):
    f=hz(note)*(1+detune); t=T(1.4)
    y=sum(a*np.sin(2*np.pi*f*m*t)*env(t,3e-4,tau) for m,a,tau in ((1,1,0.9),(3.0,0.25,0.25),(5.9,0.12,0.08)))
    return amp*y
BEAT=0.5
MEL=[(0,79),(1,83),(2,86),(3,84),(4,83),(4.5,81),(5,79),(6,81),(7,83),(8,79),(9,76),(10,79),(11,78),(12,79),(13,74),(14,78)]
BASS=[(0,55),(3,52),(6,50),(9,48),(12,50)]
STOP,RESUME=12/FPS,TL.LAND/FPS
def music():
    ev=[]
    for b,n in MEL+[(b,n) for b,n in BASS]:
        t0=b*BEAT; a=0.13 if n>60 else 0.10
        if STOP-0.02<=t0<RESUME: continue               # the brain is out: the tune stops dead
        ev.append((t0,tine(n,a)))
    # the runaway: the box's comb at double speed and out of step, notes skipping and going sour
    t0=22/FPS
    while t0<RESUME-0.12:
        n=MEL[int(rng.integers(len(MEL)))][1]+int(rng.choice([0,0,-1,1,12]))
        ev.append((t0,tine(n,0.09,rng.uniform(-0.03,0.03)))); t0+=BEAT/4*rng.uniform(0.8,1.3)
    return ev
# ---- bass and rhythm: calm under the walk, then the last two bars wind up into frame 0, where the brain goes.
# Bar 1 opens on the hit and falls silent at the pop; bars 2-3 a soft bass; bar 4 a kick joins; bar 5 eighths that
# climb, hats in sixteenths and a snare roll swelling to the join. The hit lands on frame 0 (written on each cycle).
def bass(note,dur,amp):
    t=T(dur+0.15); f=hz(note); ph=np.cumsum(np.full(len(t),f))/SR
    saw=2*(ph%1)-1; y=lp(saw,650)*0.8+np.sin(2*np.pi*ph)*0.9                  # harmonics so a phone speaker hears it
    return amp*y*np.clip(t/0.006,0,1)*np.exp(-t/0.35)*np.clip((dur+0.1-t)/0.08,0,1)
def kick(amp):
    t=T(0.4); f=48+110*np.exp(-t*28); return amp*(np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,0.002,0.16)+0.3*hp(rng.normal(0,1,len(t)),3000)*env(t,1e-4,0.004))
def snare(amp):
    t=T(0.2); n=bp(rng.normal(0,1,len(t)),1200,7000); return amp*(n/np.abs(n).max()*env(t,5e-4,0.05)+0.4*np.sin(2*np.pi*190*t)*env(t,1e-3,0.03))
def hat(amp):
    t=T(0.06); n=hp(rng.normal(0,1,len(t)),6500); return amp*n/np.abs(n).max()*env(t,2e-4,0.012)
def riser(amp,dur):
    t=T(dur); n=rng.normal(0,1,len(t)); y=np.zeros(len(t))
    for k in range(8):                                                           # a noise sweep opening upward
        a,b=int(k*len(t)/8),int((k+1)*len(t)/8); y[a:b]=bp(n[a:b],400+500*k,1200+1100*k)
    return amp*y/np.abs(y).max()*(t/dur)**2
def rhythm():
    ev=[]; bt=BEAT; ROOT=[43,40,38,36,38]
    ev+= [(0.0,kick(0.55)),(0.0,bass(31,0.9,0.40))]                              # frame 0: the hit as the brain squats
    for bar in (1,2):
        r=ROOT[bar]; ev+=[(bar*1.5,bass(r,0.9,0.30)),(bar*1.5+2*bt,bass(r+7,0.4,0.18))]
    r=ROOT[3]
    for b in range(3):
        ev.append((4.5+b*bt,bass(r if b==0 else r+(7 if b==1 else 12),0.45,0.30)))
        ev.append((4.5+b*bt,kick(0.30 if b==0 else 0.16)))
        ev.append((4.5+b*bt+bt/2,hat(0.05)))
    line=[38,38,40,40,42,42]                                                     # bar 5: D D E E F# F#, eighths climbing to G
    for i,n in enumerate(line):
        t0=6.0+i*bt/2; ev.append((t0,bass(n,0.22,0.26+0.03*i)))
        if i%2==0: ev.append((t0,kick(0.30+0.08*i/2)))
    for i in range(12):                                                          # sixteenth hats, getting louder
        ev.append((6.0+i*bt/4,hat(0.04+0.05*i/11)))
    for i in range(8):                                                           # the snare rolls over the last beat
        ev.append((7.0+i*bt/8,snare(0.06+0.16*(i/7)**1.5)))
    ev.append((6.0,riser(0.10,1.5)))
    return ev
def lufs_tp(path):
    r=subprocess.run(["ffmpeg","-v","info","-i",path,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr[-2500:]
    return float(re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS",r)[-1]), float(re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS",r)[-1])
def build(path='build/autopilot.wav'):
    buf=np.zeros(3*L); mus=np.zeros(3*L); EV=events(); MU=music()+rhythm()
    for cyc in range(3):
        for dst,lst in ((buf,EV),(mus,MU)):
            for t0,snd in lst:
                i=int(round((cyc*DUR+t0)*SR)); i=max(i,0); n=min(len(snd),len(dst)-i); dst[i:i+n]+=snd[:n]
    loopy=np.tile(whirr(0.10)+chain_rattle(0.035),3)
    mono=buf+loopy+0.55*mus
    it=T(0.9); ir=rng.normal(0,1,len(it))*np.exp(-it/0.22); ir[0]=0; ir/=np.abs(ir).sum()/4
    n2=len(mono)+len(ir); wet=np.fft.irfft(np.fft.rfft(mono,n2)*np.fft.rfft(ir,n2))[:len(mono)]
    mono=lp(hp(mono+0.22*wet,40),15000)
    st3=np.stack([mono,np.roll(mono,int(0.008*SR))*0.85+mono*0.15],1); st3/=np.abs(st3).max()
    pk=maximum_filter1d(np.abs(st3).max(1),int(0.006*SR)); a_rel=np.exp(-1/(0.08*SR/16))
    def smooth(g):
        out=np.empty_like(g); p=1.0
        for i in range(len(g)):
            p=g[i] if g[i]<p else a_rel*p+(1-a_rel)*g[i]; out[i]=p
        return out
    pk_s=pk[::16]
    for thr in (0.6,0.45,0.34,0.26,0.20,0.16,0.13,0.10,0.08):
        g=smooth(np.minimum(1,thr/np.maximum(pk_s,1e-6))); g=np.repeat(g,16)[:len(st3)]; g=np.roll(g,-int(0.003*SR))
        st=(st3*g[:,None])[L:2*L]
        tp=np.abs(resample_poly(np.vstack([st,st,st]),4,1,axis=0)).max(); st=st/tp*10**(-3.2/20)
        pcm=(st*32767).astype(np.int16)
        with wave.open(path,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
        lu,tpm=lufs_tp(path)
        if lu>=-14.9: break
    with wave.open(path.replace('.wav','_x3.wav'),'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate([pcm]*3).tobytes())
    print('%s limit %.2f  %.1f LUFS  true peak %.1f dBFS  wrap step %.4f  cycles 2/3 differ %.2e'%(path,thr,lu,tpm,float(np.abs(st[0]-st[-1]).max()),float(np.abs(buf[L:2*L]-buf[2*L:]).max())))
if __name__=='__main__': os.makedirs('build',exist_ok=True); build()
