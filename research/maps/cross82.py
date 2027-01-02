"""Exploratory adapter. Run beside follow.py with #82 research/relations on PYTHONPATH."""
from follow import sample, SEEDS, payload
from run import exhaustive, graph, json, Counter
from relate import Question, Rules

def sides(row):
    a,b,lo,hi=row
    return [(a,b,hi),(b,a,-lo)]

counts=Counter()
def query(rows,q):
    engine=Question(Rules([(sides(r),[],[],None) for r in rows]))
    result=engine.ask_parts(sides(q),None)
    counts.update(engine.used)
    counts[result]+=1
    return {'must':'yes','ruled out':'no','open':'open','contradiction':'conflict'}[result]

for name,rows,maps,q,*_ in json.load(open('cases.json')):
    assert payload(rows,maps,q,query)==payload(rows,maps,q,graph),name
print('6 fixtures, 18 views',counts)
counts.clear()
for seed in SEEDS:
    for args in sample(seed):
        assert payload(*args,fn=query)==payload(*args,fn=exhaustive),args
print('300 fixtures, 1200 views',counts)

# A downstream consumer makes a fresh claim if a renewal holds.
engine=Question(Rules([
    (['renews'],['eligible'],['notice'],'default'),
    (['eligible'],[],[],None),
    (['notice'],[],[],'receipt'),
    (['renews'],[],[],'signed'),
    (['billable'],['renews'],[],None)]))
for stage,switches in [('incomplete',[]),('complete',[]),('late notice',['receipt']),
                       ('withdraw notice, coverage lost',[]),('independent support',['signed'])]:
    on=['default']+switches
    current=engine.ask('billable',on)
    # Only a toy guard for a single missing binary observation. No transport layer.
    versions={current}
    if stage not in ('complete','late notice'):
        versions.add(engine.ask('billable',on+['receipt']))
    print(stage,current,sorted(versions))
    assert current==('open' if stage=='late notice' else 'must')
    assert len(versions)==(2 if stage in ('incomplete','withdraw notice, coverage lost') else 1)

# Replay a cached verdict versus a replacement at each ordered revision.
# A peer accepts an unqualified must as a durable fact in the first policy.
peer=Question(Rules([(['renews'],[],[],'copy'),(['billable'],['renews'],[],None)]))
saved=False
for rev,(closed,notice,signed) in enumerate([
        (False,False,False),(True,False,False),(False,True,False),
        (False,False,False),(False,False,True)],1):
    on=['default']+['receipt']*notice+['signed']*signed
    possible={engine.ask('renews',on)}
    if not closed and not notice:
        possible.add(engine.ask('renews',on+['receipt']))
    guaranteed=possible=={'must'}
    saved=saved or engine.ask('renews',on)=='must'
    def consume(enabled):
        return peer.ask('billable',['copy'] if enabled else [])
    assert guaranteed==(signed or (closed and not notice))
    assert consume(guaranteed)==('must' if guaranteed else 'open')
    print('revision',rev,'sticky',consume(saved),'replacement',consume(guaranteed))
