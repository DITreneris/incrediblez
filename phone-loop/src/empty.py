"""COLD CALL v04: the horn and steps without top-hat (Gemini empty_k, an edit of a 2x crop of picture 1, x 420-1000,
y 960-1540), registered by SIFT + RANSAC; used only inside his outline (dilated), toned to its ring. It replaces
the row-gradient fill behind him, which the horn's swell carried out from under him as a flat man-shaped ghost."""
import os, sys, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(os.path.join(HERE,'..'))
import look as L
P=L.P; H,W=L.H,L.W
X0,Y0,S=420,960,580
def reg(path):
    E=cv2.cvtColor(cv2.imread(path),cv2.COLOR_BGR2RGB).astype(np.float32)
    base=cv2.resize(P[Y0:Y0+S,X0:X0+S],(1160,1160),interpolation=cv2.INTER_LANCZOS4)
    g1=cv2.cvtColor(np.clip(E,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY); g2=cv2.cvtColor(np.clip(base,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY)
    sift=cv2.SIFT_create(8000); k1,d1=sift.detectAndCompute(g1,None); k2,d2=sift.detectAndCompute(g2,None)
    m=cv2.BFMatcher().knnMatch(d1,d2,k=2); good=[a for a,b in m if a.distance<0.75*b.distance]
    A,inl=cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in good]),np.float32([k2[a.trainIdx].pt for a in good]),ransacReprojThreshold=3.0,maxIters=5000)
    sc=S/1160.0; A2=A.copy(); A2[:,:2]*=sc; A2[:,2]=A[:,2]*sc+[X0,Y0]
    return cv2.warpAffine(E,A2,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT),int(inl.sum()),len(good)
if __name__=='__main__':
    import parts as Q
    hole=cv2.dilate(Q.MAN,np.ones((15,15),np.uint8))>0
    ring=(cv2.dilate(Q.MAN,np.ones((61,61),np.uint8))>0)&~hole&(L.yy>Y0)&(L.yy<Y0+S)&(L.xx>X0)&(L.xx<X0+S)
    for k in (1,2):
        E,ni,ng=reg('sources/hat_edits/empty_%d.jpg'%k)
        g=P[ring].mean(0)/E[ring].mean(0); Et=E*g
        print('empty_%d: inliers %d/%d | ring diff %.1f (after tone %.1f) | gain %s'%(k,ni,ng,np.abs(E[ring]-P[ring]).mean(),np.abs(Et[ring]-P[ring]).mean(),np.round(g,3)))
        np.save('build/empty_reg_%d.npy'%k,Et.astype(np.float32))
