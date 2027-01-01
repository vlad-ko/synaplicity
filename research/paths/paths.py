"""Finite, trusted-host research fixture. Opaque references are local to a session."""
import itertools as it
import json
import time
from collections import deque


def encode(x):
    return json.dumps(x,separators=(',',':'),sort_keys=True).encode()


def verdict(worlds,target):
    if not worlds:
        return 'conflict'
    if not worlds & target:
        return 'refuted'
    return 'established' if worlds & target == worlds else 'open'


def classify(worlds,target,checks):
    groups=[worlds]
    for check in checks:
        groups=[cell for g in groups for cell in (g & check,g & ~check) if cell]
    resolves=[verdict(g,target)!='open' for g in groups]
    return 'all' if all(resolves) else 'some' if any(resolves) else 'none'


def oracle(target,checks):
    groups={}
    for i in range(4):
        answer=tuple((m>>i)&1 for m in checks)
        groups.setdefault(answer,set()).add((target>>i)&1)
    sizes={len(g) for g in groups.values()}
    return {frozenset([1]):'all',frozenset([2]):'none',frozenset([1,2]):'some'}[frozenset(sizes)]


class Session:
    def __init__(self,edges,observations,candidates,target=12,worlds=15):
        self.edges,self.observations,self.candidates=edges,observations,candidates
        self.target,self.worlds=target,worlds
        self.queue=deque([0])
        self.parent={0:None}
        self.found=[]
        self.paths={}
        self.reads=0
        self.scope=('r1','reader')
        self.allowed=True
        self.cursor='c0'
        self.steps=0

    def read(self,scope,cursor,budget=64):
        if not self.allowed or scope!=self.scope or not cursor or cursor!=self.cursor:
            return {'error':'unavailable'}
        self.steps+=1
        proof=None
        for _ in range(budget):
            if not self.queue:
                break
            node=self.queue.popleft()
            self.reads+=1
            if node in self.observations:
                self.worlds &= self.observations[node]
                if verdict(self.worlds,self.target)!='open':
                    proof=node
                    break
            if node in self.candidates:
                self.found.append(node)
            for child in self.edges.get(node,[]):
                if child not in self.parent:
                    self.parent[child]=node
                    self.queue.append(child)
        out=dict(revision=scope[0],verdict=verdict(self.worlds,self.target),
                 method='finite-filter',search='complete')
        self.cursor=None
        if proof is not None:
            self.paths['trace']=[proof]
            out.update(search='settled',trace='trace')
        elif self.queue:
            self.cursor=f'c{self.steps}'
            out.update(search='partial',resume=self.cursor)
        else:
            ranked=[]
            for width in [1,2]:
                for nodes in it.combinations(self.found,width):
                    labels,masks,costs=zip(*(self.candidates[n] for n in nodes))
                    kind=classify(self.worlds,self.target,masks)
                    if kind!='none':
                        ranked.append((kind,sum(costs),width,labels,nodes))
            out.update(maxChecks=2,suggestions=[])
            for i,(kind,cost,_,labels,nodes) in enumerate(sorted(ranked)[:2]):
                ref=f'p{i}'
                self.paths[ref]=nodes
                out['suggestions'].append(dict(checks=labels,settles=kind,cost=cost,ref=ref))
        return out

    def expand(self,scope,ref):
        if not self.allowed or scope!=self.scope or ref not in self.paths:
            return {'error':'unavailable'}
        # Only endpoints cross this interface. Parent chains stay at the host.
        return [self.candidates[n][0] if n in self.candidates else n for n in self.paths[ref]]


def fixture(depth,mode,hidden=False):
    edges={i:[i+1] for i in range(depth)}
    edges[0]+=[-1]
    edges[-1]=[0]
    observed={}
    candidates={}
    target,worlds=12,15
    if mode=='record':
        observed[depth]=12
        edges[depth]=[depth+1]
        observed[depth+1]=8
    elif mode=='suggest':
        candidates[depth]=('delivery receipt',12,3)
        candidates[-1]=('server acceptance',8,1)
    elif mode=='pair':
        candidates[-1]=('clock offset',10,1)
        candidates[depth]=('relative time',6,2)
    elif mode=='triple':
        target,worlds=150,255
        candidates={0:('a',170,1),-1:('b',204,1),depth:('c',240,1)}
    elif mode=='missing':
        pass
    else:
        raise ValueError(mode)
    if hidden:
        edges[0].append(-2)
        observed[-2]=12
    # Trusted projection before traversal. Hidden work must not affect the cursor.
    visible={n:[c for c in children if c!=-2] for n,children in edges.items() if n!=-2}
    return Session(visible,{n:m for n,m in observed.items() if n!=-2},candidates,target,worlds)


def walk(s):
    out=[]
    start=time.perf_counter_ns()
    while s.cursor:
        msg=s.read(s.scope,s.cursor)
        assert msg.get('search')!='partial' or msg['verdict']=='open'
        out.append(encode(msg))
        assert len(out[-1])<1024
    elapsed=(time.perf_counter_ns()-start)/1e6
    assert s.reads==len(s.parent)-len(s.queue)
    return out,elapsed


def run():
    grid=0
    for t,a,b in it.product(range(1,15),range(16),range(16)):
        assert classify(15,t,[a,b])==oracle(t,[a,b])
        grid+=1
    print(json.dumps(dict(grid=grid)))
    for depth in (1,10,100,1000,10000):
        for mode in ('record','suggest','pair','triple','missing'):
            s=fixture(depth,mode)
            messages,ms=walk(s)
            last=json.loads(messages[-1])
            assert messages==walk(fixture(depth,mode,True))[0]
            if mode=='record':
                assert last['verdict']==verdict(12 & 8,12)=='established'
                assert s.expand(s.scope,last['trace'])==[depth]
            else:
                suggestions=last['suggestions']
                assert last['verdict']=='open'
                if mode in ('missing','triple'):
                    assert not suggestions
                    if mode=='triple':
                        assert classify(255,150,[170,204,240])=='all'
                else:
                    first=suggestions[0]
                    assert first['settles']=='all'
                    assert len(first['checks'])==(2 if mode=='pair' else 1)
                    for item in suggestions:
                        masks=[s.candidates[n][1] for n in s.paths[item['ref']]]
                        assert oracle(s.target,masks)==item['settles']
                    if mode=='pair':
                        assert all(oracle(12,[m])=='none' for m in (10,6))
                    assert s.expand(s.scope,first['ref'])==first['checks']
                    s.allowed=False
                    assert s.expand(s.scope,first['ref'])=={'error':'unavailable'}
            print(json.dumps(dict(depth=depth,mode=mode,nodes=s.reads,parents=len(s.parent),
                                  pages=len(messages),max_bytes=max(map(len,messages)),
                                  total_bytes=sum(map(len,messages)),ms=round(ms,4),last=last)))
    s=fixture(1000,'suggest')
    token=s.read(s.scope,s.cursor)['resume']
    for scope in [('r2','reader'),('r1','other')]:
        assert s.read(scope,token)=={'error':'unavailable'}
    s.allowed=False
    assert s.read(s.scope,token)=={'error':'unavailable'}
    print(json.dumps(dict(continuations_rejected=3)))


if __name__=='__main__':
    run()
