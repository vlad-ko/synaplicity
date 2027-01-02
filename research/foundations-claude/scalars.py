"""The only thing that changes between questions: what each piece carries, how two alternatives add, and how two pieces multiply."""
from fractions import Fraction
class Could: # is there any world?
    name='could'; zero=False; one=True
    plus=staticmethod(lambda a,b:a or b); times=staticmethod(lambda a,b:a and b)
class Count: # how many worlds?
    name='count'; zero=0; one=1
    plus=staticmethod(lambda a,b:a+b); times=staticmethod(lambda a,b:a*b)
class Chance: # how likely? Needs reliabilities from outside
    name='chance'; zero=Fraction(0); one=Fraction(1)
    plus=staticmethod(lambda a,b:a+b); times=staticmethod(lambda a,b:a*b)
class Fewest: # the lowest total price
    name='fewest'; zero=float('inf'); one=0
    plus=staticmethod(min); times=staticmethod(lambda a,b:a+b)
def smallest(sets): return frozenset(x for x in sets if not any(y<x for y in sets))
class Blame: # every smallest set of assumptions that would have to be wrong
    name='blame'; zero=frozenset(); one=frozenset([frozenset()])
    plus=staticmethod(lambda a,b:smallest(a|b)); times=staticmethod(lambda a,b:smallest({x|y for x in a for y in b}))
