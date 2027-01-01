"""Exploratory follow-up. Keep the initial run intact."""
from paths import fixture, encode, oracle
import json


def answer(session,scope):
    # Keep progress messages at the host. Limit internal work to 200 pages.
    for _ in range(200):
        msg=session.read(scope,session.cursor)
        if msg.get('search')!='partial':
            break
    if msg.get('suggestions'):
        # Re-rank the fixture's whole candidate set. A partial check survives if it
        # resolves different outcomes. Drop pairs containing a decisive singleton.
        from itertools import combinations
        from paths import classify
        ranked=[]
        wins=set()
        for k in (1,2):
            for nodes in combinations(session.found,k):
                if wins.intersection(nodes):
                    continue
                labels,masks,costs=zip(*(session.candidates[i] for i in nodes))
                certainty=classify(session.worlds,session.target,masks)
                if certainty=='none':
                    continue
                if k==1 and certainty=='all':
                    wins.update(nodes)
                ranked.append((certainty,sum(costs),k,labels,nodes))
        session.paths.clear()
        msg['suggestions']=[]
        for i,(certainty,cost,_,labels,nodes) in enumerate(sorted(ranked)[:2]):
            ref=f'p{i}'
            session.paths[ref]=nodes
            msg['suggestions'].append(dict(checks=labels,settles=certainty,cost=cost,ref=ref))
    return msg


def explain(session,scope,ref):
    labels=session.expand(scope,ref)
    if isinstance(labels,dict):
        return labels
    endpoints=[]
    for label,node in zip(labels,session.paths[ref]):
        distance=0
        while session.parent[node] is not None:
            node=session.parent[node]
            distance+=1
        endpoints.append(dict(check=label,links=distance))
    return dict(revision=scope[0],endpoints=endpoints)


for depth in [1,10,100,1000,10000]:
    for mode in ['record','suggest','pair','triple','missing']:
        s=fixture(depth,mode)
        msg=answer(s,s.scope)
        assert len(encode(msg))<1024
        assert msg==answer(fixture(depth,mode,True),s.scope)
        detail=None
        if mode in ('pair','suggest'):
            options=msg['suggestions']
            assert [row['settles'] for row in options]==(['all','some'] if mode=='suggest' else ['all'])
            for row in options:
                assert oracle(12,[s.candidates[i][1] for i in s.paths[row['ref']]])==row['settles']
            detail=explain(s,s.scope,'p0')
            assert max(x['links'] for x in detail['endpoints'])==depth
            s.allowed=False
            assert explain(s,s.scope,'p0')=={'error':'unavailable'}
        print(json.dumps(dict(depth=depth,mode=mode,bytes=len(encode(msg)),response=msg,detail=detail)))
s=fixture(20000,'suggest')
assert answer(s,s.scope)['search']=='partial'
assert answer(s,s.scope)['suggestions'][0]['settles']=='all'
