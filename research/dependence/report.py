"""Summarize the first and confirmation blocks without fitting anything."""
import json, sys
from collections import defaultdict
from study import LINKS, OTHER

stats=defaultdict(lambda:[0]*7)
data=json.load(open(sys.argv[1]))
print('Python',data['python'],'NumPy',data['numpy'])
for d,condition,seed,method,a,b in data['runs']:
    first,second=set(map(tuple,a)),set(map(tuple,b))
    both=first & second
    expected=LINKS if condition in ('stable','shift') else set()
    new=OTHER if condition=='shift' else expected
    stable=expected & new
    counts=[len(first&expected),len(second&new),len(both&stable),len(both-stable),
            int(bool(both)),int(bool(both-stable)),len(first-second)]
    x=stats[d,condition,method]
    x[:]=[s+t for s,t in zip(x,counts)]
print('domain case method hits1 hits2 confirmed extra runsWithAny runsWithExtra dropped')
for key,x in stats.items():
    print(*key,*x)
