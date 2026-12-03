# cradle loop, prep: neighbour flows for frames 01..08, window pose per key, the painted layers in peak coordinates
import numpy as np, cv2
S=np.load('src.npy')[:8]; H,W=1920,1080
g=lambda a: cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
def flow(a,b):
    d=cv2.DISOpticalFlow_create(2); d.setFinestScale(1); d.setPatchSize(12); d.setPatchStride(4)
    h=lambda x: cv2.resize(g(x),(W//2,H//2),interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(cv2.resize(d.calc(h(a),h(b),None),(W,H))*2,(0,0),3).astype(np.float16)
F={}
for i in range(7): F['f%d'%i]=flow(S[i],S[i+1]); F['b%d'%i]=flow(S[i+1],S[i])
np.savez('flows.npz',**F)
# window: affine taking key k's window onto the peak's (frame 08), from the brass ring
x0,x1,y0,y1=350,740,730,1440
ref=g(S[7])[y0:y1,x0:x1].astype(np.float32); A=[]
for k in range(8):
    cur=g(S[k])[y0:y1,x0:x1].astype(np.float32); w=np.eye(2,3,dtype=np.float32)
    _,w=cv2.findTransformECC(ref,cur,w,cv2.MOTION_AFFINE,(3,400,1e-6),None,5)
    # w maps peak crop coords -> key crop coords; lift to full-frame coords
    w=w.astype(np.float64); t=np.array([x0,y0]); w[:,2]=w[:,2]+t-w[:,:2]@t; A.append(w)
    print(k+1,'window: scale x %.3f y %.3f shift (%.1f,%.1f)'%(w[0,0],w[1,1],w[0,2]+w[0,0]*545+w[0,1]*1085-545,w[1,2]+w[1,0]*545+w[1,1]*1085-1085))
np.save('win_aff.npy',np.array(A))
