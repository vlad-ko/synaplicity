"""Independent answers for verify.mjs. Reads individual readings and the event list on stdin. Recomputes every service at every revision from
single readings. Shares no code with the JavaScript and keeps no running totals."""
import sys,json
import numpy as np
d=json.load(sys.stdin); N=d['services']; R=[tuple(x) for x in d['readings']]  # service, bucket, build, ms, arrived
svc,buc,bld,ms,arr=[np.array(c) for c in zip(*R)]; live={}; out=[]
def answers(v):
    gone=np.zeros(len(svc),bool)
    for f in live.values():
        m=(buc>=f['b0'])&(buc<=f['b1'])&(bld>=f['lo'])&(bld<f['hi'])
        if f.get('tenant') is not None: m&=svc//100==f['tenant']
        if f.get('reach')=='seen': m&=arr<=f['known']
        gone|=m
    res=[]
    for s in range(N):
        mask=1024 if (s//100+s%100)%4==0 else 0
        for b in range(10):
            x=ms[(svc==s)&(buc==b)&(arr<=v)&~gone]
            if len(x) and np.count_nonzero(x>=500)*10>=len(x): mask|=1<<b
        res.append(mask)
    return res
out.append(answers(0))
for v,e in enumerate(d['events'],1):
    if e['what']=='add': live[e['id']]=dict(e,known=v)
    elif e['what']=='drop': del live[e['id']]
    out.append(answers(v))
print(json.dumps(out))
