"""The garrison's shouts: seven phrases in three natural British voices (kokoro-onnx: bm_george left, bm_lewis centre,
bm_daniel right), pitched up 5 semitones with a tin filter, into build/vox/<guard>_<line>.wav (48 kHz mono).
Needs kokoro-onnx and its model files (github.com/thewh1teagle/kokoro-onnx releases, model-files-v1.0) in KOKORO_DIR."""
import os, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D=os.environ.get('KOKORO_DIR','/tmp/kk'); OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','build','vox'); os.makedirs(OUT,exist_ok=True)
k=Kokoro(os.path.join(D,'kokoro.onnx'),os.path.join(D,'voices.bin'))
V={'L':'bm_george','C':'bm_lewis','R':'bm_daniel'}
LINES={'attack':'Attack!','holdfast':'Hold fast!','takecover':'Take cover!','huge':"It's huge!",'saveme':'Save me!','killit':'Kill it!','run':'Run!'}
TIN="highpass=f=450,lowpass=f=4500,acompressor=threshold=-20dB:ratio=6:attack=2:release=60,volume=6dB,aecho=0.6:0.3:16:0.22"
for g,v in V.items():
    for n,t in LINES.items():
        s,sr=k.create(t,voice=v,speed=1.3,lang='en-gb'); i=np.where(np.abs(s)>0.02*np.abs(s).max())[0]; s=s[max(0,i[0]-200):i[-1]+600]
        raw=os.path.join(OUT,f'raw_{g}_{n}.wav'); sf.write(raw,s,sr)
        subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-af',f'asetrate={sr}*1.335,aresample=48000,atempo=1/1.335*1.15,{TIN}','-ac','1','-ar','48000',os.path.join(OUT,f'{g}_{n}.wav')],check=True)
print('vox ->',OUT)
