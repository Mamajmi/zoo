# weak spots at the joints are drawn again: they are covered with grey on the finished wide picture, and only they are taken from the new drawing
# mend.py canvas e1.. | request out.json free|paid index e1=media_id.. | pack e1.. (in the picture workshop) | apply packed.jpg meta.json
import cv2,sys,os,json,numpy as np
from dense import xy,bars,CW,CH,W as SW,H as SH
P=dict(
 elephant_hug=[[(1230,-9),(1929,-9),(1929,335),(1400,335),(1345,240),(1332,150),(1240,128)]],
 elephant_pat=[[(1290,-9),(1929,-9),(1929,405),(1815,405),(1765,330),(1692,272),(1600,248),(1500,252),(1478,232),(1442,178),(1400,138),(1290,125)]],
 hippo_hug=[[(1335,320),(1640,320),(1640,780),(1452,780),(1432,690),(1404,580),(1368,490),(1338,440)]],
 hippo_pat=[[(1435,300),(1660,300),(1660,800),(1484,800),(1468,720),(1444,620),(1405,540),(1420,440),(1434,380)]],
 hippo_ride=[[(1225,440),(1560,440),(1560,780),(1225,780)]],
 horse_pat=[[(1242,692),(1264,676),(1308,702),(1314,760),(1320,830),(1312,900),(1306,1004),(1262,1012),(1243,960),(1232,880),(1230,780)]],
 kangaroo_hug=[[(470,190),(600,190),(615,240),(648,310),(710,352),(742,400),(752,480),(738,520),(470,520)]],
 rabbit_hug=[[(500,210),(690,210),(690,430),(605,440),(500,440)]],
 flamingo_feed=[[(440,40),(640,40),(618,130),(566,180),(556,260),(580,380),(632,440),(650,500),(440,500)],[(1218,190),(1440,190),(1440,358),(1400,328),(1330,294),(1260,285),(1218,298)]],
 flamingo_hug=[[(470,60),(690,60),(690,420),(470,420)],[(1185,190),(1400,190),(1400,430),(1185,430)]],
 flamingo_pat=[[(400,-9),(590,-9),(560,50),(518,80),(492,140),(492,210),(516,290),(566,370),(594,400),(556,440),(500,480),(400,480)],[(1200,110),(1480,110),(1480,440),(1382,440),(1332,398),(1282,352),(1200,332)]],
 flamingo_ride=[[(380,40),(640,40),(640,418),(540,418),(470,398),(430,383),(380,383)],[(1160,40),(1400,40),(1400,383),(1300,383),(1240,398),(1160,425)]],
 snake_feed=[[(470,580),(636,580),(654,640),(660,760),(470,760)],[(470,850),(616,850),(606,900),(592,950),(562,1010),(470,1010)]],
 snake_pat=[[(470,580),(655,580),(675,640),(688,760),(470,760)],[(470,850),(655,850),(632,920),(602,980),(570,1020),(470,1020)]],
 snake_ride=[[(470,580),(584,580),(578,640),(578,740),(606,784),(470,784)],[(470,850),(680,850),(680,1010),(470,1010)]],
 gazelle_hug=[[(1112,220),(1320,220),(1320,420),(1250,420),(1180,400),(1112,400)]],
 falcon_feed=[[(1256,610),(1440,610),(1440,760),(1256,760)]],
 falcon_hug=[[(1200,686),(1345,686),(1352,600),(1450,600),(1450,775),(1200,775)]],
 polarbear_pat=[[(290,300),(565,300),(562,360),(532,420),(500,480),(420,520),(300,520),(285,420)],[(390,55),(520,55),(520,230),(390,230)]],
 polarbear_ride=[[(540,230),(690,230),(690,430),(540,430)]],
 dolphin_ride=[[(470,985),(900,985),(900,1089),(470,1089)]],
 hen_hug=[[(380,268),(612,268),(642,340),(642,624),(380,624)]])
S=dict(e1='elephant_hug elephant_pat hippo_hug hippo_pat hippo_ride horse_pat kangaroo_hug rabbit_hug'.split(),e2='flamingo_feed flamingo_hug flamingo_pat flamingo_ride snake_feed snake_pat snake_ride gazelle_hug'.split(),e3='falcon_feed falcon_hug polarbear_pat polarbear_ride dolphin_ride hen_hug'.split())
HILL="the green grassy hillside with bushes and two or three small acacia trees goes on, rising up to the upper edge of the picture, exactly like the meadow at the left of the grey area: no sky and no mountains there"
RIVER="a small whole grassy islet with a few reeds in the calm river, the water with round lily leaves and pink water lilies, and the green river bank with stones at the upper right joining it"
LAKE="only the calm pink lake water with soft evening light, and where the grey reaches higher the far low hills and the far shore go on in one line; no reeds standing there"
LEAF="dense green leaves and one or two whole orange hibiscus flowers"
T=dict(elephant_hug=HILL,elephant_pat=HILL,hippo_hug=RIVER,hippo_pat=RIVER,hippo_ride=RIVER,horse_pat="only wet sand that mirrors the pink evening light is seen between the white horse's legs; there is no leg and no hoof in the grey area",
 kangaroo_hug="one whole small eucalyptus tree with its thin trunk and round crown on the dry plain, the red hills at the horizon and the orange sky",rabbit_hug="the green hills with round bushes and trees, the blue sky with small clouds and the meadow with red poppies go on",
 flamingo_feed=LAKE,flamingo_hug=LAKE,flamingo_pat=LAKE,flamingo_ride=LAKE,snake_feed=LEAF,snake_pat=LEAF,snake_ride=LEAF,gazelle_hug="the sandy steppe with small yellow and purple flowers and low bushes goes on",
 falcon_feed="the wide empty desert and the low purple hills at the horizon under the evening sky; no tent there",falcon_hug="the wide empty desert and the low purple hills at the horizon under the evening sky; no tent there",
 polarbear_pat="the round white back of the sleeping polar bear goes on in one smooth curve, without any notch or second hump, with snow behind it; in the small upper grey area whole small snowy fir trees, far hills and snow",polarbear_ride="the snowy plain, the far hills in pink light and the dark blue starry sky go on",
 dolphin_ride="only turquoise sea water with sparkling light; no wood there",hen_hug="the front of the red wooden hen house is complete and straight: the edge of the brown shingle roof, red boards and one window with wire mesh in a light wooden frame")
def mask(n,sx=1.,sy=1.,w=1920,h=1080):
    m=np.zeros((h,w),np.uint8)
    for p in P[n]: cv2.fillPoly(m,[np.int32([(x*sx*16,y*sy*16) for x,y in p])],255,cv2.LINE_AA,4)
    return m
def boxes(n,g=56):
    o=[]
    for p in P[n]: a=np.array(p); x0,y0=np.maximum(a.min(0)-g,0); x1,y1=np.minimum(a.max(0)+g,(1920,1080)); o.append([int(x0)//2*2,int(y0)//2*2,int(x1)//2*2,int(y1)//2*2])
    return o
if __name__=='__main__' and sys.argv[1]=='canvas':
    for d in sys.argv[2:]:
        o=np.zeros((SH,SW,3),np.uint8)
        for i,n in enumerate(S[d]):
            r=cv2.resize(cv2.imread(f'tvout/{n}.jpg'),(CW,CH),interpolation=cv2.INTER_AREA); r[mask(n,CW/1920,CH/1080,CW,CH)>100]=(127,127,127); x,y=xy(i); o[y:y+CH,x:x+CW]=r
        o=o[:xy(len(S[d])-1)[1]+CH+8]; cv2.imwrite(f'cv/{d}.jpg',o,[1,93]); print(d,o.shape,os.path.getsize(f'cv/{d}.jpg')//1024,'KB')
if __name__=='__main__' and sys.argv[1]=='request':
    R=[]; N={6:'six',8:'eight'}; RW={6:'three',8:'four'}
    for j,q in enumerate(sys.argv[5:]):
        d,m=q.split('='); k=len(S[d]); cells=' '.join(f"{('FIRST','SECOND','THIRD','FOURTH')[i//2]} ROW, {('left','right')[i%2]}: {T[n]}." for i,n in enumerate(S[d]))
        t=f"Reference picture 1 is a sheet with {N[k]} finished wide 3D cartoon film pictures of a children's game: two columns and {RW[k]} rows, separated by narrow black bars. In each picture one or two spots of the background are covered with flat grey. Fill only these grey spots, so that each picture is whole: what reaches the edge of a grey spot goes on across that edge without a jump, with the same horizon height, the same light, colours, sharpness and drawing style, and nothing of the grey, no outline of it and no vertical line may be seen. Everything else stays exactly as it is, at the same position and the same size: the little cartoon boy, the animals, their faces, the landscape. What belongs in the grey spots: {cells} No people and no animals are added in the grey spots. The black bars stay exactly where they are. No text, no letters, no logo."
        R.append(dict(index=int(sys.argv[4])+j,params=dict(model='gpt_image_2_6',aspect_ratio='8:9' if k==8 else '5:4',resolution='2k',quality='medium',use_unlim=sys.argv[3]=='free',use_case='edit',prompt=t,medias=[dict(role='image_references',value=m)])))
    json.dump(dict(requests=R),open(sys.argv[2],'w')); print(len(R),[len(r['params']['prompt']) for r in R])
    for r in R: json.dump(dict(requests=[r]),open('q%d.json'%r['index'],'w'))
def gray(a): return cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),(0,0),1.1)
if __name__=='__main__' and sys.argv[1]=='pack':
    import dense,subprocess
    B=[]; M={}
    for d in sys.argv[2:]:
        im=cv2.imread(f'out/{d}.png'); k=len(S[d]); full=xy(k-1)[1]+CH+8; dense.H=full if k<8 else SH
        if k<8: im=cv2.copyMakeBorder(im,0,round(im.shape[0]*(SH/full-1)),0,0,cv2.BORDER_CONSTANT); dense.H=SH
        C=bars(im)
        for i,n in enumerate(S[d]):
            f=f'tall/tv_{n}.jpg'; os.makedirs('tall',exist_ok=True); subprocess.run(['curl','-fsS','--retry','3','-o',f,f'https://mamajmi.github.io/zoo/tv/{n}.jpg'],check=True); ref=cv2.resize(cv2.imread(f),(960,540),interpolation=cv2.INTER_AREA); x0,x1,y0,y1=C[i]; p=im[y0:y1,x0:x1]; keep=255-cv2.dilate(mask(n,.5,.5,960,540),np.ones((9,9),np.uint8))
            si=cv2.SIFT_create(8000,contrastThreshold=.02); ka,da=si.detectAndCompute(gray(ref),keep); kb,db=si.detectAndCompute(gray(p),None); m=[a for a,b in cv2.BFMatcher().knnMatch(da,db,k=2) if a.distance<.78*b.distance]
            A,inl=cv2.estimateAffine2D(np.float32([ka[a.queryIdx].pt for a in m]),np.float32([kb[a.trainIdx].pt for a in m]),method=cv2.RANSAC,ransacReprojThreshold=2.5,maxIters=6000,confidence=.999); q=cv2.warpAffine(p,A,(960,540),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
            print(d,n,p.shape[:2],'match',int(inl.sum()),'of',len(m),'scale',A[0,0].round(3),A[1,1].round(3),'shift',A[:,2].round(1),flush=True)
            for j,(a,b,c,e) in enumerate(boxes(n)): B.append((f'{n}:{j}',q[b//2:e//2,a//2:c//2]))
    # shelves
    B.sort(key=lambda t:-t[1].shape[0]); WW=1000; x=y=h=0; pos=[]
    for n,b in B:
        if x+b.shape[1]>WW: y+=h+4; x=h=0
        pos.append((x,y)); x+=b.shape[1]+4; h=max(h,b.shape[0])
    o=np.zeros((y+h,WW,3),np.uint8)
    for (n,b),(x,y) in zip(B,pos): o[y:y+b.shape[0],x:x+b.shape[1]]=b; M[n]=[x,y,b.shape[1],b.shape[0]]
    from pack import save
    save('mend_'+'_'.join(sys.argv[2:]),o,505000); print('MEND',json.dumps(M,separators=(',',':')))
if __name__=='__main__' and sys.argv[1]=='apply':
    from sharp import sharp
    G=cv2.imread(sys.argv[2]); M=json.load(open(sys.argv[3])); os.makedirs('got/mend',exist_ok=True); names=sorted({k.split(':')[0] for k in M})
    for n in names:
        w=cv2.imread(f'tvout/{n}.jpg'); ma=mask(n); out=np.zeros((1080,1920,4),np.uint8); print(n,end=' ')
        for j,(a,b,c,e) in enumerate(boxes(n)):
            x,y,ww,hh=M[f'{n}:{j}']; d=sharp(G[y:y+hh,x:x+ww]); d=cv2.resize(d,(c-a,e-b)) if d.shape[:2]!=(e-b,c-a) else d; o=w[b:e,a:c]; m=mask(n)[b:e,a:c]
            if len(P[n])>1: m=np.zeros((1080,1920),np.uint8); cv2.fillPoly(m,[np.int32([(u*16,v*16) for u,v in P[n][j]])],255,cv2.LINE_AA,4); m=m[b:e,a:c]
            k=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2); ring=((cv2.dilate(m,k(34))>0)&(m<8)).astype(np.float32)
            # what fits around the spot: place and light, carried into it
            fl=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(gray(o),gray(d),None); fl=np.clip(fl,-9,9); df=cv2.absdiff(cv2.GaussianBlur(o,(0,0),2),cv2.GaussianBlur(d,(0,0),2)).max(2); r=ring*(df<60)+1e-6
            def carry(v,zs=((10,1),(30,.06),(90,.004))): t=sum(cv2.GaussianBlur(r,(0,0),z)*q for z,q in zs)+1e-9; return np.stack([sum(cv2.GaussianBlur(v[...,i].astype(np.float32)*r,(0,0),z)*q for z,q in zs)/t for i in range(v.shape[2])],2)
            F=carry(fl); yy,xx=np.mgrid[0:e-b,0:c-a].astype(np.float32); d=cv2.remap(d,xx+F[...,0].astype(np.float32),yy+F[...,1].astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            g=np.clip(np.log((cv2.GaussianBlur(o.astype(np.float32),(0,0),4)+5)/(cv2.GaussianBlur(d.astype(np.float32),(0,0),4)+5)),-.3,.3); d=np.clip(d*np.exp(carry(g)),0,255).astype(np.uint8)
            al=cv2.GaussianBlur(m,(0,0),5); al=np.minimum(255,np.maximum(al.astype(int),0)).astype(np.uint8); s=out[b:e,a:c]; q=al>s[...,3]; s[q,:3]=d[q]; s[...,3]=np.maximum(s[...,3],al); print('fit',round(float((r>.5).sum()/max(1,ring.sum())),2),'moved',np.abs(F).max().round(1),'light',np.exp(carry(g)).min().round(2),np.exp(carry(g)).max().round(2),end='; ')
        cv2.imwrite(f'got/mend/{n}.png',out); print()
