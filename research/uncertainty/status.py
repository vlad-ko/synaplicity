"""Four kinds of conclusion, from See and Ask alone.

model    a #60 model. 'records' lists the things we keep records of, whether or not each has arrived
known    the evidence that has arrived"""
import itertools,os,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../planner',here+'/../common']
import planner
READER='someone who has read every record'
class Uncertain:
    def __init__(s,model,records,beliefs=()):
        """beliefs: evidence that is supposed and not recorded, such as 'at most one fault'. The reader supposes it too."""
        s.m=dict(model); s.records=list(records); s.beliefs=list(beliefs); s.calls=0
    def ask(s,what,ev,sees=()):
        s.calls+=1; return planner.answer({**s.m,'sees':{**s.m.get('sees',{}),READER:list(sees)}},dict(ask=what,evidence=list(ev)))
    def settled(s,what,ev,sees):
        """Would a reader of these records know the answer? 'must': always. 'open': it depends on what they say. 'ruled out': never."""
        T=s.m.get('steps',0); given=['and',*[s.m['evidence'][b]['says'] for b in s.beliefs]]; k=lambda x:['knows',READER,T,['or',['not',given],x] if s.beliefs else x]; return s.ask(['or',k(what),k(['not',what])],ev,sees)
    def status(s,what,ev):
        a=s.ask(what,ev)
        if a=='must': return 'established true'
        if a=='ruled out': return 'established false'
        if a!='open': return 'contradicted' if a=='contradiction' else a
        return {'must':'waiting: the records will settle it','open':'waiting: the records might settle it','ruled out':'indeterminate: no record we keep could settle it'}[s.settled(what,ev,s.records)]
    def what_would_settle(s,what,ev,arrived,most=3):
        """The smallest sets of missing records that are sure to settle it, and the smallest that might."""
        gaps=[r for r in s.records if r not in arrived]; sure=[]; might=[]
        for k in range(1,min(most,len(gaps))+1):
            for c in itertools.combinations(gaps,k):
                if any(set(x)<=set(c) for x in sure): continue
                r=s.settled(what,ev,[*arrived,*c])
                if r=='must': sure.append(c)
                elif r=='open' and not any(set(x)<=set(c) for x in might): might.append(c)
        return dict(sure=sure,might=[m for m in might if m not in sure])
def nulls(e,v):
    """The simple alternative: three-valued logic, as SQL treats NULL. None is unknown."""
    if isinstance(e,str): return v.get(e.split('@')[0])
    if not isinstance(e,list): return e
    if e[0]=='word': return e[1]
    a=[nulls(x,v) for x in e[1:]]; o=e[0]
    if o=='and': return False if False in a else None if None in a else True
    if o=='or': return True if True in a else None if None in a else False
    if o=='not': return None if a[0] is None else not a[0]
    if o=='if': return None if a[0] is None else a[1] if a[0] else a[2]
    if None in a: return None
    return {'=':lambda:a[0]==a[1],'<=':lambda:a[0]<=a[1],'<':lambda:a[0]<a[1],'count':lambda:sum(map(bool,a))}[o]()
