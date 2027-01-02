"""Names that end in a digit, numbers on either side. A bug found in the next study: 'n0 <= n1' was read as n0 <= n + 1. python3 names.py"""
from relate import relation,ZERO
for t,w in (('n0 <= n1',[('n0','n1',0)]),('n0 <= n1 + 2',[('n0','n1',2)]),('x2 - 1 < y3',[('x2','y3',0)]),('a <= 5',[('a',ZERO,5)]),('a >= 5',[(ZERO,'a',-5)]),('3 <= a7',[(ZERO,'a7',-3)]),('day 1 = day 2',[('day 1','day 2',0),('day 2','day 1',0)]),('a != b2 - 1',('!=','a','b2',-1)),('clash',None),('it renews',None),('a <= b + 0',[('a','b',0)])): assert relation(t)==w,(t,relation(t),w)
print('names read correctly')
