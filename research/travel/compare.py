"""After both were frozen: Codex's #74 grid, sent through this format. 15 sets of possible inputs, 16 x 16 claims, and/or."""
import itertools,json
from result import make,combine,ask
n=bad=counts=0; grid=list(itertools.product((False,True),repeat=2))
for f in range(1,16):
    fit=[w for i,w in enumerate(grid) if f>>i&1]
    for a,b in itertools.product(range(16),repeat=2):
        A,B=[json.loads(json.dumps(make([c,'x','y'],[(bool(t>>(2*x+y)&1),x,y) for x,y in fit],{'x':'x','y':'y'},'shop',1,[f],'on call',count=[1]*len(fit)))) for c,t in(('a',a),('b',b))]
        J=combine(A,B); counts+=J['count'] is not None
        for op in(all,any):
            d={bool(op((a>>(2*x+y)&1,b>>(2*x+y)&1))) for x,y in fit}; want='open' if len(d)==2 else 'must' if True in d else 'ruled out'; n+=1; bad+=ask(J,lambda w:op((w['a'],w['b'])))!=want
print(json.dumps(dict(compared=n,different=bad,counts_it_could_give=counts)))
