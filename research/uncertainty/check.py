"""U1 to U5 against trying everything, in separate code. python3 check.py 300 [first seed]"""
import collections,itertools,json,random,sys
from silence import Log
from status import Uncertain,nulls
# ---- silence ----
def history(r,T=6):
    """A small random history from two sources, with overlapping claims. Some claims are withdrawn and some turn out false."""
    rep=[]; rev=[]; cl=[]; pol=[]
    for i in range(r.randint(0,3)): t=r.randint(0,T); rep.append((i,r.choice('ab'),t,r.randint(t,T+2),r.choice([0,0,0,1])))
    for i,_,t,k,_ in rep:
        for _ in range(r.choice([0,0,1,2])): d=r.randint(t,T+1); rev.append((i,d,r.randint(d,T+2),r.randint(0,1)))
    rev=list({(i,d):(i,d,k,o) for i,d,k,o in rev}.values())
    for j in range(r.randint(2,7)):
        a=r.randint(0,T); b=r.randint(a,T+2) if r.random()<.5 else T+2; kind=r.choice(['reports','reversals']); a=0 if r.random()<.5 else a; k=r.randint(0,T+2); cl.append((j,r.choice('ab'),kind,a,b,k,r.choice([None,None,None,r.randint(k,T+2)])))
    for s in 'ab':
        if any(x[4] and x[1]==s for x in rep) or r.random()<.15: pol.append((s,0,T+2,1))
    return rep,rev,cl,pol
def replay(h,sources,a,b,day,who,at):
    """Every way the missing part could be. A hidden report or reversal is allowed unless a claim that still stands says it would have arrived."""
    rep,rev,cl,pol=h; see=[x for x in rep if x[3]<=day and x[4] in(0,who)]; ids={x[0]:x for x in see}; seen=[x for x in rev if x[0] in ids and x[2]<=day and x[1]<=at]; b=min(b,at)
    stand=[]
    for c in cl:
        if c[5]>day or c[6] is not None and c[6]<=day: continue
        broke=any(x[1]==c[1] and c[3]<=x[2]<=c[4] and x[3]>c[5] for x in see) if c[2]=='reports' else any(ids[x[0]][1]==c[1] and c[3]<=x[1]<=c[4] and x[2]>c[5] for x in rev if x[0] in ids and x[2]<=day)
        if not broke: stand.append(c)
    may=lambda src,kind,t:not any(c[1]==src and c[2]==kind and c[3]<=t<=c[4] for c in stand); extra=False
    for src in sources:
        for t in range(a,min(b,day)+1):
            if may(src,'reports',t) or any(p[0]==src and p[1]<=t<=p[2] and p[3] not in(0,who) for p in pol): extra=True # an unseen report, active
    options=[]
    for x in see:
        if x[1] in sources and a<=x[2]<=min(b,day):
            states=set(); mine=sorted((y[1],y[3]) for y in seen if y[0]==x[0]); states.add(mine[-1][1] if mine else 1)
            for d in range(x[2],at+1):
                if may(x[1],'reversals',d) and not any(y[0]==d for y in mine):
                    for v in(0,1): states.add(sorted(mine+[(d,v)])[-1][1])
            options.append(states)
    worlds={any(w) or e for w in itertools.product(*options) for e in({False,True} if extra else {False})}; return 'unknown' if len(worlds)==2 else 'present' if True in worlds else 'absent'
def silence(count,start=0):
    n=bad=leak=0; C=collections.Counter(); simple=collections.Counter()
    for seed in range(start,start+count):
        r=random.Random(seed); h=history(r); L=Log(*h); other=[x for x in h[0] if x[4]==0]; keep={x[0] for x in other}; hidden=[(90+i,r.choice([p[0] for p in h[3]]),r.randint(0,6),r.randint(0,8),1) for i in range(2)] if h[3] else []; H=Log(other+hidden,[x for x in h[1] if x[0] in keep],h[2],h[3])
        for day in range(0,9):
            for who in(1,2):
                at=r.randint(0,day); a=r.randint(0,at); b=r.randint(a,8); src=r.choice([['a'],['b'],['a','b']]); g,why=L.any(src,a,b,day,who,at); w=replay(h,src,a,b,day,who,at); b=min(b,at); n+=1; bad+=g!=w; C[w]+=1
                if g!=w and bad<4: print(seed,day,who,src,a,b,g,w,h)
                if who==2: leak+=L.any(src,a,b,day,2,at)!=H.any(src,a,b,day,2,at) # swap everything hidden from observer 2
                seen=[x for x in h[0] if L.sees(x,day,who) and x[1] in src and a<=x[2]<=min(b,day)]; on=[max([y for y in L.rev.get(x[0],()) if y[1]<=day and y[0]<=at],default=(0,0,1))[2] for x in seen]; quiet='present' if any(on) else 'absent'; simple['gaps as no: wrong']+=quiet!=w; simple['refusing at any gap: withheld needlessly']+=w!='unknown' and bool(why or g=='present' and any(L.gaps(s,k,a,min(b,day),day,who) for s in src for k in('reports','reversals') if a<=min(b,day)))
    return dict(questions=n,wrong=bad,changed_by_hidden_records=leak,answers=dict(C),simpler=dict(simple))
# ---- kinds of conclusion ----
def model(r):
    U=[f'u{i}' for i in range(4)]; names=list(U); R={}
    for i in range(4):
        x=lambda:(lambda y:y if r.random()<.7 else ['not',y])(r.choice(names)); R[f'r{i}']=r.choice([lambda:['or',x(),x()],lambda:['and',x(),x()],lambda:['=',x(),x()],lambda:['if',x(),x(),x()],lambda:['<=',2,['count',x(),x(),x()]]])(); names.append(f'r{i}')
    return U,R
def worlds(U,R):
    from oracle import value
    for b in itertools.product((False,True),repeat=len(U)):
        v=dict(zip(U,b))
        for n,e in R.items(): v[n]=bool(value(e,v))
        yield v
def kinds(count,start=0):
    n=bad=0; C=collections.Counter(); N=collections.Counter(); sets=badsets=0
    for seed in range(start,start+count):
        r=random.Random(seed); U,R=model(r); W=list(worlds(U,R)); keep=r.sample(U+list(R),r.randint(2,5)); arrived=keep[:r.randint(1,len(keep))]; w=r.choice(W); ev={'e '+k:dict(says=(k if k in U else k+'@0') if w[k] else ['not',k if k in U else k+'@0']) for k in arrived}
        if r.random()<.1: k=arrived[0]; x=k if k in U else k+'@0'; ev['odd']=dict(says=['not',x] if w[k] else x)
        belief=r.random()<.3
        if belief: ev['belief']=dict(says=['<=',['count',*U],max(1,sum(w[u] for u in U))])
        m=dict(steps=0,unknowns={u:'bool' for u in U},rules=R,evidence=ev); S=Uncertain(m,keep,['belief'] if belief else []); ok=lambda v:(not belief or sum(v[u] for u in U)<=max(1,sum(w[u] for u in U))); fit=[] if 'odd' in ev else [v for v in W if ok(v) and all(v[k]==w[k] for k in arrived)]
        for g in r.sample(U+list(R),3):
            what=g if g in U else g+'@0'; got=S.status(what,ev); vals={v[g] for v in fit}
            def settle(seen):
                out=set()
                for v in fit: out.add(len({x[g] for x in W if ok(x) and all(x[k]==v[k] for k in seen)})==1)
                return out
            want='contradicted' if not fit else 'established true' if vals=={True} else 'established false' if vals=={False} else {frozenset([True]):'waiting: the records will settle it',frozenset([False]):'indeterminate: no record we keep could settle it'}.get(frozenset(settle(keep)),'waiting: the records might settle it'); n+=1; bad+=got!=want; C[want]+=1
            if got!=want and bad<4: print(seed,g,got,want)
            if fit: # three-valued logic, worked forward from what arrived
                v={k:w[k] for k in arrived}
                for k,e in R.items():
                    x=nulls(e,v)
                    if k not in v and x is not None: v[k]=x
                z=v.get(g)
                if len(vals)==1: N['could be given']+=1; N['withheld']+=z is None; N['wrong']+=z is not None and z not in vals
                else: N['wrong']+=z is not None
            if want.startswith('waiting'):
                gaps=[k for k in keep if k not in arrived]; A=S.what_would_settle(what,ev,arrived); sure=[set(c) for k in range(1,4) for c in itertools.combinations(gaps,k) if settle([*arrived,*c])=={True}]; sure=[c for c in sure if not any(x<c for x in sure)]; sets+=1; badsets+={frozenset(c) for c in A['sure']}!={frozenset(c) for c in sure}
    return dict(conclusions=n,wrong=bad,kinds=dict(C)),dict(N),dict(questions=sets,wrong=badsets)
if __name__=='__main__':
    k=int(sys.argv[1]); z=int(sys.argv[2]) if sys.argv[2:] else 0; a=silence(k*10,z); print('U1, U2',json.dumps(a)); b,c,d=kinds(k,z); print('U3',json.dumps(b)); print('U4',json.dumps(c)); print('U5',json.dumps(d)); sys.exit(bool(a['wrong']+a['changed_by_hidden_records']+b['wrong']+d['wrong']))
