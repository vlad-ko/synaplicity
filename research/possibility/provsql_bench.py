"""ProvSQL baseline. The formula is stored as a ProvSQL circuit with every unknown at probability 1/2, so probability x 2^n is the world count."""
import subprocess,json,uuid,sys,logging; logging.disable(30); sys.setrecursionlimit(10**6)
from families import F; from case import load,V; from engine import Engine
def psql(q,t=60):
    p=subprocess.run(['su','postgres','-c','psql -h /tmp/pg -p 5544 -qAtX -v ON_ERROR_STOP=1 -f -'],input=q,capture_output=True,text=True,timeout=t+30); return p.stdout.strip(),p.stderr.strip()
def run(c,name):
    tok={u:str(uuid.uuid4()) for u in c['unknowns']}; one='gate_one()'; T=lambda l:'provenance_times(%s)'%','.join(l) if len(l)>1 else l[0]; P=lambda l:'provenance_plus(ARRAY[%s])'%','.join(l) if len(l)>1 else l[0]; N=lambda a:'provenance_monus(%s,%s)'%(one,a)
    def f(x):
        if isinstance(x,str): return "'%s'::uuid"%tok[x]
        op,a=x[0],[f(y) for y in x[1:]]
        if op=='not': return N(a[0])
        if op=='and': return T(a)
        if op=='or': return P(a)
        if op=='implies': return P([N(a[0]),a[1]])
        if op=='iff': return P([T(a),T([N(a[0]),N(a[1])])])
        if op=='xor':
            r=a[0]
            for y in a[1:]: r=P([T([r,N(y)]),T([N(r),y])])
            return r
        return P([T([y if i==j else N(y) for j,y in enumerate(a)]) for i in range(len(a))])
    E=Engine(c); recs=E.force(V(known=96) if name=='incident' else V()); q=["set search_path=public,provsql; set client_min_messages=error; create temp table ev(t uuid);"]
    q+=["select set_prob('%s',0.5);"%t for t in tok.values()]
    q+=["insert into ev values(%s);"%f(r['says']) for r in recs if r['kind']=='evidence']
    q+=["create temp table w as select provenance_times(variadic array_agg(t)) t from ev; \\timing on\nset statement_timeout='30s';\nselect '#'||probability_evaluate(t) from w;"]
    o,e=psql('\n'.join(q)); n=len(c['unknowns']); val=[l for l in o.split('\n') if l.startswith('#')]; ms=[l for l in o.split('\n') if l.startswith('Time')]
    truth=E.verdict(V(known=96) if name=='incident' else V(),c['conclusions'][0])['worlds'] if val else None
    r=dict(case=name,unknowns=n)
    if val:
        got=float(val[0][1:])*2.0**n; r.update(ms=float(ms[-1].split()[1]),agrees=abs(got-truth)<=1e-6*truth,worlds=truth)
    else: r.update(error=e[-160:])
    print(json.dumps(r),flush=True)
if __name__=='__main__':
    run(load('incident.json'),'incident')
    for fam,ns in dict(shared=[20,40,100,400],otel=[60,120],weak=[20,40,60],adversarial=[20,40],parity=[20,40]).items():
        for n in ns: run(F[fam](n,0),f'{fam}')
