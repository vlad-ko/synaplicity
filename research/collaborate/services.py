"""W1. Services with private reasons that share only public names, over a network that repeats, delays, reorders and breaks. python3 services.py 300 [first seed]

A service sends what it can offer, never what it concluded: 'given these public statements, I can support that one', with an id, and whether the
offer still stands. Private records stay home. When one is withdrawn the service withdraws the offer. Everyone works out conclusions for themselves."""
import itertools,json,random,sys
from reasons import Reasons
from explore import plain
class Service:
    def __init__(s,name,reasons,records,inputs,goals):
        s.name=name; s.R=Reasons(reasons); s.on=set(records); s.inputs=inputs; s.goals=goals; s.sent={}; s.seq=0
    def offers(s):
        """The smallest sets of public statements from others that, with the private records, give each public statement."""
        out=set()
        for g in s.goals:
            have=[]
            for k in range(len(s.inputs)+1):
                for c in itertools.combinations(s.inputs,k):
                    if g in c or any(set(x)<=set(c) for x in have): continue
                    if s.R.holds(g,[*s.on,*c]): have.append(c); out.add((g,c))
        return out
    def day(s,d):
        """What to send at the end of a day: changes, then 'that was everything through today'."""
        now=s.offers(); ev=[]
        for o in sorted({*now,*s.sent}):
            if s.sent.get(o,False)!=(o in now): s.sent[o]=o in now; s.seq+=1; ev.append((s.name,s.seq,d,o,o in now))
        s.seq+=1; ev.append((s.name,s.seq,d,None,None)); return ev
class Node:
    """Keeps what it heard and when. Hearing something twice, late or out of order makes no difference."""
    def __init__(s): s.heard={}
    def hear(s,e,t): s.heard.setdefault(e[:2],(t,e))
    def standing(s,heard_by,issued_by):
        last={}
        for t,(who,seq,d,offer,on) in s.heard.values():
            if offer and t<=heard_by and d<=issued_by and seq>last.get((who,offer),(0,))[0]: last[who,offer]=(seq,on)
        return [o for (_,o),(_,on) in last.items() if on]
    def answer(s,goal,heard_by=1e9,issued_by=1e9): return Reasons(s.standing(heard_by,issued_by)).holds(goal,())
    def final_through(s,services):
        """Nothing issued up to this day is still missing, so answers about it can't change."""
        out=[]
        for w in services:
            d=-1; k=1
            while (w,k) in s.heard:
                e=s.heard[w,k][1]
                if e[3] is None: d=e[2]
                k+=1
            out.append(d)
        return min(out)
def world(r):
    k=r.randint(2,4); pub={i:[f'{i}.c{j}' for j in range(r.randint(1,2))] for i in range(k)}; S=[]
    for i in range(k):
        others=[x for j in pub if j!=i for x in pub[j]]; inputs=r.sample(others,min(len(others),r.randint(1,3))); E=[f'{i}.e{j}' for j in range(r.randint(1,4))]; mid=[f'{i}.m{j}' for j in range(2)]; R=[]; pool=E+inputs
        for x in mid+pub[i]:
            for _ in range(r.randint(1,3)): R.append((x,tuple(r.sample(pool,min(len(pool),r.randint(1,2))))))
            pool=pool+[x]
        if r.random()<.4: R.append((mid[0],(pub[i][0],)))
        S.append(Service(i,R,[e for e in E if r.random()<.7],inputs,pub[i])); S[-1].E=E; S[-1].raw=R
    return S,[x for v in pub.values() for x in v]
def run(count,start):
    T=dict(worlds=0,now_checked=0,now_wrong=0,past_checked=0,past_wrong=0,settled_checked=0,settled_wrong=0,changed_mind=0,final_checked=0,final_wrong=0,unfinished=0,offers_changed=0,record_changes=0,sent_conclusions_wrong=0,sent_conclusions_checked=0)
    for seed in range(start,start+count):
        r=random.Random(seed); S,goals=world(r); N=[Node() for _ in S]; names=[s.name for s in S]; T['worlds']+=1; truth=[]; trace=[[] for _ in S]; days=6; clock=0; out=[set() for _ in S]; belief={g:False for g in goals}; cut={tuple(sorted(r.sample(range(len(S)),2)))} if r.random()<.6 else set()
        allr=Reasons([x for s in S for x in s.raw]); said={}
        for d in range(days):
            if d:
                for s in S:
                    for e in s.E:
                        if r.random()<.25: s.on^={e}; T['record_changes']+=1
            on=set().union(*[s.on for s in S]); w=plain(allr,on); truth.append({g:allr.id.get(g) in w for g in goals})
            # the tempting alternative: tell each other conclusions, and keep what you were told until told otherwise
            for _ in range(60):
                old=dict(belief)
                for s in S:
                    for g in s.goals: belief[g]=s.R.holds(g,[*s.on,*[x for x in s.inputs if belief[x]]])
                if old==belief: break
            T['sent_conclusions_checked']+=len(goals); T['sent_conclusions_wrong']+=sum(belief[g]!=truth[-1][g] for g in goals)
            for i,s in enumerate(S):
                ev=s.day(d); T['offers_changed']+=len(ev)-1
                for e in ev: N[i].hear(e,clock); trace[i].append((clock,e))
            for _ in range(r.randint(0,25)): # gossip: anyone passes on anything it has heard, again and again, in any order
                clock+=1; a,b=r.sample(range(len(S)),2)
                if tuple(sorted((a,b))) in cut or not trace[a]: continue
                e=r.choice(trace[a])[1]; N[b].hear(e,clock); trace[b].append((clock,e))
            i=r.randrange(len(S)); t=r.randint(0,clock)
            for by,name in((clock,'now'),(t,'past')):
                last={}
                for h,e in trace[i]:
                    if h<=by and e[3] and e[1]>last.get((e[0],e[3]),(0,))[0]: last[e[0],e[3]]=(e[1],e[4])
                R=Reasons([k[1] for k,v in last.items() if v[1]]); w=plain(R,()) if R.body else set()
                for g in goals: T[name+'_checked']+=1; T[name+'_wrong']+=N[i].answer(g,by)!=(R.id.get(g) in w)
            f=N[i].final_through(names)
            T['unfinished']+=f<d
            for q in range(f+1):
                for g in goals: T['final_checked']+=1; T['final_wrong']+=N[i].answer(g,issued_by=q)!=truth[q][g]
        early={g:N[0].answer(g) for g in goals}; stop=clock
        for a in range(len(S)):
            for b in range(len(S)):
                for _,e in list(trace[a]): clock+=1; N[b].hear(e,clock)
        for n in N:
            for g in goals: T['settled_checked']+=1; T['settled_wrong']+=n.answer(g)!=truth[-1][g]
        for g in goals: T['changed_mind']+=N[0].answer(g)!=early[g]; T['past_checked']+=1; T['past_wrong']+=N[0].answer(g,heard_by=stop)!=early[g]
    return T
if __name__=='__main__':
    a=run(int(sys.argv[1]),int(sys.argv[2]) if sys.argv[2:] else 0); print(json.dumps(a)); sys.exit(any(a[x] for x in('now_wrong','past_wrong','settled_wrong','final_wrong')))
