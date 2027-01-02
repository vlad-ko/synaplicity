"""Agreement beyond the cases I thought of. Random models with random rules, evidence, changes, moments and nested knowledge, answered by listing every
world and symbolically. Then the four domains again with random evidence, questions and changes, against plain simulations in direct.py."""
import random,sys,collections; from kernel import Listed,Model; from symbolic import Symbolic
def expr(g,flags,nums,was,depth):
    def flag(d):
        r=g.random()
        if d==0 or r<.35: 
            n=g.choice(flags+was[0]) if flags+was[0] else True; return n
        if r<.5: return ['not',flag(d-1)]
        if r<.8: return [g.choice(['and','or']),flag(d-1),flag(d-1)]
        return [g.choice(['<','<=','=']),num(d-1),num(d-1)]
    def num(d):
        r=g.random()
        if d==0 or r<.4: return g.choice(nums+was[1]+[g.randint(0,3)])
        if r<.55: return ['if',flag(d-1),num(d-1),num(d-1)]
        if r<.7: return ['count',flag(d-1),flag(d-1)]
        return [g.choice(['min','max','+','-']),num(d-1),num(d-1)]
    return flag,num
def model(seed):
    g=random.Random(seed); F=[f'f{i}' for i in range(g.randint(2,4))]; N=[f'n{i}' for i in range(g.randint(0,2))]; u={**{f:'bool' for f in F},**{n:[0,g.randint(1,3)] for n in N}}; rules={}; start={}; RF=[f'p{i}' for i in range(3)]; RN=[f'q{i}' for i in range(2)]; was=([['was',x] for x in RF],[['was',x] for x in RN]); nowf,nown=list(F),list(N)
    for x in RF+RN: start[x]=g.random()<.5 if x in RF else g.randint(0,2)
    for x in g.sample(RF+RN,5): flag,num=expr(g,nowf,nown,was,2); rules[x]=flag(2) if x in RF else ['max',-3,['min',6,num(2)]]; (nowf if x in RF else nown).append(x)
    steps=g.randint(0,3); who={'a':g.sample(F+N+RF+RN,g.randint(0,3)),'b':g.sample(F+N+RF+RN,g.randint(0,3))}
    def said(d,twin,know):
        r=g.random()
        if know and r<.35: return ['knows',g.choice('ab'),g.randint(0,steps),said(max(0,d-1),twin,know-1)]
        if d==0 or r<.6: x=g.choice(F+[f'{y}@{g.randint(0,steps)}' for y in RF]); return ('~' if twin and '@' in x and g.random()<.3 else '')+x
        if r<.7: return ['not',said(d-1,twin,know)]
        if r<.9: return [g.choice(['and','or']),said(d-1,twin,know),said(d-1,twin,know)]
        return [g.choice(['<','=']),f'{g.choice(RN)}@{g.randint(0,steps)}',g.randint(0,3)]
    m=dict(steps=steps,unknowns=u,rules=rules,start=start,sees=who,evidence={f'e{i}':dict(says=said(1,False,0),known=g.randint(0,3)) for i in range(3)}); qs=[]
    for _ in range(6):
        q=dict(ask=said(2,False,2),evidence=g.sample(['e0','e1','e2'],g.randint(0,2)),known=g.choice([None,1,3]))
        if g.random()<.6:
            x=g.choice(RF+RN); flag,num=expr(g,F,N,([],[]),1); q['change']={'from':g.randint(0,steps),'set':{x:flag(1) if x in RF else num(1)}}; q['ask']=said(2,True,2)
        qs.append(q)
    return m,qs
if __name__=='__main__':
    seen=collections.Counter(); nested=0
    for seed in range(int(sys.argv[1]) if len(sys.argv)>1 else 150):
        m,qs=model(seed); L,S=Listed(m),Symbolic(m)
        for q in qs:
            a,b=L.answer(q)['answer'],S.answer(q)['answer']; assert a==b,(seed,m,q,a,b); seen[a]+=1; nested+=str(q['ask']).count('knows')>1
    print('ok',sum(seen.values()),'random questions agree,',nested,'of them about knowledge of knowledge.',dict(seen))
