# eight wide pictures on one drawing: two animals side by side, for each its film and three actions. dense.py canvas <sheet>... | pack <sheet>...
import cv2,sys,os,json,numpy as np
from plan import *
W,H,CW,CH,X0,GX,Y0,GY=1904,2144,936,526,11,10,8,8
PAIRS=dict(d1=('hippo','crocodile'),d2=('camel','gazelle'),d3=('arabian','horse'),d4=('donkey','kangaroo'),
 d6=('owl','falcon'),d7=('parrot','pigeon'),d8=('crow','bird'),d9=('tiger','orangutan'),d10=('panda','monkey'),d11=('chimpanzee','snake'),
 d12=('cow','goat'),d13=('sheep','hen'),d14=('cat','dog'),d15=('turtle','flamingo'),d16=('goose','peacock'),d17=('ladybug','hedgehog'),
 d18=('fox','bear'),d19=('squirrel','raccoon'),d20=('rabbit','hamster'),d21=('penguin','polarbear'),d22=('orca','whale'),d23=('dolphin','fish'))
CELLS={d:[c for r in zip(*[['f_'+k]+['a_'+n for n in SHEETS[k]] for k in ab]) for c in r] for d,ab in PAIRS.items()}      # row by row: left, right
CELLS['d5']=['f_zebra','a_elephant_ride','a_gazelle_ride','a_flamingo_ride','a_kangaroo_ride','a_penguin_ride','f_gazelle','f_giraffe']
REPAIR=dict(r1=['f_horse','a_horse_ride','a_parrot_feed','a_snake_feed','a_parrot_pat','a_snake_pat','a_parrot_hug','a_snake_ride'])
CELLS.update(REPAIR)
def xy(i): return X0+(i%2)*(CW+GX),Y0+(i//2)*(CH+GY)
if __name__=='__main__' and sys.argv[1]=='canvas':
    from canv import place,film
    for d in sys.argv[2:]:
        o=np.zeros((H,W,3),np.uint8)
        for i,c in enumerate(CELLS[d]):
            t,n=c.split('_',1)
            if t=='f': s,a,h=FILMS[n][:3]; r=place(film(n),s,a,h,CW)[0]
            else: k,h=n.rsplit('_',1); r=place(cv2.imread(f'../pics/{n}.webp'),'C',*view(k,h),CW)[0]
            x,y=xy(i); r=r[:CH]; o[y:y+CH,x:x+CW]=r if r.shape[0]==CH else cv2.resize(r,(CW,CH))
        cv2.imwrite(f'cv/{d}.jpg',o,[1,93]); print(d,CELLS[d],os.path.getsize(f'cv/{d}.jpg')//1024,'KB')
IN=130; HT=600      # so much of the drawing is kept inside the seam; how high a packed row is
def bars(im):
    """the eight pictures between their black bars, wherever the drawing has put them: (x0,x1,y0,y1) each"""
    h,w=im.shape[:2]; sx,sy=w/W,h/H; g=im.max(2).astype(np.float32); o=[]
    def dark(axis,a,b,p,m):
        """the dark run nearest to p; a..b: the stretch across it"""
        lo,hi=max(0,int(p-m)),min((w if axis else h)-1,int(p+m)); s=g[a:b,lo:hi+1] if axis else g[lo:hi+1,a:b].T; v=np.percentile(s,88,axis=0)<52; best=None; j=0
        while j<len(v):
            if v[j]:
                e=j
                while e+1<len(v) and v[e+1]: e+=1
                d=min(abs(lo+j-p),abs(lo+e-p)); best=(d,lo+j,lo+e) if best is None or d<best[0] else best; j=e
            j+=1
        return best and best[1:]
    ys=[]
    for r in range(5):
        p=(Y0+r*(CH+GY)-GY/2)*sy; b=dark(0,40,w-40,p,26*sy) or (int(p-4),int(p+4)); ys.append(b)
    for i in range(8):
        r,c=divmod(i,2); y0,y1=ys[r][1]+2,ys[r+1][0]-2; x=[]
        for e in (c,c+1): p=(X0+e*(CW+GX)-GX/2)*sx; b=dark(1,y0+20,y1-20,p,(150 if e==1 else 26)*sx) or (int(p-5),int(p+5)); x.append(b)
        o.append((x[0][1]+3,x[1][0]-3,y0,y1))
    return o
def lay(cell,tall,top,h):
    """where the tall picture lies in the drawn one: 2x3, tall pixel -> cell pixel"""
    fh,fw=tall.shape[:2]; Hm=round(h*fh); y0=min(round(top*fh),fh-Hm); f=.55; z=f*Hm/cell.shape[0]; gr=lambda a,k: cv2.GaussianBlur(cv2.cvtColor(cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC),cv2.COLOR_BGR2GRAY),(0,0),1.3)
    a,b=gr(tall[y0:y0+Hm],f),gr(cell,z); si=cv2.SIFT_create(6000,contrastThreshold=.02); ka,da=si.detectAndCompute(a,None); kb,db=si.detectAndCompute(b,None); m=[x for x,y in cv2.BFMatcher().knnMatch(da,db,k=2) if x.distance<.78*y.distance]
    A,inl=cv2.estimateAffinePartial2D(np.float32([ka[x.queryIdx].pt for x in m]),np.float32([kb[x.trainIdx].pt for x in m]),method=cv2.RANSAC,ransacReprojThreshold=3.,maxIters=6000,confidence=.999); n=int(inl.sum()); sc=float(np.hypot(A[0,0],A[1,0])); rot=float(np.degrees(np.arctan2(A[1,0],A[0,0])))
    if n<60 or abs(rot)>.5:                                         # few points: no turning, only place and size
        pa=np.float64([ka[x.queryIdx].pt for x in m]); pb=np.float64([kb[x.trainIdx].pt for x in m]); D=pb-pa; best=max(range(len(m)),key=lambda i:(np.hypot(*(D-D[i]).T)<8).sum()); t=D[best]; q=1.
        for lim in (10,7,5,4,4):
            r=np.hypot(*(pb-pa*q-t).T)<lim
            if r.sum()<8: break
            M=np.zeros((2*r.sum(),3)); M[0::2,0]=pa[r][:,0]; M[1::2,0]=pa[r][:,1]; M[0::2,1]=1; M[1::2,2]=1; o=np.linalg.lstsq(M,pb[r].ravel(),rcond=None)[0]
            if .95<o[0]<1.05: q=float(o[0]); t=o[1:]
            else: t=(pb[r]-pa[r]*q).mean(0)
        A=np.float64([[q,0,t[0]],[0,q,t[1]]]); n=int(r.sum()); sc,rot=q,0.
    A=A@np.float64([[f,0,.5*f-.5],[0,f,(.5-y0)*f-.5],[0,0,1]]); A[:]=A/z; A[:,2]+=(.5/z-.5); return A,dict(match=n,of=len(m),scale=round(sc,3),turn=round(rot,2),y0=y0,Hm=Hm)
if __name__=='__main__' and sys.argv[1]=='pack':
    from pack import get,save
    for d in sys.argv[2:]:
        im=cv2.imread(f'out/{d}.png'); R={}; M={}; print(d,im.shape); B=bars(im)
        for i,c in enumerate(CELLS[d]):
            t,n=c.split('_',1); x0,x1,y0,y1=B[i]; p=im[y0:y1,x0:x1]; k=n if t=='f' else n.rsplit('_',1)[0]; name='d_'+k if d[0]=='d' and d!='d5' else d+'lr'[i%2]
            try:
                if t=='f': v=cv2.VideoCapture(get(f'films/{n}.mp4')); ok,T=v.read(); s,top,h=FILMS[n][:3]
                else: T=cv2.imread(get(f'pics/{n}.webp')); s='C'; top,h=view(k,n.rsplit('_',1)[1])
                T=T if T.shape[1]==1080 else cv2.resize(T,(1080,1912),interpolation=cv2.INTER_CUBIC); A,info=lay(p,T,top,h); sc=np.hypot(A[0,0],A[1,0]); ph,pw=p.shape[:2]
                L,Rr=int(np.ceil(-A[0,2]/sc)),int((pw-1-A[0,2])/sc); ya,yb=int(np.ceil(-A[1,2]/sc)),int((ph-1-A[1,2])/sc); ya,yb=max(0,ya),min(1912,yb)      # what the drawing shows, in pixels of the tall picture
                if s=='L': L=0
                if s=='R': Rr=1080
                P=[]; o=HT/(yb-ya)
                for a,b in ((L,IN),(1080-IN,Rr)):
                    if (a==0 and L==0) or (b==1080 and Rr==1080): continue
                    wo=round((b-a)*o); G=np.float64([[1/o,0,a+.5/o-.5],[0,1/o,ya+.5/o-.5],[0,0,1]]); P.append(cv2.warpAffine(p,A@G,(wo,HT),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE))
                R.setdefault(name,[]).append(np.hstack(P)); M.setdefault(name,{})[c]=[L,Rr,ya,yb]; print(' ',c,p.shape[:2],info,[L,Rr,ya,yb])
            except Exception as e: print(' ',c,'FAILED',repr(e)[:200])
        for n,P in R.items(): w=max(p.shape[1] for p in P); save(n,np.vstack([np.pad(p,((0,0),(0,w-p.shape[1]),(0,0))) for p in P]),505000)
        print('META',json.dumps(M,separators=(',',':')))
