"""Single trusted test harness. Admin and consumer calls share a pipe for testing only."""
import base64
import json
import random
import resource
import secrets
import statistics
import subprocess
import sys
import time
from grid import allocations

SCOPE = dict(dataset='demo', revision=1, model='v1', observer='oncall',
             window='day1', known=1, weights='uniform', basis='ordered-slots-v1')


def encode(x):
    return json.dumps(x,separators=(',',':')).encode()+b'\n'


def packet(scope, value, n, weights, ref=None):
    mass = (value.bit_count() if weights is None else
            sum(w for i,w in enumerate(weights) if value >> i & 1))
    # Feasibility here includes zero-mass worlds. Never infer the verdict from mass.
    verdict = 'open' if 0 < value.bit_count() < n else ('true' if value else 'false')
    out = dict(scope=scope,method='exact-count' if weights is None else 'weighted-sum',
               numerator=mass,denominator=n if weights is None else sum(weights),verdict=verdict)
    if ref is None:
        out['bits']=base64.b64encode(value.to_bytes((n+7)//8,'little')).decode()
    else:
        out['ref']=ref
    return out


def apply(op,x,y):
    if op=='and':
        return x & y
    if op=='or':
        return x | y
    raise ValueError(op)


def serve():
    table={}
    denied=set()
    def save(value,roots):
        token=secrets.token_hex(16)
        p=packet(scope,value,n,weights,token)
        table[token]=(p,value,roots)
        return p

    for line in sys.stdin.buffer:
        q=json.loads(line)
        cmd=q[0]
        answer=None
        if cmd=='install':
            scope,n,weights,values=q[1:]
            table.clear()
            denied.clear()
            answer=[save(int.from_bytes(base64.b64decode(v),'little'),{i})
                    for i,v in enumerate(values)]
        elif cmd=='deny':
            denied.add(q[1])
        elif cmd=='expire':
            table.clear()
        elif cmd=='rss':
            answer=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        elif cmd=='combine':
            op,left,right=q[1:]
            answer={'status':'unavailable'}
            x,y=(table.get(t.get('ref')) for t in (left,right))
            if (x and y and left==x[0] and right==y[0] and
                not denied.intersection(x[2]|y[2])):
                answer=save(apply(op,x[1],y[1]),x[2]|y[2])
        elif cmd=='trim':
            # Cleanup per trial. Retain only the three original inputs.
            for k in list(table)[3:]:
                del table[k]
        else:
            raise ValueError(cmd)
        sys.stdout.buffer.write(encode(answer))
        sys.stdout.buffer.flush()


def ask(*args):
    global sent,received
    body=encode(args)
    child.stdin.write(body)
    child.stdin.flush()
    reply=child.stdout.readline()
    sent+=len(body)
    received+=len(reply)
    return json.loads(reply)


def install(scope,n,weights,values):
    raw=[base64.b64encode(x.to_bytes((n+7)//8,'little')).decode() for x in values]
    return ask('install',scope,n,weights,raw)


def remote(op,x,y):
    return ask('combine',op,x,y)


def inline(op,x,y):
    assert x['scope']==y['scope']
    a,b=[int.from_bytes(base64.b64decode(p['bits']),'little') for p in (x,y)]
    return json.loads(encode(packet(x['scope'],apply(op,a,b),x['denominator'],None)))


def check():
    values=[240,204,170]
    count=0
    for i,w in enumerate(allocations()):
        scope=dict(SCOPE,weights='mass-'+str(i))
        a,b,c=install(scope,8,w,values)
        # One intermediate answer is sent back to the service as an input.
        mid=remote('and',a,b)
        joint=remote('and',mid,c)
        assert mid['numerator']==w[6]+w[7] and mid['denominator']==10
        assert (joint['numerator'],joint['denominator'],joint['verdict'])==(w[7],10,'open')
        # The same evidence comes back along a second path.
        again=remote('or',mid,a)
        assert again['numerator']==sum(w[4:]) and again['verdict']=='open'
        count+=1
    unavailable={'status':'unavailable'}
    for k in SCOPE:
        changed=dict(a,scope={**a['scope'],k:'other'})
        assert remote('and',changed,b)==unavailable
    for bad in [{},dict(a,ref='unknown'),dict(a,numerator=999)]:
        assert remote('and',bad,b)==unavailable
    ask('deny',0)
    assert remote('and',mid,c)==unavailable and remote('or',again,b)==unavailable
    assert remote('or',b,c)['verdict']=='open'
    ask('expire')
    assert remote('and',b,c)==unavailable
    newer=install(dict(SCOPE,revision=2),8,None,values)
    assert remote('and',b,newer[0])==unavailable
    assert remote('and',*newer[:2])['numerator']==2
    print(json.dumps(dict(histories=count,negative_checks=len(SCOPE)+7,positive_controls=2)))


def measure(n):
    global sent,received
    start=time.perf_counter_ns()
    rng=random.Random(n)
    values=[rng.getrandbits(n) for _ in range(3)]
    t=time.perf_counter_ns()
    full=[packet(SCOPE,v,n,None) for v in values]
    u=time.perf_counter_ns()
    handles=install(SCOPE,n,None,values)
    ready=time.perf_counter_ns()
    result=dict(worlds=n,generate_us=(t-start)/1000,pack_us=(u-t)/1000,
                install_us=(ready-u)/1000)
    expected=(values[0]&values[1])&values[2]
    for method,items in [(inline,full),(remote,handles)]:
        samples=[]
        for trial in range(31):
            sent=received=0
            start=time.perf_counter_ns()
            raw=encode(items)
            a,b,c=json.loads(raw)
            mid=method('and',a,b)
            out=method('and',mid,c)
            samples.append((time.perf_counter_ns()-start)/1000)
            assert out['numerator']==expected.bit_count() and out['denominator']==n
            assert out['verdict']==('false' if not expected else
                                     'true' if expected.bit_count()==n else 'open')
            data=dict(inputs=len(raw),requests=sent,responses=received,
                      inline_outputs=sum(len(encode(m)) for m in (mid,out)) if method==inline else 0)
            if method==remote:
                ask('trim')
        result[method.__name__]=dict(**data,median_us=statistics.median(samples),
                                      p95_us=sorted(samples)[29],samples_us=samples)
    result['resolver_peak_kib']=ask('rss')
    print(json.dumps(result))


if __name__=='__main__':
    if sys.argv[1]=='serve':
        serve()
    else:
        child=subprocess.Popen([sys.executable,__file__,'serve'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        sent=received=0
        try:
            ask('rss')
            if sys.argv[1]=='check':
                check()
            elif sys.argv[1]=='bench':
                for n in (16,1024,65536,1048576):
                    measure(n)
        finally:
            child.stdin.close()
            assert child.wait()==0
