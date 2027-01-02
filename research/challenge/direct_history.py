"""What really happens over time, in plain code that shares nothing with the engine."""
from kernel import combine
def replay(m,truth):
    days=[]
    for t in range(m['steps']+1):
        v={}
        def get(n):
            if n in m['unknowns']: return truth[n]
            if n not in v: v[n]=ev(m['start'][n] if t==0 and n in m['start'] else m['rules'][n])
            return v[n]
        def ev(e):
            if isinstance(e,str): return get(e)
            if not isinstance(e,list): return e
            if e[0]=='word': return e[1]
            if e[0]=='was': return days[-1][e[1]] if e[1] in days[-1] else truth[e[1]]
            if e[0]=='if': return ev(e[2] if ev(e[1]) else e[3])
            return combine(e[0],[ev(x) for x in e[1:]])
        for n in [*m['unknowns'],*m['rules']]: v.setdefault(n,get(n))
        days.append(v)
    return days
