"""Challenge #46, implementation 1: apply the written rules directly to a list of records."""
from itertools import permutations
LIVE_POSITIVE={'A','B'}; COPY_OF={'C':'A'}; WITHDRAWS={'W':'A','R':'W'}
def active(seen):
    """Newest first: a withdrawal counts only if nothing later has withdrawn it."""
    gone=set()
    for r in reversed(seen):
        if r in WITHDRAWS and r not in gone: gone.add(WITHDRAWS[r])
    return {r for r in seen if r not in gone}
def origins(seen):
    a=active(seen); return {r for r in a if r in LIVE_POSITIVE}   # a copy never adds an origin, and falls with its source
def messages(seen,links=COPY_OF):
    a=active(seen); return {r for r in a if r in LIVE_POSITIVE or (r in COPY_OF and (r not in links or links[r] in a))}
def label(count,seen): return 'conflict' if 'N' in active(seen) else 'corroborated' if count>=2 else 'single' if count else 'empty'
def histories():
    for p in permutations('ABCDNWR'):
        at={r:i for i,r in enumerate(p)}
        if at['A']<at['C'] and at['A']<at['W']<at['R']: yield p
def by_origin(p): return [label(len(origins(p[:k])),p[:k]) for k in range(1,len(p)+1)]
def by_message(p): return [label(len(messages(p[:k])),p[:k]) for k in range(1,len(p)+1)]
