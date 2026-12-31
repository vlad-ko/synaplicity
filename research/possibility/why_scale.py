"""Questions 3 and 4 at scale, SAT engine: how long to list every breaker and every support set, and how many are there?"""
import sys,time,subprocess,logging; logging.disable(30)
from families import F; from case import V
def one(fam,n,seed):
    from satengine import Sat
    c=F[fam](n,seed); S=Sat(c); k='C'
    t=time.perf_counter(); r=S.breakers(V(),k)
    print('not necessary, question does not apply' if r is None else f'{len(r[0])} breakers, {len(r[1])} support sets, {1e3*(time.perf_counter()-t):.0f} ms',flush=True)
if len(sys.argv)>1: one(sys.argv[1],int(sys.argv[2]),int(sys.argv[3])); sys.exit()
for fam,ns in dict(otel=[60,120,240,480],shared=[100,400]).items():
    for n in ns:
        for seed in range(4):
            try: o=subprocess.run([sys.executable,__file__,fam,str(n),str(seed)],capture_output=True,text=True,timeout=20).stdout.strip()
            except subprocess.TimeoutExpired: o='timeout at 20 s'
            print(fam,n,seed,o,flush=True)
