"""Exploratory follow-up. Equal pairwise statistics with opposite decisions."""
import json
import subprocess
import sys
import relay as r

r.sent=r.received=0
r.child=subprocess.Popen([sys.executable,r.__file__,'serve'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
try:
    rows=[]
    for index,weights in enumerate([[1,0,0,1,0,1,1,0],[0,1,1,0,1,0,0,1]]):
        a,b,c=r.install(dict(r.SCOPE,weights='scenario'+str(index)),8,weights,[240,204,170])
        ab,ac,bc=(r.remote('and',x,y) for x,y in [(a,b),(a,c),(b,c)])
        saved=json.loads(r.encode([a,b,c,ab,ac,bc]))
        abc=r.remote('and',ab,c)
        r.ask('deny',0)
        assert r.remote('and',ab,c)=={'status':'unavailable'}
        # A revoked input remains readable in an old message held by the consumer.
        assert saved[0]['numerator']==2 and saved[3]['numerator']==1
        rows.append(dict(summary=[p['numerator'] for p in saved],
                         denominator=abc['denominator'],joint=abc['numerator'],
                         verdict=abc['verdict'],meets_one_eighth=8*abc['numerator']>=abc['denominator']))
    assert rows[0]['summary']==rows[1]['summary']==[2,2,2,1,1,1]
    assert [row['joint'] for row in rows]==[0,1]
    assert all(row['verdict']=='open' for row in rows)
    print(json.dumps(rows))
finally:
    r.child.stdin.close()
    assert r.child.wait()==0
