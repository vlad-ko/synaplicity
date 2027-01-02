"""R1 to R6 and the two predicted failures. Direct answers come from listing every world of every service together. python3 trial.py 300 [first seed]"""
import collections,itertools,json,os,random,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../uncertainty',here+'/../planner',here+'/../common']
from result import *
from oracle import value
import planner
def service(r,i,shared):
    """Two or three private unknowns, rules over private and shared names, one claim and some evidence."""
    P=[f'p{i}{j}' for j in range(r.randint(2,3))]; names=P+list(shared); R={}
    for j in range(3):
        x=lambda:(lambda y:y if r.random()<.65 else ['not',y])(r.choice(names)); k=f'c{i}' if j==2 else f'r{i}{j}'
        R[k]=r.choice([lambda:['or',x(),x()],lambda:['and',x(),x()],lambda:['=',x(),x()],lambda:['if',x(),x(),x()]])(); names.append(k)
    return dict(i=i,private=P,shared=list(shared),rules=R,claim=f'c{i}')
def run(s,v):
    v=dict(v)
    for n,e in s['rules'].items(): v[n]=bool(value(e,v))
    return v
def payload(s,ev,leave=(),engine=False,**over):
    """What one service sends. Listing here; 'engine' asks the #66 planner for each combination instead."""
    names=[s['claim']]+[x for x in s['shared'] if x not in leave]; C={}
    if engine:
        m=dict(steps=0,unknowns={u:'bool' for u in s['private']+s['shared']},rules=s['rules'],evidence={str(k):dict(says=st(s,e)) for k,e in enumerate(ev)}); at=lambda n:n+'@0' if n in s['rules'] else n
        for p in itertools.product((False,True),repeat=len(names)):
            if planner.answer(m,dict(ask=['and',*[at(n) if v else ['not',at(n)] for n,v in zip(names,p)]],evidence=list(m['evidence']))) in('must','open'): C[p]=1
    else:
        for b in itertools.product((False,True),repeat=len(s['private']+s['shared'])):
            v=run(s,zip(s['private']+s['shared'],b))
            if all(v[n]==x for n,x in ev): p=tuple(v[n] for n in names); C[p]=C.get(p,0)+1
    P=sorted(C); a=dict(means={n:'def:'+n for n in names},source=f"service {s['i']}",day=3,evidence=ev,view='on call',left_out=['def:'+x for x in s['shared'] if x in leave],count=None if engine else [C[p] for p in P]); a.update(over); return json.loads(json.dumps(make(names,P,**a)))
def st(s,e): n,x=e; n=n+'@0' if n in s['rules'] else n; return n if x else ['not',n]
def network(r):
    """Chain, tree or loop of two to four services. Neighbors share a name, and sometimes everyone shares one."""
    k=r.randint(2,4); shape=r.choice(['chain','tree','loop']); E=[(i,i+1) for i in range(k-1)] if shape!='tree' else [(r.randrange(i),i) for i in range(1,k)]; E+=[(0,k-1)] if shape=='loop' and k>2 else []; sh={i:[] for i in range(k)}
    for n,(a,b) in enumerate(E): sh[a].append(f's{n}'); sh[b].append(f's{n}')
    if r.random()<.3: [x.append('all') for x in sh.values()]
    S=[service(r,i,sh[i]) for i in range(k)]; names=sorted({x for v in sh.values() for x in v}); real={n:r.random()<.5 for n in names}; ev=[]
    for s in S:
        v=run(s,{**real,**{p:r.random()<.5 for p in s['private']}}); pick=r.sample(s['private']+list(s['rules']),r.randint(0,2)); ev.append([(n,v[n]) for n in pick])
    if r.random()<.1 and ev[0]: n,x=ev[0][0]; ev[0].append((n,not x))
    return S,names,ev
def direct(S,names,ev):
    """Every world of all services at once: (claims, shared names) -> how many."""
    C=collections.Counter(); P=[p for s in S for p in s['private']]
    for b in itertools.product((False,True),repeat=len(names)):
        sh=dict(zip(names,b)); per=[]
        for s,e in zip(S,ev):
            c=collections.Counter()
            for q in itertools.product((False,True),repeat=len(s['private'])):
                v=run(s,{**{x:sh[x] for x in s['shared']},**dict(zip(s['private'],q))})
                if all(v[n]==x for n,x in e): c[v[s['claim']]]+=1
            per.append(c)
        for cs in itertools.product((False,True),repeat=len(S)):
            w=1
            for c,x in zip(per,cs): w*=c[x]
            if w: C[cs]+=w
    return C
def study(count,start=0):
    T=collections.Counter(); first={}
    for seed in range(start,start+count):
        r=random.Random(seed); S,names,ev=network(r); D=direct(S,names,ev); pay=[payload(s,e) for s,e in zip(S,ev)]; claims=[s['claim'] for s in S]
        if seed%10==0: T['engine: results']+=1; T['engine: different']+=any(payload(s,e,engine=True)['possible']!=p['possible'] for s,e,p in zip(S,ev,pay))
        order=list(range(len(S))); r.shuffle(order); a=pay[order[0]]
        for n,i in enumerate(order[1:],2): # forget a shared name as soon as no one still to come uses it
            a=combine(a,pay[i]); later={x for j in order[n:] for x in S[j]['shared']}; a=json.loads(json.dumps(forget(a,claims+list(later))))
        loop=a=None or a; T['networks']+=1; F=[]
        for i,j in itertools.combinations(range(len(S)),2):
            for table in range(16): F.append((i,j,table))
        f=lambda i,j,t:lambda w:t>>(2*w[claims[i]]+w[claims[j]])&1
        g=lambda i,j,t:verdict({bool(t>>(2*c[i]+c[j])&1) for c in D}); total=sum(D.values())
        # a message from service 0 again, then the finished result merged with itself and with a late copy
        again=a
        for x in [pay[0],pay[0],a]:
            again=combine(again,x)
        again=forget(again,claims); blind={**a,'count':a['count']}; x0=pay[0]; blind=dict(combine({**a,'rests_on':{}},{**x0,'rests_on':{}}))
        left=r.choice(names); short=None
        for i in range(len(S)): p=payload(S[i],ev[i],leave=[left]); short=p if short is None else combine(short,p)
        for i,j,t in F:
            d=g(i,j,t); h=f(i,j,t); T['R1 questions']+=1; T['R1 different']+=ask(a,h)!=d; T['R2 yes/no moved by repeats']+=ask(again,h)!=d
            if total: T['counts checked']+=1; T['counts different']+=abs(chance(a,h)-sum(c for k,c in D.items() if t>>(2*k[i]+k[j])&1)/total)>1e-12; T['R2 counts given after repeats']+=again['count'] is not None; T['R2 counts wrong if repeats are not refused']+=abs(chance(blind,h)-chance(a,h))>1e-12
            q=ask(short,h); T['R3 asked']+=1; T['R3 false certainty']+=q not in('open',d); T['R3 withheld']+=q=='open' and d!='open'; T['R3 could be given']+=d!='open'; T['R3 admits it']+=bool(short['left_out'])
            # simpler: send only the verdict, and combine with three-valued logic
            v=[ask(pay[k],lambda w:w[claims[k]]) for k in(i,j)]; known=[{'must':{True},'ruled out':{False}}.get(x,{False,True}) for x in v]; s3=verdict({bool(t>>(2*x+y)&1) for x in known[0] for y in known[1]}) if 'contradiction' not in v else 'contradiction'; T['verdict only: withheld']+=s3=='open' and d!='open'; T['verdict only: wrong']+=s3 not in('open',d)
        # R6
        for p in pay[1:]:
            common=[n for n in p['names'] if n in pay[0]['names']]; tries=[dict(p,view='someone else')]+([dict(p,means={**p['means'],common[0]:'def:other'})] if common else []); old=json.loads(json.dumps(pay[0])); old['rests_on']={'service 0':[2,'earlier']}; tries.append(old)
            for x in tries:
                T['R6 tried']+=1
                try: combine(pay[0],x); T['R6 accepted']+=1
                except Refused: pass
    return dict(T)
def sizes():
    """R4 and R5: bytes sent, as private and shared parts grow."""
    out=dict(private={},shared={}); r=random.Random(7); size=lambda x:len(json.dumps(x,separators=(',',':')))
    def big(private,shared):
        P=[f'p{j}' for j in range(private)]; X=[f's{j}' for j in range(shared)]; R={}; last=None
        for j,n in enumerate(P+X): R[f'r{j}']=n if last is None else [r.choice(['and','or']),last,n]; last=f'r{j}'
        m=dict(steps=0,unknowns={u:'bool' for u in P+X},rules=R,evidence={}); return m,X,last+'@0'
    for private in(10,100,1000):
        m,X,c=big(private,4); rows=[p for p in itertools.product((False,True),repeat=5) if planner.answer(m,dict(ask=['and',*[n if v else ['not',n] for n,v in zip([c]+X,p)]],evidence=[])) in('must','open')]; x=make(['claim']+X,rows,{n:'def:'+n for n in ['claim']+X},'service',3,[],'on call'); out['private'][private]=dict(boundary=size(x),rules=size(m))
    for shared in(2,4,6,8,10,12,14):
        m,X,c=big(20,shared); ops=[m['rules'][f'r{j}'][0] for j in range(20,20+shared)]; rows=set()
        for p in itertools.product((False,True),repeat=shared):
            for start in(False,True):
                v=start
                for o,z in zip(ops,p): v=(v and z) if o=='and' else (v or z)
                rows.add((v,*p))
        x=make(['claim']+X,sorted(rows),{n:'def:'+n for n in ['claim']+X},'service',3,[],'on call'); out['shared'][shared]=dict(boundary=size(x),rules=size({**m,'means':x['means'],'rests_on':x['rests_on'],'view':x['view']}))
    return out
def failures():
    X=lambda n,rows,src,means=None,**k:make(n,rows,means or {x:'def:'+x for x in n},src,3,[],'on call',**k); T,F=True,False
    a=X(['paged','link'],[(T,T),(F,F)],'phone'); b=X(['healthy','link'],[(T,T)],'network') # 'link' is a radio link here and a web link there
    old=X(['x'],[(T,)],'archive'); return dict(one_name_two_things=dict(told=ask(combine(a,b),lambda w:w['paged']),truth='open'),withdrawn_after_sending=dict(told=ask(old,lambda w:w['x']),truth='open once the record is withdrawn'))
def cases():
    """Codex's G1, L1 and V1, with the answers written in CASES.md."""
    from silence import Log
    T,F=True,False; A=lambda n,rows,src='archive',day=1,**k:make(n,rows,{x:'def:'+x for x in n},src,day,[src,day],'on call',**k); out={}; W=lambda f:[p for p in itertools.product((F,T),repeat=2) if f(*p)]; a=lambda w:w['A']; b=lambda w:w['B']; see=lambda n,v,src:A([n],[(v,)],src,2)
    for name,f,want in(('same bit',lambda x,y:x==y,['ruled out','open','must','contradiction']),('opposite bit',lambda x,y:x!=y,['must','ruled out','ruled out','ok']),('two probes',lambda x,y:True,['open','open','open','ok'])):
        g=A(['A','B'],W(f),'wiring'); two=combine(g,see('A',T,'archive A')); three=combine(two,see('B',F,'archive B')); got=[ask(g,lambda w:w['A']!=w['B']),ask(g,lambda w:w['A'] and w['B']),ask(two,b),'contradiction' if not three['possible'] else 'ok']; out['G1 '+name]=got==want and ask(g,lambda w:w['A'])=='open'
    for name,f,want in(('nothing linked',lambda x,y:True,['open','open']),('exact link',lambda x,y:x==y,['must','ruled out']),('one-way link',lambda x,y:x or not y,['must','open'])):
        g=A(['X','Y'],W(f),'model',supposing=[] if name=='nothing linked' else ['the link is real']); out['L1 '+name]=settles(g,lambda w:w['X'])['Y']==want
    g=combine(A(['X','Y'],W(lambda x,y:x==y),'model',supposing=['the link is real']),see('Y',T,'receipt')); out['L1 a hypothesis stays marked']=ask(g,lambda w:w['X'])=='must' and g['supposing']==['the link is real']
    full=[(0,'alerts','reports',0,9,9,None),(1,'alerts','reversals',0,9,9,None)]; policy=[('alerts',0,9,1)]; say=lambda rep,who:json.dumps(Log(rep,[],full,policy).any(['alerts'],0,9,9,who,9)); secret=[(7,'alerts',4,5,1)]
    out['V1 identical for an ordinary reader']=say([],2)==say(secret,2) and 'unknown' in say([],2); out['V1 the authorized reader differs']=say([],1)!=say(secret,1)
    return out
if __name__=='__main__':
    k=int(sys.argv[1]); z=int(sys.argv[2]) if sys.argv[2:] else 0; o=dict(study=study(k,z),sizes=sizes(),failures=failures(),cases=cases())
    for n,v in o.items(): print(n,json.dumps(v))
    t=o['study']; sys.exit(bool(t['R1 different']+t['counts different']+t['R2 yes/no moved by repeats']+t['R3 false certainty']+t.get('R6 accepted',0)+t['engine: different']) or not all(o['cases'].values()))
