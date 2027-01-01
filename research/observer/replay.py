"""Small exhaustive checker for the four frozen #60 fixtures only."""
import json
import operator
from itertools import product
from pathlib import Path
import sys

ops = {'=':operator.eq, '<':operator.lt, '<=':operator.le, '-':operator.sub,
       'not':operator.not_, 'max':max, 'min':min, 'if':lambda c,a,b:a if c else b,
       '+':lambda *xs:sum(xs), 'count':lambda *xs:sum(xs),
       'and':lambda *xs:all(xs), 'or':lambda *xs:any(xs)}


def value(expr, env, prior=None):
    if isinstance(expr, str):
        return env[expr]
    if not isinstance(expr, list):
        return expr
    op, *args = expr
    if op == 'word':
        return args[0]
    if op == 'was':
        return prior[args[0]]
    return ops[op](*(value(x, env, prior) for x in args))


def simulate(d, initial, action, param):
    variables = initial | param
    edits = action.get('set', {})
    for k in edits.keys() & initial.keys():
        assert action['from'] == 0
        variables[k] = value(edits[k], initial | param)
    prev = {k:value(v, variables) for k,v in d['start'].items()}
    # Derive initial quantities needed by the first transition.
    for key, expr in d['rules'].items():
        if key not in prev:
            prev[key] = value(expr, variables | prev, prev)
    trace = dict(variables) | {f'{k}@0':v for k,v in (variables | prev).items()}
    for t in range(1,d['steps']+1):
        now = dict(variables)
        for key, rule in d['rules'].items():
            expr = edits.get(key,rule) if t >= action.get('from',0) else rule
            now[key] = value(expr,now,prev)
        trace.update({f'{k}@{t}':v for k,v in now.items()})
        prev = now
    return trace


def solve(d,q,public=False):
    bounds = d['unknowns']
    choices = [(False,True) if r=='bool' else range(r[0],r[1]+1) for r in bounds.values()]
    facts = [d['evidence'][k] for k in q['evidence']]
    least = q.get('least')
    lo,hi = least['range'] if least else (0,0)
    for i in range(lo,hi+1):
        traces, eligible = [], []
        for row in product(*choices):
            initial = dict(zip(bounds,row))
            actual = simulate(d,initial,{},{})
            # A pinned amount can be private to the analyst or public to all.
            for amount in ([i] if public else range(lo,hi+1)):
                param = {least['name']:amount} if least else {}
                alt = simulate(d,initial,q.get('change',{}),param)
                traces.append(alt | {'~'+k:v for k,v in actual.items()})
                if amount == i and all(value(f['says'],actual) for f in facts
                                       if f.get('known',0)<=q.get('known',999)):
                    eligible.append(len(traces)-1)
        if not eligible:
            return 'contradiction', {}
        # An observer's information is determined by their own observation history.
        def ask(e,j):
            if isinstance(e,list) and e[0]=='knows':
                _,who,t,p = e
                def seen(x):
                    return tuple(x[f'{k}@{u}'] for u in range(t+1) for k in d['sees'][who])
                view = seen(traces[j])
                return all(ask(p,k) for k,x in enumerate(traces) if seen(x)==view)
            if isinstance(e,list) and e[0] in ops:
                return ops[e[0]](*(ask(a,j) for a in e[1:]))
            return value(e,traces[j])
        examples = {}
        for j in eligible:
            result = ask(q['ask'],j)
            examples.setdefault(str(result),{k:traces[j]['~'+k] for k in bounds})
        if least:
            if 'True' in examples and (least['mode']=='could' or 'False' not in examples):
                return i, examples
        else:
            return ('open' if len(examples)>1 else 'must' if 'True' in examples else 'ruled out'), examples
    return None,{}


def main():
    tests = {}
    for path in sorted(Path(sys.argv[1]).glob('*.json')):
        d = json.loads(path.read_text())
        for q in d['questions']:
            try:
                answer, _ = solve(d,q)
            except KeyError as exc:
                if exc.args != ('wind@1',):
                    raise
                answer='no rule'
            tests[q['id']] = (d,q,answer)
    assert len(tests)==58
    mismatches = [(k,a,q['expect']) for k,(_,q,a) in tests.items() if a!=q['expect']]
    print('Disagreements',mismatches)
    assert not mismatches
    for k,(d,q,a) in tests.items():
        if 'least' in q:
            public = solve(d,q,public=True)[0]
            if public != a:
                print('private vs public amount',k,a,public)

    # One proposed omitted factor per case. Keep all named evidence.
    candidates = [
        ('w4','shared','origins',['if','shared',1,'origins']),
        ('s4','background','queue',['+','queue',['if','background',2,0]]),
        ('c11','other-visit','coming',['or','other-visit','coming']),
        ('j2','blocked','swept',['and',['not','blocked'],'swept']),
    ]
    for k,cause,name,expr in candidates:
        d,q,a = tests[k]
        def substitute(x):
            if isinstance(x,list):
                return [substitute(v) for v in x]
            return d['rules'][name] if x==name else x
        model = d | {'unknowns':d['unknowns'] | {cause:'bool'},
                     'rules':d['rules'] | {name:substitute(expr)}}
        if k=='w4':
            # A separate display can still have a common upstream source.
            model['rules']['radar'] = ['if','shared','feed',d['rules']['radar']]
        result,examples = solve(model,q)
        print(k,a,'->',result,examples)
        assert a=='must' and result=='open'
        assert examples['False'][cause]
        evidence = model['evidence'] | {'checked':{'says':['not',cause],'known':10}}
        checked = q | {'id':k+'-checked','evidence':q['evidence']+['checked']}
        late = checked | {'id':k+'-early','known':9}
        # Preserve original evidence availability when testing the added check.
        model['evidence'] = evidence
        assert solve(model,checked)[0]=='must'
        assert solve(model,late)[0]=='open'
        if len(sys.argv)>2:
            folder = Path(sys.argv[2])
            folder.mkdir(exist_ok=True)
            model['questions'] = [q | {'expect':'open'},late | {'expect':'open'},checked]
            target = folder / (k+'.json')
            with target.open('x') as out:
                json.dump(model,out,indent=2)


if __name__=='__main__':
    main()
