"""Replay each investigation. At every moment: what was established, what was still possible, and what each answer rests on."""
import logging,sys; logging.disable(30)
from case import load,V,at_decision; from engine import Engine; from satengine import Sat; from postmortems import ALL,build
def clock(n,t):
    base={'aws':(23*60+48,'PDT'),'cloudflare':(660,'UTC'),'hawaii':(480,'HST')}[n]
    if t>=900: return {'aws':'published report','cloudflare':'published report'}.get(n) or f'{13+t//1440} January' if t//1440<19 else 'April report'
    m=(base[0]+t)%1440; return f'{m//60:02}:{m%60:02} {base[1]}'
def tags(c,v,k):
    """Which verdicts survive when the encoder's own additions are removed?"""
    S=Sat(c); drop=lambda *t:[r['id'] for r in c['log'] if r['kind'] in('evidence','withdraw') and r['tag'] in t]
    a=S.verdict({**v,'aside':tuple(drop('assumed'))},k)=='necessary'; b=S.verdict({**v,'aside':tuple(drop('inferred'))},k)=='necessary'
    return 'documented facts alone' if S.verdict({**v,'aside':tuple(drop('assumed','inferred'))},k)=='necessary' else 'needs '+' and '.join([x for x,y in(('assumptions',a),('inferences',b)) if not y] or ['assumptions or inferences'])
def replay(n,out=print):
    c=build(n); e=Engine(c); intro=c['introduced']; brs=[b for b in c['branches'] if b!='main'] or ['main']; out(f"\n## {c['title']}")
    for b in brs:
        if b!='main': out(f'\n**{b.capitalize()}**')
        last=None
        for t in sorted({r['known'] for r in c['log'] if r['branch'] in(b,'main')}):
            v=V(b,known=t); names=[u for u in c['unknowns'] if intro[u]<=t]; W,S=e.sets(v); worlds=e.n(W)>>(len(c['unknowns'])-len(names))
            # Nothing later may influence this answer: rebuild the case from records known by now and compare.
            cut=load(dict(unknowns=names,introduced={u:intro[u] for u in names},branches={'main':None},log=[{k:x for k,x in r.items() if k not in('revision','branch')} for r in e.visible(v)])); f=Engine(cut); q=[r['for'] for r in cut['log'] if r['kind']=='rule']
            for k in q: assert f.verdict(V(),k)==dict(verdict=e.word(W,S[k]),worlds=worlds,supporting=e.n(W&S[k])>>(len(c['unknowns'])-len(names)))
            now={k:e.word(W,S[k]) for k in q}
            if now!=last: out(f"\n{clock(n,t)} ({worlds:,} worlds over {len(names)} unknowns)"); [out(f"- {k}: {w}"+(f" ({tags(c,v,k)})" if w=='necessary' else '')) for k,w in now.items() if not last or last.get(k)!=w]
            last=now
        for d in c['log']:
            if d['kind']!='decision' or d['branch'] not in(b,'main'): continue
            basis=lambda **k:e.verdict({**at_decision(c,d),**k},d['basis'])['verdict']
            later=[x['id'] for x in c['log'] if x['known']==d['known'] and x['revision']>d['revision'] and x['branch'] in(b,'main')]
            out(f"- decision {d['id']} at {clock(n,d['known'])}: basis was {basis()}"+(f" (reading by time alone would say {e.verdict(V(b,known=d['known']),d['basis'])['verdict']}, by including {', '.join(later)})" if later else ''))
    return c,e
if __name__=='__main__':
    for n in ALL: replay(n)
    print('\n## Questions across alternatives')
    c=build('cloudflare'); e=Engine(c); v=V(known=60); print('Cloudflare 12:00, how each observation would split what is left (ddos, no ddos, over causes only)')
    causes=['ddos','proxy_fault','kv_fault','unlisted']
    for o in('kv_fault','mixed_config','status_attacked','status_chance'): print(' ',o,e.partition(v,[o,N:=['not',o]],over=causes),'attack verdict if true / false:',[e.verdict({**v,'suppose':x},'attack-is-the-cause')['verdict'] for x in(o,N)])
    W,_=e.sets(v); print('  is the attack theory necessary anywhere before 13:37?',[e.verdict(V(known=t),'attack-is-the-cause')['verdict'] for t in(35,40,60,125)])
    c=build('hawaii'); e=Engine(c)
    for d in(3,16,18): 
        t=d*1440; D,h=e.disagreement(V('public',known=t),V('investigators',known=t),'wrong-button'); a,b=(e.verdict(V(x,known=t),'wrong-button')['verdict'] for x in('public','investigators')); print(f'Hawaii {13+d} January: wrong-button is {a} to the public, {b} to investigators; either record alone explains it:',sorted(sorted(x) for x in h))
    c=build('aws'); e=Engine(c)
    for t,k in((588,'health-checks-cause-errors'),(812,'one-chain-from-dns'),(9999,'one-chain-from-dns')):
        w=e.verdict(V(known=t),k)['verdict']; r=e.breakers(V(known=t),k); print('AWS',clock('aws',t),k,w,'| single records it cannot lose:',sorted(next(iter(x)) for x in r[0] if len(x)==1) if r else '-','| larger breakers, size: how many:',dict(sorted(__import__('collections').Counter(len(x) for x in r[0] if len(x)>1).items())) if r else '-')
    print('\n## What the Hawaii difference rests on'); c=build('hawaii'); e=Engine(c)
    for t,w in((100,'09:40 on 13 January'),(2880,'15 January')):
        for a in((),('trust-official',),('i-statement',)): print(f"{w}, {'without '+a[0] if a else 'as recorded'}: public {e.verdict(V('public',known=t,aside=a),'wrong-button')['verdict']}, investigators {e.verdict(V('investigators',known=t,aside=a),'wrong-button')['verdict']}")
