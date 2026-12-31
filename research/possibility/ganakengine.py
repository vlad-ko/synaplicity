"""Exact counting baseline: same clauses as the SAT engine, handed to Ganak afresh for every question."""
from satengine import Sat
import pyganak
class Log:
    def __init__(s): s.c=[]
    def add_clause(s,c): s.c.append(list(c))
class Ganak(Sat):
    def __init__(s,case):
        s.log=Log(); super().__init__(case,s.log)
    def count(s,assume):
        c=pyganak.Counter(); c.add_clauses(s.log.c+[[a] for a in assume]); c.set_sampling_set(list(s.u.values())); return int(c.count())
    def verdict(s,v,k):
        a=s.assume(v); w=s.count(a); y=s.count(a+[s.sup[k]]) if w else 0
        return dict(verdict='contradiction' if not w else 'necessary' if y==w else 'possible' if y else 'unsupported',worlds=w,supporting=y)
