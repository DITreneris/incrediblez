"""The tiny man's voice: a natural voice (kokoro-onnx, bm_lewis), pitched up 4 semitones so it is small, with a short
room on it. Lines into build/vox/<name>.wav (48 kHz mono). Needs kokoro-onnx and its model files in KOKORO_DIR."""
import os, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D=os.environ.get('KOKORO_DIR','/tmp/kk'); OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','build','vox'); os.makedirs(OUT,exist_ok=True)
k=Kokoro(os.path.join(D,'kokoro.onnx'),os.path.join(D,'voices.bin'))
LINES={'whatif':('But what if...',0.95),'finally':('Finally.',0.9),'ugh1':('Hup!',1.2),'ugh2':('Ugh!',1.1),'ugh3':('Hrrgh!',1.1),'whoa':('Whoa, whoa!',1.3),'oof':('Oof.',1.0),'no':('No no no!',1.4)}
FX="highpass=f=260,lowpass=f=6500,acompressor=threshold=-20dB:ratio=4:attack=3:release=80,volume=5dB,aecho=0.7:0.35:22|37:0.22|0.12"
P=2**(4/12)
for n,(t,sp) in LINES.items():
    s,sr=k.create(t,voice='bm_lewis',speed=sp,lang='en-gb'); i=np.where(np.abs(s)>0.02*np.abs(s).max())[0]; s=s[max(0,i[0]-200):i[-1]+900]
    raw=os.path.join(OUT,f'raw_{n}.wav'); sf.write(raw,s,sr)
    subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-af',f'asetrate={sr}*{P},aresample=48000,atempo={1/P*1.06},{FX}','-ac','1','-ar','48000',os.path.join(OUT,f'{n}.wav')],check=True)
    d,_=sf.read(os.path.join(OUT,f'{n}.wav')); print('%-8s %-16s %.2f s'%(n,t,len(d)/48000))
