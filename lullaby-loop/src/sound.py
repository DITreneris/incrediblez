# cradle loop sound: detuned music-box lullaby that winds down, the womb's wet squeeze, ivory creak,
# a fast heartbeat in the dark window, the blow on the glass in silence, the spring wound again.
# Events are written on the picture's own clock (0 = first push) and turned by START like the frames.
import os, re, subprocess, wave, numpy as np
from scipy.signal import lfilter, butter, resample_poly
from scipy.ndimage import maximum_filter1d
SR=48000; FPS=30; DUR=7.5; L=int(SR*DUR); START=108; HIT=180/FPS
rng=np.random.default_rng(3)
T=lambda d: np.arange(int(d*SR))/SR
def bp(x,lo,hi): b,a=butter(2,[lo/(SR/2),hi/(SR/2)],'band'); return lfilter(b,a,x)
def lp(x,fc): b,a=butter(2,fc/(SR/2)); return lfilter(b,a,x)
def hp(x,fc): b,a=butter(2,fc/(SR/2),'high'); return lfilter(b,a,x)
mf=lambda m: 440.0*2**((m-69)/12)
def box(m,amp,dur=1.6,cents=0.0,droop=0.0,slow=1.0):
    """one tine: a pure fundamental, a glassy inharmonic ping, a pluck; droop = semitones it sags over its length"""
    t=T(dur); f=mf(m)*2**(cents/1200)*2**(-droop*(t/dur)**1.5/12)*(1+0.0025*np.sin(2*np.pi*0.7*t+m))
    ph=2*np.pi*np.cumsum(f)/SR; o=0
    for k,a,d in ((1,1.0,0.75),(2.0,0.16,0.40),(3.01,0.08,0.22),(6.27,0.20,0.09)): o=o+a*np.sin(k*ph)*np.exp(-t/(d*slow))
    o[:int(0.004*SR)]+=hp(rng.normal(0,1,int(0.004*SR)),3000)*0.25
    return amp*o*np.minimum(1,t/0.002)
def squeeze(amp,dur=0.62):
    t=T(dur); e=np.sin(np.pi*np.clip(t/dur,0,1))**1.4*np.minimum(1,(dur-t)/0.1)
    n=bp(rng.normal(0,1,len(t)),220,950)*(0.6+0.4*np.sin(2*np.pi*17*t+rng.uniform(0,6)))**2
    gulp=np.sin(2*np.pi*np.cumsum(62+60*t/dur)/SR)*0.5
    return amp*e*(2.2*n+gulp)
def creak(amp,dur,r0,r1):
    t=T(dur); rate=r0+(r1-r0)*t/dur; ph=np.cumsum(rate*(1+0.25*rng.normal(0,1,len(t)).cumsum()/np.sqrt(np.arange(1,len(t)+1))))/SR
    imp=(np.diff(np.floor(ph),prepend=0)>0).astype(float)
    return amp*bp(imp,900,2600)*6*np.sin(np.pi*t/dur)**0.7
def knock(amp,f=620.):
    t=T(0.12); return amp*(np.sin(2*np.pi*f*t)*np.exp(-t/0.025)+bp(rng.normal(0,1,len(t)),800,2200)*np.exp(-t/0.006)*1.5)
def thump(amp,f0=52.): t=T(0.22); return amp*np.sin(2*np.pi*f0*t*(1-0.5*t))*np.exp(-t/0.05)
def blow(amp):
    t=T(2.0); body=np.sin(2*np.pi*np.cumsum(44+58*np.exp(-t/0.04))/SR)*np.exp(-t/0.24)
    sub=0.7*np.sin(2*np.pi*38*t)*np.exp(-t/0.30)*np.minimum(1,t/0.004)                   # the board itself
    slap=lp(rng.normal(0,1,len(t)),1100)*np.exp(-t/0.014)*2.2
    glass=sum(a*np.sin(2*np.pi*f*t+f)*np.exp(-t/d)*(1+0.3*np.sin(2*np.pi*5.5*t)) for f,a,d in ((1318,0.17,0.95),(2093,0.12,0.7),(3322,0.08,0.45),(4710,0.05,0.25)))
    return amp*(body+sub+slap+glass)
def click(amp): t=T(0.03); return amp*(bp(rng.normal(0,1,len(t)),1800,5200)*np.exp(-t/0.004)+0.5*np.sin(2*np.pi*1900*t)*np.exp(-t/0.006))
def plink(amp): t=T(0.25); return amp*np.sin(2*np.pi*np.cumsum(900+900*np.exp(-t/0.02))/SR)*np.exp(-t/0.05)
E=0.25                                   # an eighth; a bar is six of them = 45 frames
BAD={74:-38}                             # one tooth of the comb is bent
def events():
    ev=[]
    tune=[[(0,76),(2,72),(3,76),(5,74)],[(0,72),(2,69),(3,72),(5,71)],[(0,69),(2,76),(3,74),(4,72),(5,71)]]
    for b,bar in enumerate(tune):
        ev.append((b*1.5,box(57,0.21,2.0,cents=-8)))
        for e,m in bar: ev.append((b*1.5+e*E,box(m,0.39,cents=BAD.get(m,0)+rng.uniform(-9,9))))
    # the spring runs down: each note later, lower, sagging
    for t0,m,dr,c,a,sl in ((4.50,69,0.6,-20,0.36,1.1),(4.86,72,1.4,-90,0.30,1.3),(5.30,71,3.5,-190,0.23,1.6)): ev.append((t0,box(m,a,2.2,cents=c,droop=dr,slow=sl)))
    for b,a in enumerate((0.24,0.34,0.44,0.47)): ev.append((b*1.5+0.02,squeeze(a)))
    for b,a in enumerate((0.11,0.17,0.23)): ev.append((b*1.5+0.66,creak(a,0.42,70,34)))
    ev.append((4.75,creak(0.20,0.95,46,14)))                                      # held: the ivory strains, slower and slower
    for k in range(4): ev.append((5.07+k*7/FPS,thump(0.34+0.05*k))); ev.append((5.07+k*7/FPS+0.09,thump(0.2+0.03*k,46)))   # the brain's pulse in the dark
    ev.append((HIT,blow(2.6)))
    for dt,a in ((0.20,0.34),(0.40,0.2),(0.60,0.11)): ev.append((HIT+dt,knock(a)))  # the cradle rings down
    ev.append((HIT+0.02,squeeze(0.5,0.4)))
    ev.append((203/FPS+0.33,plink(0.16)))                                         # the drop
    for t0 in (6.72,6.90,7.05,7.17,7.27,7.35): ev.append((t0,click(0.18)))        # wound up again
    return ev
def lufs_tp(path):
    r=subprocess.run(["ffmpeg","-v","info","-i",path,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr[-2500:]
    return float(re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS",r)[-1]), float(re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS",r)[-1])
def build():
    sh=START/FPS; buf=np.zeros(3*L); EV=events()                                   # made once: every cycle is the same sound, so the loop closes
    for cyc in range(3):
        for t0,snd in EV:
            i=int((cyc*DUR+(t0-sh)%DUR)*SR); n=min(len(snd),len(buf)-i); buf[i:i+n]+=snd[:n]
    t=np.arange(L)/SR; ss=lambda x: (lambda u: u*u*(3-2*u))(np.clip(x,0,1))
    dark=ss((t-5.0)/0.6)*(1-ss((t-HIT)/0.03))                                     # the hum swells while the window is dark, cut by the blow
    dr=0
    for cyc,a in ((414,0.50),(621,0.26),(828,0.12)): f=cyc/DUR; dr=dr+a*np.sin(2*np.pi*f*t+cyc)*(1+0.08*np.sin(2*np.pi*(3/DUR)*t+cyc))
    dr=np.roll(dr*0.16*(1+1.6*dark)*(1-0.6*ss((t-HIT)/0.03)*(1-ss((t-HIT-0.5)/0.6))),-int(sh*SR))
    mono=buf+np.tile(dr,3)
    it=T(1.4); ir=rng.normal(0,1,len(it))*np.exp(-it/0.35); ir[0]=0; ir/=np.abs(ir).sum()/5
    n2=len(mono)+len(ir); wet=np.fft.irfft(np.fft.rfft(mono,n2)*np.fft.rfft(ir,n2))[:len(mono)]
    mono=lp(mono+0.24*wet,15000)
    st3=np.stack([mono,np.roll(mono,int(0.008*SR))*0.85+mono*0.15],1); st3/=np.abs(st3).max()
    path='../build/lullaby_loop.wav'
    pk=maximum_filter1d(np.abs(st3).max(1),int(0.006*SR)); a_rel=np.exp(-1/(0.08*SR/16))
    def smooth(g):
        out=np.empty_like(g); p=1.0
        for i in range(len(g)):
            p=g[i] if g[i]<p else a_rel*p+(1-a_rel)*g[i]; out[i]=p
        return out
    for thr in (0.5,0.4,0.33,0.28,0.24,0.21,0.18):
        g=np.repeat(smooth(np.minimum(1,thr/np.maximum(pk[::16],1e-6))),16)[:len(st3)]; g=np.roll(g,-int(0.003*SR))
        st=(st3*g[:,None])[L:2*L]
        tp=np.abs(resample_poly(np.vstack([st,st,st]),4,1,axis=0)).max(); st=st/tp*10**(-1.5/20)
        pcm=(st*32767).astype(np.int16)
        with wave.open(path,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
        lu,tpm=lufs_tp(path)
        if lu>=-15.6: break
    if lu>-14.0:
        pcm=(pcm*10**(-(lu+14.3)/20)).astype(np.int16); st=st*10**(-(lu+14.3)/20)
        with wave.open(path,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
        lu,tpm=lufs_tp(path)
    with wave.open(path.replace('.wav','_x3.wav'),'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate([pcm]*3).tobytes())
    un=np.roll(st,int(sh*SR),axis=0); win=lambda a,b: 20*np.log10(np.sqrt((un[int(a*SR):int(b*SR)]**2).mean())+1e-9)
    adj=np.abs(np.diff(st[:,0])); print('seam step %.4f vs largest ordinary sample step %.4f'%(abs(st[0,0]-st[-1,0]),adj.max()))
    print('%s %.2f s limit %.2f  %.1f LUFS  true peak %.1f dBFS  wrap step %.4f'%(path,len(pcm)/SR,thr,lu,tpm,float(np.abs(st[0]-st[-1]).max())))
    print('level: lullaby bars %.1f dB | 0.3 s before the blow %.1f dB | blow (0.2 s) %.1f dB'%(win(0.0,4.4),win(HIT-0.3,HIT-0.01),win(HIT,HIT+0.2)))
if __name__=='__main__': build()
