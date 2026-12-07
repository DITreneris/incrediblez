"""COLD CALL v04: the bareheaded man is the painting's own top-hat with only the hat taken off (Gemini nohat_k, an edit
of a 3.75x crop of picture 1, x 580-900, y 1040-1360). Registered by SIFT + RANSAC onto that crop; only the hat zone
is used, toned to its ring. Writes build/nohat_reg_k.npy (full frame, picture 1 everywhere else) and prints the measures."""
import os, sys, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(os.path.join(HERE,'..'))
import look as L, parts as Q, parts2 as R
P=L.P; H,W=L.H,L.W
X0,Y0,S=580,1040,320
def reg(path):
    E=cv2.cvtColor(cv2.imread(path),cv2.COLOR_BGR2RGB).astype(np.float32)
    base=cv2.resize(P[Y0:Y0+S,X0:X0+S],(1200,1200),interpolation=cv2.INTER_LANCZOS4)
    g1=cv2.cvtColor(np.clip(E,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY); g2=cv2.cvtColor(np.clip(base,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY)
    sift=cv2.SIFT_create(6000); k1,d1=sift.detectAndCompute(g1,None); k2,d2=sift.detectAndCompute(g2,None)
    m=cv2.BFMatcher().knnMatch(d1,d2,k=2); good=[a for a,b in m if a.distance<0.75*b.distance]
    src=np.float32([k1[a.queryIdx].pt for a in good]); dst=np.float32([k2[a.trainIdx].pt for a in good])
    A,inl=cv2.estimateAffinePartial2D(src,dst,ransacReprojThreshold=3.0,maxIters=5000)
    # straight into the full frame: crop coords /3.75 + offset
    sc=S/1200.0; A2=A.copy(); A2[:, :2]*=sc; A2[:,2]=A[:,2]*sc+[X0,Y0]
    out=cv2.warpAffine(E,A2,(W,H),flags=cv2.INTER_AREA if np.hypot(*A2[0,:2])<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return out,int(inl.sum()),len(good),float(np.hypot(*A[0,:2]))
ZONE=cv2.dilate(R.HMASK,np.ones((25,25),np.uint8)).astype(np.float32)          # the hat and a margin: where hair and wall come from the edit
ZF=cv2.GaussianBlur(ZONE,(0,0),3)
RING=(cv2.dilate(R.HMASK,np.ones((45,45),np.uint8))>0)&(ZONE==0)
FACE=np.zeros((H,W),np.uint8); cv2.ellipse(FACE,(748,1212),(22,26),0,0,360,1,-1); FACE=(FACE>0)&(ZONE==0)
if __name__=='__main__':
    for k in (1,2,3):
        E,ni,ng,s=reg('sources/hat_edits/nohat_%d.jpg'%k)
        d_ring=np.abs(E[RING]-P[RING]).mean(); d_face=np.abs(E[FACE]-P[FACE]).mean()
        g=P[RING].mean(0)/E[RING].mean(0); Et=E*g
        sh=cv2.Laplacian(cv2.cvtColor(np.clip(Et,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY),cv2.CV_32F)[ZONE>0].var()
        np.save('build/nohat_reg_%d.npy'%k,(P*(1-ZF[...,None])+Et*ZF[...,None]).astype(np.float32))
        print('nohat_%d: inliers %d/%d scale %.3f | ring diff %.1f | face diff (kept from the painting) %.1f | tone gain %s | zone sharpness %.0f'%(k,ni,ng,s,d_ring,d_face,np.round(g,3),sh))
    print('picture 1 face sharpness: %.0f'%cv2.Laplacian(cv2.cvtColor(np.clip(P,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY),cv2.CV_32F)[FACE].var())

# ---- the pick (7 Dec): nohat_2 - its hair is closest to the painting's own softness, no halo
PICK=2
def build():
    N=np.load('build/nohat_reg_%d.npy'%PICK)
    # his head in the edit, cut by grabCut: sure = the painting's man below the hat line; possible = the hat zone;
    # background = the rest of the box around his head
    x0,y0,x1,y1=690,1100,840,1240
    gm=np.full((H,W),cv2.GC_BGD,np.uint8)
    gm[y0:y1,x0:x1]=cv2.GC_PR_BGD
    gm[(ZONE>0)]=cv2.GC_PR_FGD
    body0=(Q.MAN>0)&(cv2.dilate(R.HMASK,np.ones((25,25),np.uint8))==0)
    gm[cv2.erode(body0.astype(np.uint8),np.ones((5,5),np.uint8))>0]=cv2.GC_FGD
    bgr=cv2.cvtColor(np.clip(N,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR); a_=np.zeros((1,65)); b_=np.zeros((1,65))
    cv2.grabCut(bgr,gm,None,a_,b_,8,cv2.GC_INIT_WITH_MASK)
    hair=(((gm==1)|(gm==3))&(ZONE>0)).astype(np.uint8)
    hair=cv2.morphologyEx(hair,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    body=body0.astype(np.uint8)
    m=((body>0)|(hair>0)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m); m=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
    bg=((ZONE>0)&(m==0)).astype(np.float32)                           # where the hat was and he is not: the edit's own horn and wall
    return N.astype(np.float32),m,bg
