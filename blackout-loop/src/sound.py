"""blackout sound, on the picture's clock (30 fps, 225 frames, five bars of 3/4 at 120 BPM).
The machine: the flywheel's ratchet on every beat (accent on the downbeat), the brain's soft thud
each time the tube's wave arrives, the shutter's clank when it lands (2.4 s) and its small bounce,
a hiss of steam with it and a smaller one when it lets go (5.2 s), the whoomp of the light coming back.
Under it a low drone whose pitches fit whole cycles into 7.5 s; it sinks while the shutter is shut.
Written over three cycles with the middle kept, so the tails cross the seam."""
import os, re, subprocess, wave, numpy as np
from scipy.signal import lfilter, butter
SR=48000; FPS=30; N=225; DUR=N/FPS; L=int(DUR*SR)
START=48; PUSH=120                                 # v05: the file starts at 1.6 s; the push from behind at 4.0 s
rng=np.random.default_rng(5)
T=lambda d: np.arange(int(d*SR))/SR
env=lambda t,a,tau: np.minimum(1,t/max(a,1e-6))*np.exp(-t/tau)
def bp(x,lo,hi): b,a=butter(2,[lo/(SR/2),hi/(SR/2)],'band'); return lfilter(b,a,x)
def lp(x,fc): b,a=butter(2,fc/(SR/2)); return lfilter(b,a,x)
def hp(x,fc): b,a=butter(2,fc/(SR/2),'high'); return lfilter(b,a,x)
def tick(amp,f=2400.):
    t=T(0.08); n=rng.normal(0,1,len(t))
    return amp*(np.sin(2*np.pi*f*t)*env(t,3e-4,0.007)+0.5*np.sin(2*np.pi*f*1.87*t)*env(t,3e-4,0.004)+0.7*hp(n,1500)*env(t,2e-4,0.003))
def thud(amp,f0=62.):
    t=T(0.5); f=f0+45*np.exp(-t*30)
    return amp*np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,0.004,0.11)
def clank(amp):
    t=T(1.4); y=0
    for f,a,tau in ((310,1.0,0.35),(745,0.7,0.22),(1288,0.5,0.15),(2010,0.35,0.09),(3150,0.2,0.05)):
        y=y+a*np.sin(2*np.pi*f*t+f)*env(t,5e-4,tau)
    y+=1.2*hp(rng.normal(0,1,len(t)),900)*env(t,2e-4,0.012)
    return amp*(y*0.6+thud(1.4,55.)[:len(t)].tolist().__len__()*0+np.pad(thud(1.3,52.),(0,len(t)-int(0.5*SR))))
def hiss(amp,dur):
    t=T(dur); n=bp(rng.normal(0,1,len(t)),2200,9000)
    e=np.minimum(1,t/0.02)*np.exp(-t/(dur*0.32))*(1+0.25*np.sin(2*np.pi*11*t))
    return amp*n/np.abs(n).max()*e
def whoomp(amp):
    t=T(1.6); n=rng.normal(0,1,len(t))
    sw=np.zeros_like(n); 
    for k,fc in enumerate((180,350,700,1200)):
        seg=lp(n,fc); w=np.clip(1-np.abs(t-0.12*(k+1))/0.22,0,1); sw+=seg*w
    f=38+60*np.minimum(t/0.25,1)
    boom=np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,0.06,0.45)
    e=np.minimum(1,t/0.18)*np.exp(-np.maximum(t-0.18,0)/0.5)
    return amp*(0.9*sw/np.abs(sw).max()*e+boom)
TUNE=110.4/110.0                                   # cello tuned to the drone (A = 441.6)
def cello(f,dur,amp,trem=0.0):
    """A bowed cello note: a bright string through the body's resonances, bow noise, slow vibrato."""
    t=T(dur+0.6); f=f*TUNE
    vib=1+0.004*np.sin(2*np.pi*5.2*t)*np.clip((t-0.35)/0.4,0,1)
    ph=np.cumsum(f*vib)/SR; y=0
    for h in range(1,14):
        y=y+np.sin(2*np.pi*h*ph+h*0.9)/h**1.15*(1 if h%2 else 0.8)
    y=bp(y,f*0.8,4200)
    body=bp(y,170,320)*1.4+bp(y,380,620)*0.9+bp(y,950,1400)*0.5+y*0.3
    bow=bp(rng.normal(0,1,len(t)),1500,6000)*0.05
    e=np.minimum(1,t/0.22)**1.5*np.clip((dur+0.6-t)/0.6,0,1)
    if trem: e=e*(0.6+0.4*np.abs(np.sin(np.pi*trem*t)))
    return amp*(body+bow)*e
def k_of(c):    # shutter: 1 open .. 2.7 shut (same curve as the rig)
    KC=2.7
    if c<58: return 1.0
    if c<72: p=(c-58)/14; return 1+(KC-1)*p**3
    if c<82: p=(c-72)/10; return KC+0.10*np.sin(np.pi*p)*np.exp(-2.5*p)
    if c<156: return KC
    if c<174: p=(c-156)/18; return KC-(KC-1)*(1-(1-p)**3)
    return 1.0
def events(version='A'):
    s=lambda fr: fr/FPS; ev=[]
    for b in range(15):                               # three beats a bar, the wheel's ratchet
        fr=b*15; down=b%3==0
        ev.append((s(fr),tick(0.30 if down else 0.16,2200 if down else 2650)))
    for k in range(5):                                # the wave lands in the brain
        ev.append((s(11.25+45*k),thud(0.55,58.)))
    ev.append((s(72),clank(0.52)))                     # the shutter lands on the bar (the smaller hit now)
    ev.append((s(PUSH)-0.02,thud(1.25,46.)))            # the eye hits the cap from behind: the big one
    ev.append((s(PUSH),clank(0.62)))
    for k,a in ((2,0.30),(4,0.20),(6,0.12),(8,0.07)): ev.append((s(PUSH+k),tick(a,1500+120*k)))   # the cap rattles in its hinge
    ev.append((s(PUSH+3),thud(0.55,64.)))               # the brain answers late
    ev.append((s(77),tick(0.22,1900)))                 # its bounce
    ev.append((s(70)-0.05,hiss(0.33,1.9)))             # steam as the arm trips it
    ev.append((s(156),hiss(0.18,1.4)))                 # steam as it lets go
    ev.append((s(156),tick(0.20,1700)))                # latch released
    ev.append((s(158),whoomp(0.55)))                   # light floods back
    if version=='B':                                   # the cello: A, a step up, falls to F in the dark, E waits, A again with the light
        ev+=[(1.5,cello(130.81,0.95,0.30)),(2.40,cello(87.31,1.50,0.26,trem=6.0)),(4.5,cello(82.41,0.80,0.28,trem=6.0)),
             (5.28,cello(110.0,3.75,0.32))]
    return ev
def lufs_tp(path):
    r=subprocess.run(["ffmpeg","-v","info","-i",path,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr[-2500:]
    return float(re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS",r)[-1]), float(re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS",r)[-1])
def build(version='A'):
    buf=np.zeros(3*L); EV=events(version); sh=START/FPS             # made once, so every cycle is the same sound
    for cyc in range(3):
        for t0,snd in EV:
            i=int((cyc*DUR+(t0-sh)%DUR)*SR); n=min(len(snd),len(buf)-i); buf[i:i+n]+=snd[:n]
    t=np.arange(L)/SR; fr=t*FPS
    dark=np.array([np.clip((k_of(x)-1)/1.7,0,1) for x in fr])
    dr=0
    for cyc,a in ((414,0.50),(621,0.28),(828,0.16),(1242,0.07)):   # 55.2, 82.8, 110.4, 165.6 Hz: whole cycles per 7.5 s
        f=cyc/DUR; dr=dr+a*np.sin(2*np.pi*f*t+cyc)*(1+0.08*np.sin(2*np.pi*(3/DUR)*t+cyc))
    cut=np.clip((t-PUSH/FPS)/0.01,0,1)*(1-np.clip((t-PUSH/FPS-0.45)/0.4,0,1))   # the drone stops dead with the push, comes back before the light
    dr*=0.30*(1-0.65*dark)*(1-cut)
    dr=np.roll(dr,-int(START/FPS*SR))
    mono=buf+np.tile(dr,3)
    it=T(1.6); ir=rng.normal(0,1,len(it))*np.exp(-it/0.45); ir[0]=0; ir/=np.abs(ir).sum()/5
    n2=len(mono)+len(ir); wet=np.fft.irfft(np.fft.rfft(mono,n2)*np.fft.rfft(ir,n2))[:len(mono)]
    mono=mono+0.30*wet
    mono=lp(mono,15000)
    st3=np.stack([mono,np.roll(mono,int(0.008*SR))*0.85+mono*0.15],1); st3/=np.abs(st3).max()
    os.makedirs('build',exist_ok=True); path='build/blackout_loop%s.wav'%('' if version=='A' else '_cello')
    from scipy.signal import resample_poly
    from scipy.ndimage import maximum_filter1d
    pk=maximum_filter1d(np.abs(st3).max(1),int(0.006*SR))
    a_rel=np.exp(-1/(0.08*SR))
    def smooth(g):                     # gain may drop at once (the window looks ahead), recovers over 80 ms
        out=np.empty_like(g); p=1.0
        for i in range(len(g)):
            p=g[i] if g[i]<p else a_rel*p+(1-a_rel)*g[i]; out[i]=p
        return out
    pk_s=pk[::16]
    for thr in (0.6,0.45,0.34,0.26,0.20,0.16,0.13):
        g=smooth(np.minimum(1,thr/np.maximum(pk_s,1e-6))); g=np.repeat(g,16)[:len(st3)]
        g=np.roll(g,-int(0.003*SR))     # look ahead by half the window
        st=(st3*g[:,None])[L:2*L]
        tp=np.abs(resample_poly(np.vstack([st,st,st]),4,1,axis=0)).max()
        st=st/tp*10**(-1.5/20)
        pcm=(st*32767).astype(np.int16)
        with wave.open(path,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
        lu,tpm=lufs_tp(path)
        if lu>=-14.8: break
    drive=thr
    with wave.open(path.replace('.wav','_x3.wav'),'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate([pcm]*3).tobytes())
    print('%s %.2f s limit %.2f  %.1f LUFS  true peak %.1f dBFS  wrap step %.4f'%(path,len(pcm)/SR,drive,lu,tpm,float(np.abs(st[0]-st[-1]).max())))
if __name__=='__main__':
    import sys
    build(sys.argv[1] if len(sys.argv)>1 else 'A')
