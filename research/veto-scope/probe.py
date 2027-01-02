"""Run with #84 research/sofar on PYTHONPATH at 80a7e1a21450702243bdcaf5ac015237e8dcf058."""
from sofar import Reader

base=[
    (['day = 1'],[],[]),
    (['eligible'],['day = 1'],[]),
    (['renews'],['eligible'],['notice']),
    (['invoice'],['renews'],[]),
    (['delivered'],[],[]),
    (['old'],[],[]), (['new'],[],[])
]
questions=['renews','invoice','delivered','old']

def trial(reads,veto,rule,quantities=()):
    reader=Reader({
        'base':(['eligible','renews','notice','invoice','delivered','old','new'],['day'],[],False),
        'audit':(['memo'],list(quantities),reads,veto)
    })
    for i,x in enumerate(base,1):
        reader.hear(('base',i,1,i,x,True))
    reader.hear(('base',len(base)+1,1,None,None,None))
    before=[reader.answer(q,1) for q in questions]
    reader.hear(('audit',1,1,1,rule,True))
    reader.hear(('audit',2,1,None,None,None))
    after=[reader.answer(q,1) for q in questions]
    assert all(a['answer']=='must' for a in before)
    assert all(a['standing']=='settled' for a in after)
    return [q for q,a in zip(questions,before) if a['standing']=='so far'],[
        q for q,a in zip(questions,after) if a['answer']!='must']

narrow=(['clash'],['old','new'],[])
dependent=(['clash'],['eligible','old'],[])
number=(['day = 2'],[],[])
for label,args,expected in [
    ('wide',(['old','new','eligible','delivered'],True,narrow),(questions,['old'])),
    ('narrow',(['old','new'],True,narrow),(['old'],['old'])),
    ('depends',(['eligible','old'],True,dependent),(questions[:2]+['old'],questions[:2]+['old'])),
    ('undeclared clash',(['eligible','old'],False,dependent),([],questions[:2]+['old'])),
    ('declared number',([],False,number,['day']),(questions[:2],questions[:2])),
    ('undeclared number',([],False,number),([],questions[:2])),
]:
    actual=trial(*args)
    print(label,'provisional before / changed after',actual)
    assert actual==expected
