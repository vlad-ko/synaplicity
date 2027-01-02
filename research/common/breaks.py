"""The smallest cases that break the shared operation, and whether the engine can tell it is out of its depth. python3 breaks.py results/breaks.json"""
import itertools,json,math,sys,time
from fractions import Fraction
from kernel import Listed,ask
from symbolic import Symbolic
out=[]
def show(case,**k): out.append(dict(case=case,**k)); print('\n'+case); [print(f'  {a}: {b}') for a,b in k.items()]
def must(x): assert x; return x
def both(m,q): a=ask(Symbolic(m),q); b=ask(Listed(m),q); must(a['answer']==b['answer']); return a['answer']

# 1. Likelihood
a=both(dict(unknowns={'real':'bool'},evidence={}),dict(ask='real'))
share={}
for shirts in(1,2,9): # an alarm is real, or somebody in a red shirt pressed the button. The other shirts change nothing
    m=dict(unknowns={'real':'bool','shirt':[1,shirts]},evidence={'alarm':dict(says=['or','real',['=','shirt',1]])}); must(both(m,dict(ask='real',evidence=['alarm']))=='open')
    ws=[u for u,_,_ in Listed(m).worlds(None) if u['real'] or u['shirt']==1]; share[shirts]=str(Fraction(sum(u['real'] for u in ws),len(ws)))
must(len(set(share.values()))==3)
show('likelihood',smallest='one yes-or-no unknown. A source that is wrong once in 1,000 and one that is wrong 999 times in 1,000 are the same model',engine=a,share_of_worlds_by_number_of_shirt_colours=share,can_tell='yes, it says open and gives no number',needs='how often each source is wrong, from outside')

# 2. Smooth motion. A swing with starting speed v reaches height v exactly. Time is cut into k steps a second
def swing(k,lo,hi):
    # height times k^(2t), so that whole numbers stay exact
    return dict(steps=2*k,unknowns={'speed':[lo,hi]},start={'height':['*',k,'speed'],'before':0,'line':1020*k*k,'crossed':False},rules={'before':['was','height'],'height':['-',['*',2*k*k-1,['was','height']],['*',k**4,['was','before']]],'line':['*',k*k,['was','line']],'crossed':['or',['was','crossed'],['<','line','height']]},evidence={})
got={k:both(swing(k,1008,1012),dict(ask=f'crossed@{2*k}')) for k in(2,4,8)}; must(got[2]=='must' and got[8]=='ruled out')
# An outside simulator settles it and its result comes back as a rule with a name
def crude(v,k=4000):
    h=0.0; s=float(v); top=0.0
    for _ in range(2*k): s-=h/k; h+=s/k; top=max(top,h)
    return top>1020
def simulate(v,k=4000): return max(v*math.sin(i/k) for i in range(2*k+1))>1020+1e-6
edge=min(v for v in range(1000,1041) if crude(v)) # my first simulator. Its rounding puts the edge one unit too low, and nothing in the engine could notice
first=min(v for v in range(1000,1041) if simulate(v)); m=dict(unknowns={'speed':[1008,1012]},rules={'simulated':['<=',first,'speed'],'crossed':'simulated'},evidence={})
r=Symbolic(m).answer(dict(ask='crossed@0'),True); need_=ask(Symbolic(m),dict(ask='crossed@0',change={'from':0,'set':{'simulated':['<=',first,['+','speed','push']]}},least=dict(name='push',range=[0,30],mode='must')))
must(r['answer']=='ruled out' and need_['answer']==first-1008 and (edge,first)==(1020,1021))
show('smooth motion',smallest='a swing and a line just above its true height',answer_by_steps_per_second=got,truth='it never reaches the line',can_tell='no. At 2 steps a second it says must, with a proof. Asking again with finer steps exposes it here, and two grids that agree still prove nothing',needs='an outside simulator',joined=dict(answer=r['answer'],rests_on=r['rests_on'],smallest_extra_push=need_['answer'],my_first_simulator_said=edge-1008))

# 3. Choosing without seeing. Push or pull against a partner who resists one of them. I cannot see which
m=dict(unknowns={'resists-push':'bool','i-push':'bool'},rules={'works':['not',['=','i-push','resists-push']]},evidence={'a':dict(says='resists-push'),'b':dict(says=['not','resists-push'])})
could=[both(m,dict(ask='works@0',evidence=[e])) for e in('a','b')]; plan=[both(m,dict(ask='works@0',pin={'i-push':x})) for x in(False,True)]; must(could==['open','open'] and 'must' not in plan)
tries={}
for n in(1,2,3): # I see n signals and may plan an answer to each combination. Only the last plan works, so every plan is tried
    cells=list(itertools.product((False,True),repeat=n)); names=['plan'+''.join('01'[x] for x in c) for c in cells]; sig=[f'signal{i}' for i in range(n)]
    act=False
    for c,name in zip(cells,names): act=['if',['and',*[s if x else ['not',s] for s,x in zip(sig,c)]],name,act]
    m=dict(unknowns={**{s:'bool' for s in sig},**{x:'bool' for x in names}},rules={'act':act,'works':'act'},evidence={}); e=Symbolic(m); k=0; t=time.perf_counter()
    for p in itertools.product((False,True),repeat=len(names)):
        k+=1
        if e.answer(dict(ask='works@0',pin=dict(zip(names,p))))['answer']=='must': break
    tries[n]=dict(plans_tried=k,seconds=round(time.perf_counter()-t,2))
tries[5]=dict(plans=2**32)
show('choosing without seeing',smallest='one partner habit I cannot see, and one choice',could_work_against_each_partner=could,a_choice_that_always_works=None,can_tell='only if the question is asked plan by plan. "It could work against each of them" is true and misleading',needs='a fifth verb, Choose: one plan that works in every world, built only from what the chooser sees',cost_with_four_verbs=tries)

# 4. A cause nobody named
screens={f'screen{i}':['or','threat',f'fault{i}'] for i in(1,2,3)}; U={'threat':'bool',**{f'fault{i}':'bool' for i in(1,2,3)}}; E={'lit':dict(says=['and','screen1@0','screen2@0','screen3@0']),'one-fault':dict(says=['<=',['count','fault1','fault2','fault3'],1]),'calm':dict(says=['not','threat'])}
m=dict(unknowns=U,rules=screens,evidence=E); q=dict(ask='threat',evidence=['lit','one-fault']); before=both(m,q); late=Symbolic(m).answer(dict(ask='threat',evidence=['lit','one-fault','calm']),True)
m2=dict(unknowns={**U,'drill':'bool'},rules={k:['or',*v[1:],'drill'] for k,v in screens.items()},evidence=E); after=both(m2,q); must((before,after,late['answer'])==('must','open','contradiction'))
show('a cause nobody named',smallest='three screens that share a feed the model does not mention',without_the_feed=before,with_it=after,can_tell='no, until something contradicts it',when_the_truth_arrives=dict(answer=late['answer'],conflict=late['conflict']),needs='a person, or a search over missing links, to propose the cause')

# 5. Two things that settle each other in the same moment
m=dict(unknowns={'spark':'bool'},rules={'i-run':['or','spark','you-run'],'you-run':'i-run'},evidence={}); a=both(m,dict(ask='i-run@0',evidence=[])); must(a=='circular')
show('each because of the other',smallest='I run because you run, and you run because I run',engine=a,can_tell='yes, it refuses',needs='a delay of one moment, or a rule for which of the consistent outcomes happens')
json.dump(out,open(sys.argv[1],'w'),indent=1)
