"""The frozen runner. Reads one JSON object per line: {"model": ..., "question": ..., "group": null or a name, "part": "speed" or "check"}. Nothing else is read.
python3 run.py cases.jsonl results.jsonl [runs]      Every method, every case, in its own fresh process, interleaved. Groups are also run in order with kept state."""
import gc,json,os,platform,random,sys,time
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../common',here+'/../foundations-claude']
import z3
from attempt import attempt,SECONDS,MEMORY
import planner
from shared import Graph,Question,Missing,Circular,TooBig
from methods import by_list,by_sat,verdict,Sat
from kernel import least
from symbolic import Symbolic
from pieces import Situation
from memory import Reasons
def shape(f):
    def go(m,q):
        try: return verdict(*f(Question(Graph(),m,q,fix=not('pin' in q and 'knows' in str(q)))))
        except Missing: return 'no rule'
        except Circular: return 'circular'
    return go
def reasons(m,q,e=None):
    e=e or Reasons(m,60000); return (Symbolic(m,60000) if 'knows' in str(q) or 'with' in str(q.get('change')) else e).answer(q)['answer']
class Kept:
    """The planner for a stream. Parts are named by their content, so a changed model simply has different parts and nothing needs to be thrown away."""
    FULL=400_000
    def __init__(s): s.reset()
    def reset(s): s.g=Graph(); s.sat=Sat(s.g)
    def answer(s,m,q):
        if len(s.g.op)>s.FULL: s.reset()
        try: return verdict(*by_sat(Question(s.g,m,q,fix=False),s.sat))
        except Missing: return 'no rule'
        except Circular: return 'circular'
        except TooBig: return planner.answer(m,q)
def smallest(f):
    """Questions about the smallest change are asked one amount at a time, as in #60."""
    def go(m,q):
        if 'least' not in q: return f(m,q)
        class E: answer=staticmethod(lambda x:dict(answer=f(m,x)))
        return least(E,q)['answer']
    return go
METHODS=dict(planner=planner.answer,list=shape(lambda Q:by_list(Q,1<<24)),combine=lambda m,q:Situation(m).answer(q)['answer'],solve=shape(by_sat),old_solver=lambda m,q:Symbolic(m,60000).answer(q)['answer'],old_solver_with_memory=reasons)
METHODS={k:smallest(f) for k,f in METHODS.items()}
def why(m,q):
    if 'least' in q: return dict(way='repeated')
    log={}; planner.answer(m,q,log); return json.dumps(log)
def stream(kind,group):
    """A group in order. -> [(verdict, ms)]"""
    out=[]; k=Kept(); old={}
    for m,q in group:
        t=time.perf_counter()
        if kind=='planner kept': a=smallest(k.answer)(m,q)
        elif kind=='planner fresh': a=METHODS['planner'](m,q)
        elif kind=='old solver with memory':
            i=json.dumps(m,sort_keys=True); e=old.setdefault(i,Reasons(m,60000)); a=smallest(lambda m,x:reasons(m,x,e))(m,q)
        out.append((a,1000*(time.perf_counter()-t)))
    return out
if __name__=='__main__':
    cases=[json.loads(l) for l in open(sys.argv[1]) if l.strip()]; runs=int(sys.argv[3]) if len(sys.argv)>3 else 5; z3.main_ctx(); warm=dict(unknowns={'a':'bool','b':'bool'},rules={'r':['or','a','b']},evidence={}); [f(warm,dict(ask='r@0')) for f in METHODS.values()]; gc.collect(); gc.freeze()
    with open(sys.argv[2],'w') as f:
        f.write(json.dumps(dict(host=platform.platform(),python=platform.python_version(),cpus=os.cpu_count(),runs=runs,seconds=SECONDS,memory=MEMORY))+'\n'); order=random.Random(0)
        for i,c in enumerate(cases):
            row=dict(case=i,part=c.get('part'),group=c.get('group'),runs={k:[] for k in METHODS})
            for _ in range(runs):
                ks=list(METHODS); order.shuffle(ks)
                for k in ks: row['runs'][k].append(attempt(METHODS[k],c['model'],c['question']))
            row['choice']=attempt(why,c['model'],c['question'])['verdict']; f.write(json.dumps(row)+'\n'); f.flush(); print(i,row['choice'],{k:(v[0]['verdict'],round(sorted(x['ms'] for x in v)[len(v)//2],2)) for k,v in row['runs'].items()},flush=True)
        names=[]; [names.append(c['group']) for c in cases if c.get('group') and c['group'] not in names]
        for g in names:
            G=[(c['model'],c['question']) for c in cases if c.get('group')==g]; row=dict(stream=g,runs={})
            for kind in('planner kept','planner fresh','old solver with memory'): row['runs'][kind]=[attempt(stream,kind,G,seconds=SECONDS*len(G)) for _ in range(runs)]
            f.write(json.dumps(row)+'\n'); f.flush(); print(g,{k:(v[0]['error'],[a for a,_ in v[0]['verdict'] or []],round(sum(b for _,b in v[0]['verdict'] or []),1)) for k,v in row['runs'].items()},flush=True)
