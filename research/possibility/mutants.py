"""Does the checker notice wrong engines? Each mutant breaks one rule of the spec."""
import random,logging; logging.disable(30)
import engine, test_all; from engine import Engine,Resolver
src=open('engine.py').read()
M={'ignore the fork point':("b,top=parent[0],min(top,parent[1])","b,top=parent[0],top"),'ignore known time':("(v['known'] is not None and r['known']>v['known'])","False"),
 'restoration does not work':("            if r['id'] in gone: continue\n            if r['kind']=='withdraw': gone.add(r['target'])","            if r['kind']=='withdraw': gone.add(r['target'])\n            if r['id'] in gone: continue"),
 'any input is enough':("if x[0]=='=': t&=S[x[1:]]","if x[0]=='=': t|=S[x[1:]]"),'version 0.1 ordering bug':("""        for group,cyclic in plan(rules): # least fixed point, so a cycle never supports itself
            mine=[r for r in rules if r['for'] in group]""","""        for one in rules:
            group,cyclic,mine=[one['for']],False,[one]"""),'contradiction called necessary':("'contradiction' if W==f else ",""),'aside ignored':(" or r['id'] in aside","")}
for name,(a,b) in M.items():
    assert a in src,name; ns={'__name__':'mutant'}; exec(compile(src.replace(a,b),'mutant','exec'),ns); test_all.Engine=ns['Engine']; rg=random.Random(5); caught=None
    for i in range(400):
        c=test_all.rand(rg,4)
        L=len(c['log']); br=list(c['branches']); vs=[test_all.V(rg.choice(br),rg.choice([None,rg.randint(1,L)]),rg.choice([None,rg.randint(0,8)]),rg.sample([r['id'] for r in c['log']],rg.randint(0,2))) for _ in range(3)]
        try: test_all.same(c,vs,True,{})
        except AssertionError: caught=i+1; break
    print(f'{name}: '+(f'caught on case {caught}' if caught else 'NOT CAUGHT'))
