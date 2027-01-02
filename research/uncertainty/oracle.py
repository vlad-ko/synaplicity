"""Plain evaluation of one rule in one world. Shares nothing with the engine."""
def value(e,v):
    if isinstance(e,str): return v[e]
    if not isinstance(e,list): return e
    a=[value(x,v) for x in e[1:]]; o=e[0]
    return all(a) if o=='and' else any(a) if o=='or' else not a[0] if o=='not' else a[0]==a[1] if o=='=' else a[0]<=a[1] if o=='<=' else sum(map(bool,a)) if o=='count' else (a[1] if a[0] else a[2])
