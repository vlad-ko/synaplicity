"""Independent finite model evaluator. Only the expression subset in #60."""
import json, sys, time, statistics, itertools, tracemalloc, platform
from pathlib import Path

OPS = {'+':sum,'count':sum,'-':lambda a:a[0]-a[1],'and':all,'or':any,
       'not':lambda a:not a[0], 'if':lambda a:a[1] if a[0] else a[2],
       '<':lambda a:a[0]<a[1],'<=':lambda a:a[0]<=a[1],
       '=':lambda a:a[0]==a[1],'min':min,'max':max}


class Missing(Exception):
    pass


def trajectory(d, initial, change):
    cells = {}
    def get(x,t):
        if isinstance(x,list):
            op,*args=x
            if op=='was':
                return get(args[0],t-1)
            if op=='word':
                return args[0]
            return OPS[op]([get(a,t) for a in args])
        if not isinstance(x,str):
            return x
        if (x,t) not in cells:
            if t<0:
                raise ValueError(x)
            if t>=change.get('from',0) and x in change.get('set',{}):
                v=get(change['set'][x],t)
            elif x in initial:
                v=initial[x]
            elif t==0 and x in d['start']:
                v=get(d['start'][x],t)
            elif x in d['rules']:
                v=get(d['rules'][x],t)
            else:
                raise Missing(x)
            cells[x,t]=v
        return cells[x,t]
    def read(key):
        name,_,t=key.partition('@')
        return get(name,int(t or 0))
    return read


def expression(e,read):
    if isinstance(e,list):
        if e[0]=='word':
            return e[1]
        return OPS[e[0]]([expression(x,read) for x in e[1:]])
    return read(e) if isinstance(e,str) else e


def compile_case(d,q,public=False):
    least=q.get('least',{})
    lo,hi=least.get('range',[0,0])
    bounds=[(False,True) if r=='bool' else range(r[0],r[1]+1) for r in d['unknowns'].values()]
    worlds=[]
    facts=[d['evidence'][f] for f in q['evidence']]
    for vals in itertools.product(*bounds):
        state=dict(zip(d['unknowns'],vals))
        actual=trajectory(d,state,{})
        fails=sum(1<<i for i,f in enumerate(facts)
                  if f.get('known',0)<=q.get('known',999) and not expression(f['says'],actual))
        for a in range(lo,hi+1):
            params={least['name']:a} if least else {}
            alt=trajectory(d,state|params,q.get('change',{}))
            worlds.append((actual,alt,a,fails))
    def column(e):
        if isinstance(e,list):
            if e[0]=='knows':
                _,person,t,sub=e
                truth=column(sub)
                keys=[(a if public else None,tuple(alt(f'{k}@{u}') for u in range(t+1)
                       for k in d['sees'][person])) for _,alt,a,_ in worlds]
                refuted={k for k,v in zip(keys,truth) if not v}
                return [k not in refuted for k in keys]
            if e[0]!='word':
                return [OPS[e[0]](args) for args in zip(*map(column,e[1:]))]
        return [expression(e,lambda k:act(k[1:]) if k.startswith('~') else alt(k))
                for act,alt,_,_ in worlds]
    truth=column(q['ask'])
    return [[(w[3],bool(v)) for w,v in zip(worlds,truth) if w[2]==a] for a in range(lo,hi+1)]


def index(rows,n):
    def mask(values):
        return sum(1<<i for i,v in enumerate(values) if v)
    return ((1<<len(rows))-1,mask(v for f,v in rows),
            [mask(not f&(1<<j) for f,v in rows) for j in range(n)])


def bits(idx,active):
    valid,yes,columns=idx
    while active:
        b=active & -active
        valid &= columns[b.bit_length()-1]
        active ^= b
    return bool(valid&yes),bool(valid&~yes)


def scan(rows,active):
    yes=no=False
    for fails,v in rows:
        if not fails&active:
            if v: yes=True
            else: no=True
            if yes and no: break
    return yes,no


def answer(q,idx,m):
    for i,group in enumerate(idx):
        yes,no=bits(group,m)
        if not yes and not no: return 'contradiction'
        if 'least' not in q:
            return ('open' if no else 'must') if yes else 'ruled out'
        if yes and (not no or q['least']['mode']=='could'):
            return q['least']['range'][0]+i
    return None


def timing(fn):
    start=time.perf_counter_ns()
    fn()
    return time.perf_counter_ns()-start


def run(root):
    import replay
    out={'python':platform.python_version(),'cases':{},'timings':{},'checks':0}
    for file in sorted(root.glob('*/*.json')):
        d=json.loads(file.read_text())
        jobs=[]
        for q in d['questions']:
            key=file.parent.name+'/'+q['id']
            n=len(q['evidence'])
            full=(1<<n)-1
            try:
                rows=compile_case(d,q)
            except Missing as err:
                assert q['expect']=='no rule' and str(err)=='wind'
                out['cases'][key]=['no rule']
                continue
            idx=[index(group,n) for group in rows]
            answers=[]
            for m in range(full+1):
                subset=[x for i,x in enumerate(q['evidence']) if m>>i&1]
                a=answer(q,idx,m)
                assert all(scan(r,m)==bits(b,m) for r,b in zip(rows,idx))
                ref=replay.solve(d,q|{'evidence':subset})[0]
                assert a==ref,(q['id'],subset,a,ref)
                answers.append(a)
                out['checks']+=1
            assert answers[-1]==q['expect'],q['id']
            record=[answers[-1]]
            if answers[-1]=='must':
                # Find a counter-world violating as few recorded observations as possible.
                candidates=[(f.bit_count(),f) for f,v in rows[0] if not v]
                if candidates:
                    cost,drop=min(candidates)
                    assert answers[full^drop]=='open'
                    assert all((full^m).bit_count()>=cost for m,v in enumerate(answers) if v=='open')
                    record.append([x for j,x in enumerate(q['evidence']) if drop>>j&1])
                else: record.append(None)
            if q['id']=='c15':
                pub=[index(r,n) for r in compile_case(d,q,True)]
                record.append({'public':answer(q,pub,full)})
                assert record==[2,{'public':1}]
            out['cases'][key]=record
            if 'least' not in q:
                jobs.extend((rows[0],idx[0],m) for m in range(full+1))
        if file.parent.name!='domains': continue
        def batch(fn,i):
            for _ in range(300):
                for job in jobs: fn(job[i],job[2])
        samples=[[],[]]
        for j in range(9):
            for i in [j%2,1-j%2]:
                samples[i].append(timing(lambda:batch((scan,bits)[i],i)))
        med=[statistics.median(s) for s in samples]
        out['timings'][file.stem]=dict(per_batch=len(jobs)*300,scan_ns=samples[0],
                                      bits_ns=samples[1],speedup=round(med[0]/med[1],3))
    assert len(out['cases'])==70
    return out


if __name__=='__main__':
    print(json.dumps(run(Path(sys.argv[1])),indent=2))
