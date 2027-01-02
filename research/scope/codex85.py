"""After the freeze: #85's six situations, under scoped authority. python3 codex85.py"""
from grants import *
Q=['renews','invoice','delivered','old']; BASE=[(['day = 1'],[],[]),(['eligible'],['day = 1'],[]),(['renews'],['eligible'],['notice']),(['invoice'],['renews'],[]),(['delivered'],[],[]),(['old'],[],[]),(['new'],[],[])]
def trial(grants,rule,enforce=True):
    D=Desk(['base'],['audit'],enforce); n=0
    for g in grants: n+=1; D.hear(('base',n,1,f'g{n}',('grant','audit',g,False,1,9),True))
    for x in BASE: n+=1; D.hear(('base',n,1,f'r{n}',('rule',x),True))
    D.hear(('base',n+1,1,None,None,None)); before=[q for q in Q if D.ask(q,1)['standing']!='settled']; was={q:D.ask(q,1)['answer'] for q in Q}; D.hear(('audit',1,1,'x',('rule',rule),True)); D.hear(('audit',2,1,None,None,None)); after=[q for q in Q if D.ask(q,1)['answer']!=was[q]]; held=D.ask('old',1).get('held back',[]); return before,after,[h[0] for h in held]
narrow=(['clash'],['old','new'],[]); dependent=(['clash'],['eligible','old'],[]); number=(['day = 2'],[],[])
for name,g,rule in (('wide',[shape('forbid',None,(),['old','new','eligible','delivered'])],narrow),('narrow, listed',[shape('forbid',None,(),['old','new'])],narrow),('narrow, only together',[shape('forbid',None,['old','new'])],narrow),('depends',[shape('forbid',None,['eligible','old'])],dependent),('undeclared objection',[],dependent),('declared number',[shape('limit',('0','day'))],number),('undeclared number',[],number)): b,a,h=trial(g,rule); print(f'{name:24} provisional before {b}  changed after {a}  held back {h}')
