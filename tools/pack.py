# in the picture workshop: a finished wide drawing is laid under its tall picture, and only what lies beside it is packed small, to be looked at and brought over
# pack.py f_lion | a_lion ...   -> see/<name>.jpg ; needs out/<name>.png and the tall pictures from the site
import cv2,sys,os,subprocess,json,numpy as np
from plan import *
from join import fit
SITE='https://mamajmi.github.io/zoo/'
def get(p):
    f='tall/'+p.replace('/','_')
    if not os.path.exists(f): os.makedirs('tall',exist_ok=True); subprocess.run(['curl','-fsS','--retry','3','-o',f,SITE+p],check=True)
    return f
IN=130   # so much of the drawing is kept inside the seam
def beside(Q,x0,fw,s):
    """the parts left and right of the strip, next to each other, made smaller"""
    Hm,Wm=Q.shape[:2]; P=[]
    if x0>0: P.append(Q[:,:x0+IN])
    if x0+fw<Wm: P.append(Q[:,x0+fw-IN:])
    a=np.hstack(P); return cv2.resize(a,(round(a.shape[1]*s),round(Hm*s)),interpolation=cv2.INTER_AREA)
def rows(sheet):
    h,w=sheet.shape[:2]; g=sheet.max(2).astype(np.float32); dark=np.percentile(g,92,axis=1)<34; s=h/2688; gap=(2688-3*855)//4; o=[]
    for i in range(3):
        y0=(gap+i*(855+gap))*s; y1=y0+855*s; r=range(max(0,int(y0-40*s)),int(y0+40*s)); d=[y for y in r if dark[y]]; a=d[-1]+1 if d else int(round(y0)); r=range(int(y1-40*s),min(h,int(y1+40*s))); d=[y for y in r if dark[y]]; b=d[0] if d else int(round(y1)); o.append((a+1,b-1))
    return o
def save(name,a,most=500000):
    os.makedirs('see',exist_ok=True)
    for q in (88,85,82,79,76,72,68,62,55):
        cv2.imwrite(f'see/{name}.jpg',a,[1,q])
        if os.path.getsize(f'see/{name}.jpg')<most: break
    print(name,a.shape,'q',q,os.path.getsize(f'see/{name}.jpg')//1024,'KB')
def pack(name):
    t,k=name.split('_',1); im=cv2.imread(f'out/{name}.png')
    if t=='f':
        c=cv2.VideoCapture(get(f'films/{k}.mp4')); ok,F=c.read(); side,top,h=FILMS[k][:3]; Q,x0,y0,info=fit(im,F,side,top,h); print(name,info); save(name,beside(Q,x0,1080,.74))
    else:
        P=[]
        for n,(a,b) in zip(SHEETS[k],rows(im)):
            an,h=n.rsplit('_',1); tall=cv2.imread(get(f'pics/{n}.webp')); tall=cv2.resize(tall,(1080,1912),interpolation=cv2.INTER_CUBIC) if tall.shape[1]!=1080 else tall; Q,x0,y0,info=fit(im[a:b],tall,'C',*view(an,h)); print(n,(a,b),info); P.append(beside(Q,x0,1080,820/Q.shape[0]))
        W=max(p.shape[1] for p in P); save(name,np.vstack([np.pad(p,((0,0),(0,W-p.shape[1]),(0,0))) for p in P]))
if __name__=='__main__':
    for n in sys.argv[1:]:
        try: pack(n)
        except Exception as e: print(n,'FAILED',repr(e)[:200])
