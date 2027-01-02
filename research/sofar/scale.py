"""D4, D5, the two predicted failures, and one contract over three days. python3 scale.py [results file]"""
import json,sys,time
from sofar import *
out={}
def put(k,v): out[k]=v; print(k,json.dumps(v),flush=True)
ms=lambda t:round(1000*(time.perf_counter()-t),1)
def separate(k):
    """k unrelated disputes, and a question that only the undisputed records bear on."""
    R=[([f'x{i} = {c}'],[],[],f'{c} for {i}') for i in range(k) for c in(1,2)]+[(['y = 5'],[],[],'y'),(['fine'],['y >= 3'],['stop'],None)]; t=time.perf_counter(); V=Views(R); a=ms(t); t=time.perf_counter(); z=V.answer('fine'); b=ms(t); t=time.perf_counter(); w=V.answer('x0 <= 2'); d=ms(t); return dict(find_disputes_ms=a,answer_ms=b,answer=z['answer'],grade=z['grade'],inside_a_dispute=[w['answer'],w['grade'],d])
def tangled(k,pull=False):
    """k disputes that all bear on one question: either side of each supports it. pull: and together they set a limit, so they could conflict."""
    R=[([f'x{i} = {c}'],[],[],f'{c} for {i}') for i in range(k) for c in(1,2)]+[([f'p{i}'],[f'x{i} >= 1'],[],None) for i in range(k)]+[(['q']+(['z = 1'] if pull else []),[f'p{i}' for i in range(k)],[],None)]; t=time.perf_counter(); V=Views(R); a=V.answer('q'); return dict(answer=a['answer'],grade=a['grade'],ms=ms(t))
def failures():
    S={'contracts':(['it renews'],[],['valid notice'],False),'mail room':(['valid notice'],[],[],False)}; rule=(['it renews'],[],['valid notice']); note=(['valid notice'],[],[]); a=Reader(S); [a.hear(e) for e in(('contracts',1,1,'r',rule,True),('contracts',2,1,None,None,None),('mail room',1,1,None,None,None))]; told=a.answer('it renews',1); a.hear(('mail room',2,1,'n',note,True)); b=Reader(S); [b.hear(e) for e in(('contracts',1,1,'r',rule,True),('contracts',2,1,None,None,None),('mail room',1,1,None,None,None),('sales',1,1,'n',note,True))]
    return dict(false_completeness=dict(told=told['answer']+', '+told['standing'],after=a.answer('it renews',1)['answer']),out_of_turn=dict(before=told['standing'],after=b.answer('it renews',1)['answer']))
def contract():
    S={'contracts':(['it renews','valid notice'],[],['notice received'],False),'mail room':(['notice arrived in time'],['notice received'],[],False),'canteen':(['lunch is served'],[],[],False)}; N=Reader(S); say=lambda d:(lambda a:f"{a['answer']}, {a['standing']}"+(f", waiting for {' and '.join(a['waiting_for'])}" if a.get('waiting_for') else ''))(N.answer('it renews',d)); L=[]
    for e in(('contracts',1,1,'r',(['it renews'],[],['valid notice']),True),('contracts',2,1,'v',(['valid notice'],['notice received <= 170'],[]),True),('contracts',3,1,None,None,None)): N.hear(e)
    L.append(say(1)); N.hear(('mail room',1,1,None,None,None)); L.append(say(1)); N.hear(('contracts',4,2,None,None,None)); L.append(say(2)); N.hear(('mail room',2,2,'n',(['notice received = 168'],[],[]),True)); L.append(say(2)); N.hear(('mail room',3,2,None,None,None)); L.append(say(2)); L.append('about day 1 still: '+say(1)); return L
if __name__=='__main__':
    for k in(10,100,1000): put(f'D4 {k} separate disputes',separate(k))
    for k in(4,8,10,13,30,200): put(f'D5 {k} disputes tangled in one question',[tangled(k),tangled(k,True)])
    put('predicted failures',failures()); put('a contract',contract())
    if sys.argv[1:]: json.dump(out,open(sys.argv[1],'w'),indent=1)
