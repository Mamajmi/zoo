# requests for the sheets of eight: reqd.py out.json paid|free first_index d1=media_id ...
import json,sys
from req import P,N,SIDE
from dense import PAIRS
W=dict(elephant_ride=('elephant','savanna: '+P['elephant']),gazelle_ride=('gazelle',P['gazelle']),flamingo_ride=('flamingo',P['flamingo']),kangaroo_ride=('kangaroo',P['kangaroo']),penguin_ride=('penguin',P['penguin']))
who=lambda k:N.get(k,k)
SNAKE="the big orange flowers, the big leaves and the grass at the left edge of the painted part go on outside it and are completed there; there is only the one stone path that the painted part shows in its middle, no second path at the left; the sky, the branch and the tree at the right edge go on outside too"
NOTES=dict(f_horse="the painted part already shows the setting sun at its left edge: the new part on the left shows only the sea and the evening clouds, no second sun and no second light path on the water",a_horse_ride="the painted part already shows the setting sun: no second sun and no second light path on the water",
 a_snake_feed=SNAKE,a_snake_pat=SNAKE,a_snake_ride=SNAKE,
 a_parrot_feed="the clouds, the island, the coast line, the bay, the rock and the big pink flower at the edges of the painted part go on naturally outside",a_parrot_pat="the clouds, the island, the coast line and the bay at the edges of the painted part go on naturally outside",a_parrot_hug="the clouds, the island, the coast line and the bay at the edges of the painted part go on naturally outside")
DO=dict(feed="feeding",pat="patting",hug="hugging",ride="riding")
def mixed(cells):
    o=[]
    for i,c in enumerate(cells):
        t,n=c.split('_',1); k=n if t=='f' else n.rsplit('_',1)[0]; w=('FIRST','SECOND','THIRD','FOURTH')[i//2]+' ROW, '+('left','right')[i%2]
        x=f"{w}: a boy "+(f"waiting; only landscape in the new part, no animal" if t=='f' else f"{DO[n.rsplit('_',1)[1]]} a {who(k)}")+f". The place: {P[k]}."
        if t=='f' and SIDE[k]!='C': x+=f" The painted part lies at the {dict(L='LEFT',R='RIGHT')[SIDE[k]]} edge of this picture and stays exactly there."
        if c in NOTES: x+=' Important: '+NOTES[c]+'.'
        o.append(x)
    return ' '.join(o)+' '
def text(d):
    from dense import REPAIR
    if d in REPAIR: return FRAME[0].replace('eight',{4:'four',5:'five',6:'six',7:'seven',8:'eight'}[len(REPAIR[d])]).replace('two columns and four rows','two columns')+mixed(REPAIR[d])+FRAME[1]
    if d=='d5': col="FIRST ROW, left: "+P['zebra']+f"; right: a boy riding on an elephant, {P['elephant']}. SECOND ROW, left: a boy riding on a gazelle, {P['gazelle']}; right: a boy riding on a flamingo, {P['flamingo']}. THIRD ROW, left: a boy riding on a kangaroo, {P['kangaroo']}; right: a boy with a penguin, {P['penguin']}. FOURTH ROW, left: {P['gazelle']}; right: {P['giraffe']}. In the first picture of the first row and in both pictures of the fourth row the new parts show only landscape, no animals. In the left picture of the fourth row the painted part lies at the RIGHT edge of the picture and stays there, in the right picture of the fourth row it lies at the LEFT edge and stays there: do not move the boy towards the middle. "
    else:
        a,b=PAIRS[d]; col=f"LEFT COLUMN, all four pictures: a boy and a {who(a)}. The place: {P[a]}. RIGHT COLUMN, all four pictures: a boy and a {who(b)}. The place: {P[b]}. In the two pictures of the top row the new parts show only landscape, no animals. "
        for c,k in (('left',a),('right',b)):
            e={'L':'LEFT','R':'RIGHT'}.get(SIDE[k])
            if e: col+=f"In the top {c} picture the painted part lies at the {e} edge of the picture and stays exactly there: do not move the boy towards the middle, do not add anything beyond that edge. "
        if 'turtle' in (a,b): col+="In the top left picture the boy lies on his stomach and his legs are cut off at the edge of the painted part: complete his dark blue trousers and white shoes there. "
    return FRAME[0]+col+FRAME[1]
FRAME=("Reference picture 1 is a sheet with eight wide film pictures: two columns and four rows, separated by narrow black bars. None of them is finished: in each one only a part is painted (at the left, in the middle or at the right), and everything beside it is an empty flat grey area. Finish all eight: replace every grey area with the continuation of the same place, so that each of the eight becomes one complete wide picture, painted from its left bar to its right bar, without any visible seam, border, frame or grey. The painted parts stay exactly as they are, at the same positions and the same sizes: the same little cartoon boy, the same animals, the same faces, the same horizon and sky. ","In the other rows, where the body of the animal or of the boy is cut off at the edge of the painted part, complete it naturally; beyond it there is only landscape. Everything that reaches the edge of a painted part (clouds, coast lines, hills, trees, flowers, stones, walls, paths) goes on across that edge without a jump: no line, no colour step and no cut object may be seen there. There is only one sun or moon in a picture: where the painted part shows it, the new part has none. Each picture keeps its own light, colours, sharpness and horizon height. Same bright polished 3D cartoon film style, crisp and detailed. No second boy, no second animal, no other people or animals. The black bars stay exactly where they are. No text, no letters, no logo.")
out,how,i0=sys.argv[1],sys.argv[2],int(sys.argv[3]); R=[]; ids=json.load(open('ids.json'))
for j,x in enumerate(sys.argv[4:]):
    d,_,m=x.partition('=')
    if m: ids[d]=m
    R.append(dict(index=i0+j,params=dict(model='gpt_image_2_6',aspect_ratio='8:9',resolution='2k',quality='medium',use_unlim=how=='free',use_case='edit',prompt=text(d),medias=[dict(role='image_references',value=ids[d])])))
json.dump(ids,open('ids.json','w')); json.dump(dict(requests=R),open(out,'w')); print(len(R),[(r['index'],x.split('=')[0]) for r,x in zip(R,sys.argv[4:])],[len(r['params']['prompt']) for r in R])
