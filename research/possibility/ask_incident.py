"""Print the ten answers for the incident."""
import logging; logging.disable(30)
from case import load,V; from engine import Engine
c=load('incident.json'); e=Engine(c); now=V(known=96); C='rollback-justified'; show=lambda s:sorted(' + '.join(sorted(x)) or '(nothing)' for x in s)
print('1',e.verdict(now,C)); print('2 on day 3:',[ {u:b for u,b in sorted(t)} for t in sorted(e.conditions(V(known=80),C),key=lambda s:(len(s),str(sorted(s))))])
br,su,k=e.breakers(now,C); print('3',len(br),'breakers; smallest:',sorted(show(br),key=lambda x:x.count('+'))[:6]); print('4',len(su),'support sets, at most',k,'fully independent:',show(su))
d=e.breakers(now,'checkout-was-down'); print('4b checkout-was-down:',show(d[1]),'independent:',d[2])
print('5 hour 5 -> 72',e.change(V(known=5),V(known=72))); print('5 hour 80 -> 96',e.change(V(known=80),now))
print('6',{t:e.verdict(V(known=t),C) for t in(3,72,80,96)}); print('7',e.across([now,V('agent-a'),V('agent-b')]))
D,h=e.disagreement(V('agent-a'),V('agent-b'),'deploy-caused-it'); print('8 differ on',D,'| explained by',show(h))
D,h=e.disagreement(V('agent-b'),V('agent-a'),'deploy-caused-it'); print('8 reverse',show(h))
print('9 at hour 80',{o:e.partition(V(known=80),[o,['not',o]]) for o in('deploy_bad','deploy_before_errors','cache_cold','db_slow','oncall_ok')}, 'over triggers', e.partition(V(known=80),['db_slow',['not','db_slow']],over=c['unknowns'][:8]))
print('10',e.expiry(now,'rollback'))
