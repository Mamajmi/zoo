# what part of each tall picture the TV shows. films: side (where the film stands on the wide picture: L left edge, R right edge, C middle), then top and height of the first and the last view
FILMS=dict(arabian=('C',.17,.70,.27,.57),bear=('L',.16,.72,.28,.58),bird=('R',.18,.80,.25,.62),camel=('L',.12,.82,.16,.74),cat=('R',.18,.78,.26,.67),chimpanzee=('C',.14,.78,.32,.60),cow=('L',.20,.68,.33,.54),crocodile=('L',.18,.68,.30,.54),
 crow=('C',.20,.72,.35,.55),dog=('L',.16,.76,.25,.66),dolphin=('C',.12,.78,.22,.65),donkey=('C',.16,.68,.31,.53),elephant=('R',.16,.78,.21,.71),falcon=('L',.05,.91,.26,.68),fish=('C',.16,.81,.25,.69),flamingo=('C',.18,.70,.28,.59),fox=('R',.18,.77,.26,.68),
 gazelle=('R',.18,.76,.26,.67),giraffe=('L',.0,1.0,.02,.94),goat=('C',.18,.72,.35,.54),goose=('R',.20,.74,.32,.61),hamster=('C',.18,.72,.20,.66),hedgehog=('R',.16,.72,.28,.55),hen=('C',.18,.70,.32,.54),hippo=('L',.16,.76,.32,.58),horse=('R',.16,.77,.24,.68),
 kangaroo=('L',.12,.82,.23,.69),ladybug=('C',.14,.74,.28,.54),lion=('L',.15,.80,.19,.74),monkey=('C',.10,.84,.37,.57),orangutan=('R',.04,.91,.25,.67),orca=('R',.16,.80,.41,.54),owl=('L',.03,.93,.21,.72),panda=('L',.18,.75,.26,.66),parrot=('R',.02,.94,.20,.70),
 peacock=('R',.06,.80,.06,.79),penguin=('C',.18,.70,.31,.55),pigeon=('C',.14,.76,.37,.53),polarbear=('R',.06,.88,.17,.75),rabbit=('C',.12,.82,.18,.72),raccoon=('C',.16,.74,.33,.54),sheep=('L',.14,.80,.26,.67),snake=('C',.20,.67,.32,.54),squirrel=('C',.14,.74,.31,.54),
 tiger=('L',.18,.74,.27,.63),turtle=('R',.14,.72,.30,.54),whale=('L',.14,.78,.14,.77),zebra=('C',.15,.79,.21,.70))
# actions: where the highest head begins and where the feet end
ACTS={k:dict(zip(('feed','pat','hug','ride'),v)) for k,v in dict(
 arabian=((.07,.97),None,(.09,.98),(.09,.97)),bear=(None,(.33,.87),(.25,.88),(.10,.88)),bird=((.17,.97),(.17,.97),(.17,.97),None),camel=(None,(.20,.99),(.10,.99),(.11,.90)),cat=((.30,1.),(.30,.99),None,(.13,.96)),chimpanzee=((.29,.92),(.30,.92),None,(.13,.93)),
 cow=((.30,.95),(.30,.95),None,(.08,.95)),crocodile=((.18,.88),None,(.17,.88),(.15,.85)),crow=(None,(.11,.95),(.12,.96),(.14,.97)),dog=((.25,.91),None,(.23,.91),(.11,.90)),dolphin=((.26,.86),None,(.20,.88),(.14,.76)),donkey=((.26,.92),(.26,.92),None,(.13,.92)),
 elephant=((.23,.88),(.33,1.),(.33,1.),(.11,.85)),falcon=((.20,1.),(.23,1.),(.17,1.),None),fish=(None,(.06,1.),(.06,.90),(.06,.90)),flamingo=((.22,.92),(.28,.87),(.17,.97),(.20,.80)),fox=((.28,.91),(.25,.92),None,(.04,1.)),gazelle=((.27,.90),(.27,.90),(.25,.90),(.07,.80)),
 giraffe=(None,(.05,.95),(.05,.95),(.05,.95)),goat=(None,(.20,.92),(.18,.92),(.12,.85)),goose=(None,(.40,.95),(.40,.93),(.03,.94)),hamster=((.11,.82),(.06,.88),(.08,.88),None),hedgehog=(None,(.35,.82),(.18,.80),(.13,.93)),hen=(None,(.24,.90),(.09,.95),(.10,.95)),
 hippo=(None,(.34,.82),(.28,.82),(.17,.85)),horse=((.18,.90),(.18,.90),None,(.10,.93)),kangaroo=((.15,.95),(.17,.94),(.11,.96),(.20,.91)),ladybug=((.08,1.),(.07,1.),(.07,1.),None),lion=((.24,.93),(.30,.80),None,(.10,.95)),monkey=((.22,.97),(.22,.97),(.22,.97),None),
 orangutan=(None,(.19,.80),(.17,.82),(.09,.95)),orca=((.30,.87),(.30,.87),None,(.19,.90)),owl=((.22,.92),(.20,.92),(.18,.93),None),panda=(None,(.32,.82),(.20,.90),(.14,.87)),parrot=((.20,1.),(.18,1.),(.18,1.),None),peacock=((.30,.93),None,(.15,.95),(.15,.95)),
 penguin=((.13,.89),(.22,.88),(.22,.88),(.10,.90)),pigeon=((.18,.98),(.16,1.),(.17,1.),None),polarbear=((.17,.90),(.37,.78),None,(.14,.95)),rabbit=(None,(.17,.87),(.13,.87),(.12,.92)),raccoon=(None,(.24,.88),(.13,1.),(.18,1.)),sheep=((.30,.87),(.27,.87),None,(.20,.87)),
 snake=((.14,.97),(.14,.97),None,(.14,.97)),squirrel=(None,(.20,.96),(.19,1.),(.19,1.)),tiger=((.25,.86),None,(.20,.86),(.16,.87)),turtle=((.31,.76),None,(.31,.76),(.15,.76)),whale=((.04,.87),None,(.23,.87),(.08,.85)),zebra=((.16,.91),(.15,.91),None,(.06,.94))).items()}
def view(k,h):
    a,b=ACTS[k][h]; top=max(0,a-.06); bot=min(b+.04,top+.80,1.0); H=max(.60,bot-top); top=min(max(0,(top+bot)/2-H/2),1-H); return round(top,3),round(H,3)
# the sheets: three action pictures under each other
SHEETS={k:[f'{k}_{h}' for h in ('feed','pat','hug','ride') if ACTS[k][h]][:3] for k in ACTS}
SHEETS['x1']=['elephant_ride','flamingo_ride','gazelle_ride']; SHEETS['x2']=['kangaroo_ride','penguin_ride']
if __name__=='__main__':
    assert len(FILMS)==48 and len(ACTS)==48; n=sum(len(v) for v in SHEETS.values()); print(len(SHEETS),'sheets',n,'pictures'); print({k:view(*k.split('_')) for v in SHEETS.values() for k in v}['lion_feed'])
