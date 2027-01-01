"""H1 and H2. Same words, different people. Nothing here knows about conversation, services, grappling or warnings. python3 understand.py

Each viewer is a set of switches. The reasons are shared, the switches are not."""
import json,os,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../uncertainty',here+'/../planner',here+'/../common']
from reasons import Reasons
from chance import chance
def parts(R,goal,a,b):
    """Where two viewers part: statements one has and the other doesn't, whose reasons for the first rest directly on switches the other lacks."""
    A,B=R.close(a),R.close(b); near=R.near(goal); sw={R.id[x] for x in {*a,*b} if x in R.id}; out=[]
    for i in near:
        if i in A and i not in B and i not in sw:
            for r in R.into[i]:
                lack=[x for x in R.body[r] if x not in B]
                if all(x in A for x in R.body[r]) and lack and all(x in sw for x in lack): out.append((R.name[i],sorted(R.name[x] for x in lack)))
    return sorted(out)
def explain(c):
    R=Reasons([(h,tuple(b)) for h,b in c['reasons']]); V=c['viewers']; S,L=V[c['speaker']],V[c['listener']]; who,x=c['withdraw']; before=R.close(V[who]); after=R.close([y for y in V[who] if y!=x]); need=R.without(c['expects'],S) or []
    return dict(readings={v:[g for g in c['readings'] if R.holds(g,on)] for v,on in V.items()},
        rests_on={v:R.without(c['meant'],on) for v,on in V.items() if R.holds(c['meant'],on)},
        speaker_expects=c['expects'] if R.holds(c['expects'],S) else None,listener_has_it=R.holds(c['meant'],L),
        where_they_part=parts(R,c['meant'],c['offers']+['the words'],L),missing=R.builds(c['meant'],L,c['offers']),
        ask=[y for y in need if y in c['supposed']],how_sure_is_the_speaker=chance(R,c['expects'],S,{},supposed=c['supposed']),
        withdrawing={'whose':who,'what':x,'no longer follows':sorted(R.name[i] for i in before if i not in after and R.name[i]!=x),'still follows':sorted(g for g in c['readings'] if R.id[g] in after)})
def beyond():
    """Codex's cases where no reason only ever adds. These need the four-kinds engine from #73."""
    from status import Uncertain
    m=dict(steps=0,unknowns={x:'bool' for x in('mara','kit','c')},rules={'same date':['=','mara','kit'],'later':['or','mara','kit'],'parity':['=',['=','mara','kit'],'c']},evidence={})
    return dict(friday=Uncertain(m,['mara','kit','later']).what_would_settle('same date@0',[],[]),parity=Uncertain(m,['mara','kit','c']).what_would_settle('parity@0',[],[]))
if __name__=='__main__':
    bad=0
    for c in json.load(open(here+'/cases.json')):
        e=explain(c); w=c['want']; ok=e['ask']==w['ask'] and e['missing']==w['missing'] and e['withdrawing']['no longer follows']==w['lost'] and e['speaker_expects'] and not e['listener_has_it'] and 'refused' in e['how_sure_is_the_speaker']; bad+=not ok; print(c['domain'],'as expected' if ok else 'WRONG',json.dumps(e,indent=1) if c['domain']=='old friends' or not ok else '')
    b=beyond(); print(json.dumps(b)); bad+=b['friday']['sure']!=[('mara','kit')] or b['parity']['sure']!=[('mara','kit','c')]; sys.exit(bool(bad))
