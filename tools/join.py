# a wide drawing is laid exactly under a tall picture: same place, same colours at the seam
import cv2,numpy as np
def fit(plate,tall,side,top,h,x0=None):
    """plate: the wide drawing (any size, 16:9) whose part under the strip shows the tall picture again. Returns the plate in the scale of the tall picture (its height is h of the tall one),
    moved so that it meets the tall picture at the seams, and the strip's left edge in it"""
    fh,fw=tall.shape[:2]; Hm=round(h*fh/2)*2; Wm=round(Hm*16/9/2)*2; x0={'L':0,'R':Wm-fw,'C':(Wm-fw)//2}[side]; y0=min(round(top*fh),fh-Hm); T=tall[y0:y0+Hm]
    P=cv2.resize(plate,(Wm,Hm),interpolation=cv2.INTER_CUBIC if plate.shape[1]<Wm else cv2.INTER_AREA)
    # 1. the whole: shift and scale of the drawn strip against the real one
    f=.5; g=lambda a:cv2.GaussianBlur(cv2.cvtColor(cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY),(0,0),1.2)
    a,b=g(T),g(P[:,x0:x0+fw]); M=np.eye(2,3,dtype=np.float32); sift=cv2.SIFT_create(4000); ka,da=sift.detectAndCompute(a,None); kb,db=sift.detectAndCompute(b,None); info={}
    if da is not None and db is not None and len(ka)>20 and len(kb)>20:
        m=[x for x,y in cv2.BFMatcher().knnMatch(da,db,k=2) if x.distance<.75*y.distance]
        if len(m)>=12:
            A,inl=cv2.estimateAffinePartial2D(np.float32([ka[x.queryIdx].pt for x in m]),np.float32([kb[x.trainIdx].pt for x in m]),method=cv2.RANSAC,ransacReprojThreshold=2.5)
            if A is not None and inl.sum()>=12: s=np.hypot(A[0,0],A[1,0]); info=dict(match=int(inl.sum()),of=len(m),scale=round(float(s),4),dx=round(float(A[0,2]/f),1),dy=round(float(A[1,2]/f),1)); M=A.astype(np.float32) if .8<s<1.25 else M
    M[:,2]/=f                                                   # tall strip pixel -> drawn strip pixel
    # 2. close to the seams: what is left, line by line
    yy,xx=np.mgrid[0:Hm,0:Wm].astype(np.float32); u=xx-x0; X=M[0,0]*u+M[0,1]*yy+M[0,2]+x0; Y=M[1,0]*u+M[1,1]*yy+M[1,2]
    Q=cv2.remap(P,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); a=cv2.cvtColor(T,cv2.COLOR_BGR2GRAY); b=cv2.cvtColor(Q[:,x0:x0+fw],cv2.COLOR_BGR2GRAY); fl=dis.calc(a,b,None)      # where each pixel of the tall picture is in Q
    D=np.zeros((Hm,Wm,2),np.float32); band=90; res=[]
    for name,xs,edge,out in (('l',slice(8,8+band),x0,slice(0,x0)),('r',slice(fw-8-band,fw-8),x0+fw,slice(x0+fw,Wm))):
        n=out.stop-out.start
        if n<=0: continue
        d=np.median(fl[:,xs],1); d=np.clip(d,-28,28); d=np.stack([cv2.GaussianBlur(cv2.medianBlur(d[:,c:c+1].astype(np.float32),5),(1,0),1,sigmaY=14)[:,0] for c in (0,1)],1); res.append((name,float(np.abs(d).mean())))
        dist=np.arange(n)[::-1] if name=='l' else np.arange(n); w=np.exp(-(dist/420.)**2)[None,:,None].astype(np.float32); D[:,out]=d[:,None]*w
    # inside the strip the two sides run into each other
    if x0>0: dl=D[:,x0-1]
    else: dl=np.zeros((Hm,2),np.float32)
    dr=D[:,x0+fw] if x0+fw<Wm else np.zeros((Hm,2),np.float32); t=np.linspace(0,1,fw,dtype=np.float32)[None,:,None]; D[:,x0:x0+fw]=dl[:,None]*(1-t)**2+dr[:,None]*t**2
    q=X+0; Xq=xx+D[...,0]; Yq=yy+D[...,1]; X2=cv2.remap(X,Xq,Yq,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); Y2=cv2.remap(Y,Xq,Yq,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    Q=cv2.remap(P,X2,Y2,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    # 3. colours: at the seam as in the tall picture, further out as drawn
    Tf=T.astype(np.float32)
    for name,xs,out in (('l',slice(6,70),slice(0,x0)),('r',slice(fw-70,fw-6),slice(x0+fw,Wm))):
        n=out.stop-out.start
        if n<=0: continue
        A=Tf[:,xs].mean(1); B=Q[:,x0+xs.start:x0+xs.stop].mean(1); k=np.stack([cv2.GaussianBlur(np.clip((A[:,c:c+1]+12)/(B[:,c:c+1]+12),.72,1.38),(1,0),1,sigmaY=38)[:,0] for c in range(3)],1)
        dist=np.arange(n)[::-1] if name=='l' else np.arange(n); w=(.35+.65*np.exp(-(dist/330.)**2))[None,:,None]; Q[:,out]*=1+(k[:,None]-1)*w
        inn=slice(x0,x0+90) if name=='l' else slice(x0+fw-90,x0+fw); Q[:,inn]*=k[:,None]
    info['left']=res; return np.clip(Q,0,255).astype(np.uint8),x0,y0,info
def feather(fw,side,Wm,x0,w=64,skip=3):
    """how much of the tall picture is seen, across"""
    a=np.ones(fw,np.float32); r=np.clip((np.arange(w+skip)-skip)/w,0,1); r=r*r*(3-2*r)
    if x0>0: a[:w+skip]=r
    if x0+fw<Wm: a[-(w+skip):]=np.minimum(a[-(w+skip):],r[::-1])
    return a
def still(plate,tall,side,top,h):
    Q,x0,y0,info=fit(plate,tall,side,top,h); fw=tall.shape[1]; Hm,Wm=Q.shape[:2]; a=feather(fw,side,Wm,x0)[None,:,None]; o=Q.astype(np.float32); o[:,x0:x0+fw]=o[:,x0:x0+fw]*(1-a)+tall[y0:y0+Hm]*a; return np.clip(o,0,255).astype(np.uint8),x0,y0,info
