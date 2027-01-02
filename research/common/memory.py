"""Memory addressed by reasons. Keep the worlds that showed an answer and the rules that forced it. Ask the next alternative for the differences first.

  none     the symbolic engine, from scratch each time
  slice    the strong ordinary control. Reuse an answer when every rule that could matter is the same
  reasons  worlds that showed something are run again under the new rules. A proof is reused when the rules it used are still there
python3 memory.py results/memory.jsonl"""
import json,random,sys,time
import z3
from kernel import Listed,Missing,Circular,combine,facts,need,refs,split
from symbolic import Symbolic
from grow import MAKE
def key(e): return json.dumps(e,sort_keys=True)
class Slice(Symbolic):
    def __init__(s,*a): super().__init__(*a); s.kept={}; s.free=0
    def answer(s,q):
        m=s.model; m.extra={}; ch=q.get('change'); told=facts(m,q); fs=[m.frame(None),m.frame(ch)] if ch else [m.frame(None)]
        cone=s.cone(fs,[q['ask']]+[x for _,x in told]); d=[dict(f) for f in fs]; d=d if len(d)==2 else d*2
        k=key([q['ask'],sorted(i for i,_ in told),[[n,t,d[0][n,t],d[1][n,t]] for n,t in sorted(cone)]])
        if k in s.kept: s.free+=1; return dict(answer=s.kept[k])
        a=super().answer(q)
        if a['answer']!='stopped': s.kept[k]=a['answer']
        return a
class Reasons(Symbolic):
    POOL=24; worlds_on=proofs_on=True
    def __init__(s,*a): super().__init__(*a); s.worlds=[]; s.proofs={}; s.free=s.half=0; s.say_=Listed(s.model)
    def run1(s,frame,cone,u):
        v={}
        for (n,t),e in frame:
            if (n,t) in cone: v[n,t]=s.say_.work(e,t,v,u)
        return v
    def holds(s,e,u,a,b):
        if isinstance(e,(bool,int)): return e
        if isinstance(e,str): old,n,t=split(e); v=a if old else b; return v[n,t or 0] if (n,t or 0) in v else u[n]
        if e[0]=='word': return e[1]
        return combine(e[0],[s.holds(x,u,a,b) for x in e[1:]])
    def answer(s,q):
        m=s.model; m.extra={}; ch=q.get('change'); told=facts(m,q); f0=m.frame(None); f1=m.frame(ch) if ch else f0; cone=s.cone([f0,f1],[q['ask']]+[x for _,x in told]); side={}; d0,d1=dict(f0),dict(f1)
        for i,u in enumerate(s.worlds[:s.POOL] if s.worlds_on else []): # run the worlds we already know under the new rules
            a=s.run1(f0,cone,u)
            if not all(s.holds(x,u,a,a) for _,x in told): continue
            b=s.run1(f1,cone,u) if ch else a; g=bool(s.holds(q['ask'],u,a,b))
            if g not in side: side[g]=True; s.worlds.insert(0,s.worlds.pop(i))
            if len(side)==2: break
        ids={i for i,_ in told}; moved=key(sorted((n,key(x)) for n,x in (ch or {}).get('set',{}).items() if n in m.unknowns)); place=(key(q['ask']),moved,ch.get('from',0) if ch and moved!='[]' else 0)
        for g in(True,False):
            if g in side: continue
            for ev,old,new in s.proofs.get(place+(g,),[]) if s.proofs_on else []:
                if ev<=ids and all(d0.get(k)==e for k,e in old) and all(d1.get(k)==e for k,e in new): side[g]=False; break
        if len(side)==2: s.free+=1
        else:
            s.half+=len(side); u={}; lim=[]
            for n,r in m.unknowns.items(): u[n],l=s.fresh(r,n); lim+=l
            na,nb=[],[]; a=s.run(f0,u,na,None,cone); b=s.run(f1,u,nb,None,cone) if ch else a; sol=z3.Solver(); sol.set('timeout',s.ms); sol.add(lim); tag={} # the two histories share nothing, so a proof never leans on them being equal
            for k,f in [((0,k[:2]),f) for k,f in na]+[((1,k[:2]),f) for k,f in nb]+[((2,i),s.truth(x,u,a,a,(f0,f0))) for i,x in told]: p=z3.Bool(f'use!{len(tag)}'); tag[p]=k; sol.add(z3.Implies(p,f))
            goal=s.truth(q['ask'],u,a,b,(f0,f1)); back={v:k for k,v in s.words.items()}
            for g in(True,False):
                if g in side: continue
                s.searches+=1; r=sol.check(list(tag)+[goal if g else z3.Not(goal)])
                if r==z3.unknown: return dict(answer='stopped')
                side[g]=r==z3.sat
                if side[g]: x=sol.model(); s.worlds.insert(0,{n:s.plain(x.eval(c,model_completion=True),back) for n,c in u.items()})
                else:
                    core=[tag[p] for p in sol.unsat_core() if p in tag]; old=[(k,d0[k]) for h,k in core if h==0]; new=[(k,d1[k]) for h,k in core if h==1]
                    if not ch: new=old
                    s.proofs.setdefault(place+(g,),[]).insert(0,(frozenset(k for h,k in core if h==2),old,new))
        return dict(answer='open' if side[True] and side[False] else 'must' if side[True] else 'ruled out' if side[False] else 'contradiction')
class OnlyWorlds(Reasons): proofs_on=False
class OnlyProofs(Reasons): worlds_on=False
SIZE=dict(warning=14,service=12,grappling=12)
def stream(name,kind,seed,count):
    """sibling: a few lasting questions, asked about many different alternatives. new: a different question, moment and alternative each time.
    hostile: each question also brings an observation that rules out nearly every world seen before. No question is repeated."""
    r=random.Random(f'{name}{kind}{seed}'); m=MAKE[name](SIZE[name])[0]; steps=m['steps']; rules=[n for n in m['rules']]; ev=list(m['evidence']); seen=set(); out=[]
    def value(n):
        e=m['rules'][n]; boolean=name=='warning' and n!='origins' or name=='service' and n.startswith('rolled') or n in('heavy','posted'); xs=list(m['unknowns'])
        if boolean: return r.choice([True,False,['not',e]]+[x for x in r.sample(xs,2) if m['unknowns'][x]=='bool'])
        return r.choice([r.randint(0,12),['+',e,r.randint(1,4)],['max',0,['-',e,r.randint(1,4)]]])
    def goal(): 
        if name=='warning': return r.choice([['<=','origins@0',r.randint(0,SIZE[name])],'threat',['not',f'screen{r.randrange(SIZE[name])}@0']])
        if name=='service': return ['<',r.randint(0,6),f'queue{r.randrange(4)}@{r.randint(steps//2,steps)}']
        return r.choice([['<=',r.randint(1,6),f'best@{r.randint(steps//2,steps)}'],f'posted@{r.randint(1,steps)}'])
    few=[goal() for _ in range(4)]; base=r.sample(ev,1)
    while len(out)<count:
        pick=r.sample(rules,r.choice([1,1,2])); q=dict(ask=r.choice(few) if kind=='sibling' else goal(),evidence=sorted(set(base+r.sample(ev,r.randint(0,1)))) if kind=='sibling' else sorted(r.sample(ev,r.randint(0,len(ev)))),change={'from':r.randint(0,steps) if steps else 0,'set':{}})
        for n in pick:
            e=value(n); q['change']['set'][n]=e
        if steps and q['change']['from']==0 and 'was' in str(q['change']['set']): q['change']['from']=1
        if kind=='hostile': i=f'seen{len(out)}'; u=m['unknowns']; m['evidence'][i]=dict(says=['and',*[n if r.random()<.5 else ['not',n] for n in r.sample([x for x in u if u[x]=='bool'],8)]]); q['evidence']=[i]
        if key(q) in seen: continue
        seen.add(key(q)); out.append(q)
    return m,out
def measure(name,kind,seed,count=200):
    m,qs=stream(name,kind,seed,count); row=dict(domain=name,kind=kind,seed=seed,questions=len(qs)); base=None
    for label,c in(('none',Symbolic),('slice',Slice),('only worlds',OnlyWorlds),('only proofs',OnlyProofs),('reasons',Reasons)):
        e=c(m); got=[]; t=time.perf_counter()
        for q in qs: got.append(e.answer(q)['answer'])
        row[label]=dict(seconds=round(time.perf_counter()-t,3),searches=e.searches,without_search=getattr(e,'free',0)); base=base or got; row[label]['wrong']=sum(a!=b for a,b in zip(got,base)); row['mix']={x:base.count(x) for x in set(base)}
        if label=='reasons': row[label].update(worlds=len(e.worlds),proofs=sum(map(len,e.proofs.values())))
    return row
def check(count):
    """Small random models, one memory per model, every answer compared with listing every world."""
    import vary; n=free=bad=0
    for seed in range(count):
        m,_=vary.model(seed); L,R,S=Listed(m),Reasons(m),Slice(m); r=random.Random(seed); _,qs=vary.model(seed); more=[]
        for q in [q for q in qs if 'knows' not in str(q['ask'])]:
            more.append(q)
            for _ in range(4): # siblings: the same question with other evidence, another moment or no change
                q2=json.loads(json.dumps(q)); q2['evidence']=r.sample(list(m.get('evidence',{})),r.randint(0,len(m.get('evidence',{})))); 
                if 'change' in q2 and r.random()<.6: q2['change']['from']=r.randint(1,max(1,m.get('steps',1)))
                elif r.random()<.5: q2.pop('change',None)
                more.append(q2)
        r.shuffle(more)
        for q in more:
            if 'least' in q or 'with' in q.get('change',{}): continue
            a=L.answer(q)['answer']
            for e in(R,S):
                try: b=e.answer(q)['answer']
                except Missing: b='no rule'
                except Circular: b='circular'
                bad+=a!=b; 
                if a!=b and bad<4: print(type(e).__name__,seed,a,b,q)
            n+=1
        free+=R.free
    print('bad' if bad else 'ok',n,'questions checked against every world,',free,'answered from memory without a search,',bad,'wrong'); return bad
if __name__=='__main__':
    if sys.argv[1]=='check': sys.exit(bool(check(int(sys.argv[2]))))
    seeds=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else [101,102,103]
    with open(sys.argv[1],'w') as f:
        for name in SIZE:
            for kind in('sibling','new','hostile'):
                for seed in seeds: r=measure(name,kind,seed); f.write(json.dumps(r)+'\n'); f.flush(); print(name,kind,seed,*(f"{k}: {r[k]}" for k in('none','slice','only worlds','only proofs','reasons')),r['mix'],flush=True)
