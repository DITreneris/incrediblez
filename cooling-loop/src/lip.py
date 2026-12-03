"""NO SWEAT: measure the window's top edge (the lip) column by column on the plate, past its rounded right corner.
The valve stems slide up behind it and the drips hang from it. Writes src/lip.npy (tracked). Run after dome.py."""
import numpy as np
from scipy.ndimage import median_filter
M=np.load('build/dome_fill.npy')[...,:3].astype(int); W=M.shape[1]
skin=(M[...,0]>150)&(M[...,0]-M[...,2]>45)&(M[...,1]>90)
lip=np.full(W,9999.)
for x in range(180,1000):
    col=skin[400:760,x]
    for y in np.where(~col)[0]:
        if (~col[y:y+6]).all(): lip[x]=400+y; break        # the first run of 6 pixels that are not skin
lip=median_filter(lip,15); xs=np.arange(W)
lip[:180]=lip[180]; lip[905:]=lip[900]+(xs[905:]-900)*1.2  # beyond the corner the edge turns down
np.save('src/lip.npy',lip)
