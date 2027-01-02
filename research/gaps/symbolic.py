from gaps import plan
import z3 as z
import functools,subprocess,sys,time

def solve(kind,n):
    start=time.monotonic()
    width=n+2 if kind=='sparse' else n
    left=[z.Bool('x%d'%i) for i in range(width)]
    right=[z.Bool('y%d'%i) for i in range(width)]
    def target(v):
        return v[-1]==v[-2] if kind=='sparse' else functools.reduce(z.Xor,v)
    s=z.Solver()
    s.add(target(left)!=target(right))
    equal=[x==y for x,y in zip(left,right)]
    def witness(indices):
        result=s.check(*(equal[i] for i in indices))
        if result==z.unsat:
            return None
        if result!=z.sat:
            raise RuntimeError('incomplete')
        m=s.model()
        read=lambda v:[z.is_true(m.eval(x,model_completion=True)) for x in v]
        x,y=read(left),read(right)
        assert all(x[i]==y[i] for i in indices)
        return 0,1,x,y
    r=plan(witness,[1]*width,width)
    assert sorted(r['checks'])==(list(range(n,width)) if kind=='sparse' else list(range(n)))
    print(kind,n,'cost',r['cost'],'calls',r['calls'],'seconds',round(time.monotonic()-start,5))

if len(sys.argv)>1:
    solve(sys.argv[1],int(sys.argv[2]))
else:
    print('Z3',z.get_version_string(),flush=True)
    for kind,sizes in [('sparse',[10,100,1000]),('parity',[6,10,14])]:
        for n in sizes:
            try:
                subprocess.run([sys.executable,__file__,kind,str(n)],check=True,timeout=5)
            except subprocess.TimeoutExpired:
                print(kind,n,'incomplete (5s)',flush=True)
