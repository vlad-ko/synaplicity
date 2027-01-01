"""An occurrence window with three partitions. Each may contain one report.
A separate correction channel may withdraw the report. None denotes a gap."""
from collections import Counter
from itertools import product
import json


def possible(values):
    choices = [[False, True] if v is None else [v] for v in values]
    return product(*choices)


def replay(values):
    # Full completions at the requested knowledge cutoff.
    outcomes = {any(a and not b for a,b in zip(w[::2],w[1::2]))
                for w in possible(values)}
    if len(outcomes)>1:
        return 'incomplete'
    return 'present' if True in outcomes else 'absent'


def select(values):
    uncertain = False
    for report, withdrawn in zip(values[::2], values[1::2]):
        if report is True and withdrawn is False:
            return 'present'
        if report is not False and withdrawn is not True:
            uncertain = True
    return 'incomplete' if uncertain else 'absent'


def test():
    counts = Counter()
    for row in product([False, True, None],repeat=6):
        expected = replay(row)
        assert select(row)==expected
        counts[expected]+=1
        naive = select(tuple(False if x is None else x for x in row))
        if naive!=expected:
            counts['unsafe_'+naive]+=1
        if None in row and expected!='incomplete':
            counts['unnecessary_refusals']+=1
    # Same event day, successive disclosure steps and an out-of-order replay.
    # At step 1 collection is pending. The report arrives at 2 and is withdrawn at 3.
    def snapshot(t):
        return (True if t>=2 else None,t>=3,False,False,False,False)
    trace = [select(snapshot(t)) for t in [1,2,3,1]]
    assert trace==['incomplete','present','absent','incomplete']
    return dict(counts=counts,trace=trace)


if __name__=='__main__':
    print(json.dumps(test()))
