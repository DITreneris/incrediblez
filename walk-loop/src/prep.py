"""Walk: the 16 frames resized to 1080x1920 (PIL Lanczos, as measured: 0.0 against the stored stack) -> build/src.npy.
Needs sources/walk_01.png .. walk_16.png (941x1672, not in the repo). Also checks the stored inputs are there."""
import os, sys, numpy as np
from PIL import Image
from paths import FILM, data, build
src=[os.path.join(FILM,'sources','walk_%02d.png'%i) for i in range(1,17)]
missing=[p for p in src if not os.path.exists(p)]
if missing: sys.exit('missing sources: '+', '.join(os.path.basename(p) for p in missing))
S=np.stack([np.asarray(Image.open(p).convert('RGB').resize((1080,1920),Image.LANCZOS)) for p in src])
np.save(build('src.npy'),S)
need=['chain_poly.npy','chain_unroll.npz','brain_mask.png','brainlift.npz']
gone=[n for n in need if not os.path.exists(data(n))]
if gone: sys.exit('missing in data/: '+', '.join(gone)+'  (brainlift.npz: the four Gemini brain edits registered to walk_01; see README)')
print('src.npy', S.shape)
