# eight wide pictures on one drawing: two animals side by side, for each its film and three actions. dense.py canvas <sheet>... | pack <sheet>...
import cv2,sys,os,json,numpy as np
from plan import *
W,H,CW,CH,X0,GX,Y0,GY=1904,2144,936,526,11,10,8,8
PAIRS=dict(d1=('hippo','crocodile'),d2=('camel','gazelle'),d3=('arabian','horse'),d4=('donkey','kangaroo'),
 d6=('owl','falcon'),d7=('parrot','pigeon'),d8=('crow','bird'),d9=('tiger','orangutan'),d10=('panda','monkey'),d11=('chimpanzee','snake'),
 d12=('cow','goat'),d13=('sheep','hen'),d14=('cat','dog'),d15=('turtle','flamingo'),d16=('goose','peacock'),d17=('ladybug','hedgehog'),
 d18=('fox','bear'),d19=('squirrel','raccoon'),d20=('rabbit','hamster'),d21=('penguin','polarbear'),d22=('orca','whale'),d23=('dolphin','fish'))
CELLS={d:[c for r in zip(*[['f_'+k]+['a_'+n for n in SHEETS[k]] for k in ab]) for c in r] for d,ab in PAIRS.items()}      # row by row: left, right
CELLS['d5']=['f_zebra','a_elephant_ride','a_zebra_feed','a_gazelle_ride','a_zebra_pat','a_flamingo_ride','a_zebra_ride','a_kangaroo_ride']; CELLS['d24']=['f_elephant','a_penguin_ride']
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
if __name__=='__main__' and sys.argv[1]=='pack':
    from pack import get,fit,beside,save
    def cell(im,i):
        """the picture between its black bars, wherever the drawing has put them"""
        h,w=im.shape[:2]; sx,sy=w/W,h/H; x,y=xy(i); x0,x1,y0,y1=x*sx,(x+CW)*sx,y*sy,(y+CH)*sy; g=im.max(2).astype(np.float32); m=14
        def edge(p,axis,first):
            a,b=max(0,int(p-m)),min((w if axis else h)-1,int(p+m)); s=g[int(y0)+30:int(y1)-30,a:b+1] if axis else g[a:b+1,int(x0)+30:int(x1)-30].T; d=[a+j for j in range(s.shape[1]) if np.percentile(s[:,j],90)<46]
            if not d: return int(round(p))
            return d[-1]+2 if first else d[0]-2
        return im[edge(y0,0,1):edge(y1,0,0)+1,edge(x0,1,1):edge(x1,1,0)+1]
    HT=600
    for d in sys.argv[2:]:
        im=cv2.imread(f'out/{d}.png'); R={}; print(d,im.shape)
        for i,c in enumerate(CELLS[d]):
            t,n=c.split('_',1); p=cell(im,i)
            try:
                if t=='f': v=cv2.VideoCapture(get(f'films/{n}.mp4')); ok,F=v.read(); s,a,h=FILMS[n][:3]; Q,x0,y0,info=fit(p,F,s,a,h); k=n
                else: k,h=n.rsplit('_',1); T=cv2.imread(get(f'pics/{n}.webp')); T=T if T.shape[1]==1080 else cv2.resize(T,(1080,1912),interpolation=cv2.INTER_CUBIC); Q,x0,y0,info=fit(p,T,'C',*view(k,h))
                print(' ',c,p.shape[:2],{q:info[q] for q in info if q!='left'},[(q,round(v,1)) for q,v in info['left']]); R.setdefault(k if d not in('d5','d24') else d+'lr'[i%2],[]).append(beside(Q,x0,1080,HT/Q.shape[0]))
            except Exception as e: print(' ',c,'FAILED',repr(e)[:200])
        for k,P in R.items(): w=max(p.shape[1] for p in P); save(k if k[-1] in 'lr' and k[:-1]==d else 'd_'+k,np.vstack([np.pad(p,((0,0),(0,w-p.shape[1]),(0,0))) for p in P]),505000)
