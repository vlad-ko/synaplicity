"""Z1 and Z2 again with the repaired engine. python3 inputs2.py results/inputs-loaded.jsonl"""
import json,random,statistics as st,sys,time
from loaded import Loaded
from world import company,incident,plain
from attempt import attempt
def go(n,seed):
    m=company(n); t=time.perf_counter(); L=Loaded(m); load=time.perf_counter()-t; out=[]
    for seen in(20,200,2000):
        T,v,root=incident(m,seed,seen); t=time.perf_counter()
        for i,e in m['evidence'].items(): L.add(i,e['says'])
        add=time.perf_counter()-t; ev=list(m['evidence']); r=random.Random(seed); ms=[]; A={}; bad=0; replayed=0
        # services near the trouble, causes, bystanders, and what would happen if one were repaired
        asks=[dict(ask=f'broken{root}',evidence=ev)]+[dict(ask=f'broken{x}',evidence=ev) for x in r.sample(range(n),19)]+[dict(ask=f'down{x}@0',evidence=ev,change={'from':0,'set':{f'broken{root}':False}}) for x in r.sample(range(n),20)]
        fixed=plain(m,{**T,f'broken{root}':False})
        for q in asks:
            t=time.perf_counter(); a=L.ask(q); ms.append(1000*(time.perf_counter()-t)); A[a]=A.get(a,0)+1; true=fixed[q['ask'][:-2]] if 'change' in q else T[q['ask']]; bad+=a=='must' and not true or a=='ruled out' and true or a=='contradiction'
            W={u:False for u in T}; W.update({L.g.tab[i]:L.sat.holds(L.sat.var[i],L.world) for i in L.g.leaves if i in L.sat.var}); w=plain(m,W); replayed+=all(w[f'down{int(i[3:])}']==v[f'down{int(i[3:])}'] for i in ev)
        ms.sort(); out.append(dict(n=n,seed=seed,seen=len(ev),load_s=round(load,2),add_evidence_ms=round(1000*add,1),median_ms=round(st.median(ms),2),p95_ms=round(ms[-3],1),slowest_ms=round(ms[-1],1),answers=A,wrong=bad,worlds_replayed=f'{replayed} of {len(asks)}'))
    return out
if __name__=='__main__':
    with open(sys.argv[1],'w') as f:
        for n in(100,1000,10_000,100_000):
            for seed in(1,2,3):
                r=attempt(go,n,seed,seconds=170,memory=6<<30)
                for x in r['verdict'] or [dict(n=n,seed=seed,error=r['error'])]: x['mib']=r['rss_mib']; f.write(json.dumps(x)+'\n'); f.flush(); print(x,flush=True)
