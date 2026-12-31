"""Run Synaplicity's current engine and an ordinary SQLite status table on the same generated records and questions.
The engine recomputes a whole view, returns every claim with its reasons, and checks every record. The table stores one bit per conclusion.
So this shows where the engine's time goes today. It is not a fair race."""
import sys,os,json,random,subprocess,tempfile,time,statistics as st
from history import LAYOUTS,CASE,EV,correct,ask,truth
def make(n,hist,forks,seed=1):
    """Groups of 100: 30 sources, 60 steps that each need two inputs, 10 claims that need any one of three steps."""
    g=random.Random(seed); total=1+n//CASE*CASE; sources=[]; derived=[]; claims=[]; routes=[]
    for b in range(1,total,CASE):
        sources+=range(b,b+EV); steps=list(range(b+EV,b+90)); free=steps[:]; g.shuffle(free)
        for x in steps: refs=sorted({b+g.randrange(EV),b+g.randrange(x-b)}); derived.append((x,refs)); routes.append((x,tuple(refs)))
        for c in range(b+90,b+CASE): xs=[free.pop() for _ in range(3)]; claims.append((c,xs)); routes+=[(c,(x,)) for x in xs]
    script=[]; full=[]; rev=0; path=0; tip=0
    for i in range(hist+forks):
        s=1+g.randrange((total-1)//CASE)*CASE+g.randrange(EV)
        if i>=hist: full.append(('fork',path+1,path,tip)); path+=1
        while any(x[0]==s for x in script): s=1+g.randrange((total-1)//CASE)*CASE+g.randrange(EV) # each source is withdrawn once
        rev+=1; script.append((s,path,tip,rev,1)); full.append(('set',s,path,rev,1)); tip=rev
    paths={x[3]:x[1] for x in script}
    return dict(sources=sources,derived=derived,claims=claims,script=script,later=[]),total,routes,full,paths
def run(n,hist,forks):
    job,total,routes,full,paths=make(n,hist,forks); tip=max(paths); g=random.Random(3)
    with tempfile.TemporaryDirectory(dir='.') as d:
        D=LAYOUTS['pages'](os.path.join(d,'s'),routes); w=[]
        for x in full:
            if x[0]=='fork': D.fork(*x[1:])
            else: t=time.perf_counter(); correct(D,*x[1:]); w.append((time.perf_counter()-t)*1e3)
        D.close(); D=LAYOUTS['pages'](os.path.join(d,'s')); fell=[c for c,_ in job['claims'] if ask(D,c,paths[tip],tip)]; near=[c for c,_ in job['claims'] if (c-1)//CASE in {(x[0]-1)//CASE for x in job['script']}]
        job['reads']=[(g.choice(fell if fell and i%2 else near),g.randrange(1,tip+1)) for i in range(200)]; qs=[(c,paths[r],r) for c,r in job['reads']]; e=[]; ans=[] # half the questions are about claims that fell at some point
        for q in qs: t=time.perf_counter(); ans.append(ask(D,*q)); e.append((time.perf_counter()-t)*1e6)
        D.close(); f=os.path.join(d,'in'); json.dump(job,open(f,'w'))
        p=subprocess.run(['node','--no-warnings','engine.mjs',os.path.join(d,'e'),f],capture_output=True,text=True,timeout=280); assert p.returncode==0,p.stderr[-600:]; r=json.loads(p.stdout)
        assert r.pop('answers')==ans[:20] and r.pop('again')==ans,'engines disagree'
        if total<3000: assert ans==truth(total,routes,full,qs)
    return dict(records=total,main_corrections=hist,forks=forks,claims_that_fell=len(fell),withdrawn_answers=sum(ans),synaplicity=r,table=dict(write_ms=round(st.median(w),2),read_us=round(st.median(e),1)))
if __name__=='__main__':
    for a in((1000,100,0),(1000,20,80),(10000,100,0),(10000,20,500),(50000,100,0),(50000,20,2000)): print(json.dumps(run(*a)),flush=True)
