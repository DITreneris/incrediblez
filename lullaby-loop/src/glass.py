# The glass of the window in the peak frame (IMG_08): a rounded shape on the INNER edge of the brass ring, measured on
# the frame. The first mask ran along the outer edge, so every layer painted in the window repainted the ring too.
# Run from data/ -> glass08_v3.npy
import numpy as np, cv2
H,W=1920,1080; g=np.zeros((H,W),np.uint8); xl,xr,yt,yb,rt,rb=431,648,806,1408,96,88; cx=(xl+xr)//2; a=(xr-xl)//2
cv2.rectangle(g,(xl,yt+rt),(xr,yb-rb),1,-1); cv2.ellipse(g,(cx,yt+rt),(a,rt),0,180,360,1,-1); cv2.ellipse(g,(cx,yb-rb),(a,rb),0,0,180,1,-1)
np.save('glass08_v3.npy',cv2.GaussianBlur(g.astype(np.float32),(0,0),1.8)[...,None])
