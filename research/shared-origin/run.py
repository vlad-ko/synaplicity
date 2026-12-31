"""python3 run.py  ->  results.json. Needs Python 3.11+ and Node 24 on the path. No packages."""
import json,os,subprocess,tempfile,sys
from collections import Counter
import rules,database
here=os.path.dirname(os.path.abspath(__file__)); H=list(rules.histories())
truth=[(i,k+1,o,m) for i,p in enumerate(H) for k,(o,m) in enumerate(zip(rules.by_origin(p),rules.by_message(p)))]
with tempfile.TemporaryDirectory() as t:
    f=os.path.join(t,'plain.sqlite'); database.write(f,H); sql=[tuple(r) for r in database.read(f)]
    json.dump([''.join(p) for p in H],open(os.path.join(t,'h.json'),'w'))
    p=subprocess.run(['node',os.path.join(here,'store.mjs'),os.path.join(t,'store.sqlite'),os.path.join(t,'h.json')],capture_output=True,text=True)
    if p.returncode: sys.exit(p.stderr)
    js=[tuple(r) for r in json.loads(p.stdout)]
assert sql==truth,'SQL differs'; assert js==truth,'Synaplicity store differs'
def tally(rows): return dict(prefixes=len(rows),histories=len({r[0] for r in rows}))
extra=[r for r in truth if r[3]=='corroborated' and r[2]!='corroborated']; n=len(H[0])
final={r[0]:r[2] for r in truth if r[1]==n}; swapped=[r for r in truth if r[2]!=final[r[0]]]
part1=dict(histories=len(H),prefixes=len(truth),labels_by_origin=dict(Counter(r[2] for r in truth)),labels_by_message=dict(Counter(r[3] for r in truth)),
  final_labels=dict(Counter(final.values())),extra_corroborated=tally(extra),extra_would_be_labelled=dict(Counter(r[2] for r in extra)),
  other_differences=sum(r[2]!=r[3] for r in truth)-len(extra),final_substituted_for_earlier=tally(swapped),
  substitution_hides=dict(Counter(f'{r[2]} -> {final[r[0]]}' for r in swapped)),
  first_extra_example=dict(history=''.join(H[extra[0][0]]),prefix=''.join(H[extra[0][0]][:extra[0][1]])),
  agreeing_implementations=['rules.py','database.py after reopen','store.mjs after reopen'])
# Every history ends in conflict because nothing withdraws N. Dropping N shows what substitution does to the evidence itself.
q=sorted({tuple(r for r in p if r!='N') for p in H}); L=[rules.by_origin(p) for p in q]; M0=[rules.by_message(p) for p in q]
part1['without_N']=dict(histories=len(q),prefixes=sum(map(len,L)),final_labels=dict(Counter(x[-1] for x in L)),
  final_substituted_for_earlier=dict(prefixes=sum(y!=x[-1] for x in L for y in x),histories=sum(any(y!=x[-1] for y in x) for x in L)),
  extra_corroborated=dict(prefixes=sum(a!=b for x,y in zip(L,M0) for a,b in zip(x,y)),histories=sum(x!=y for x,y in zip(L,M0))))
F=[('copied-error','AC--',0),('delayed-confirmation','AC-B',1),('isolated-error','A---',0),('isolated-real','A---',1),('shared-error','AB--',0),('ordinary','AB--',1),('correction','AWC-RB',1),('disputed','ANB-',1),('training','D---',0)]
M={'first positive report':lambda s:len(rules.messages(s))>=1,'two active messages':lambda s:len(rules.messages(s))>=2,'two active origins':lambda s:len(rules.origins(s))>=2}
def flag(test,line):
    for t in range(1,len(line)+1):
        s=[x for x in line[:t] if x!='-']
        if test(s) and 'N' not in rules.active(s): return t
table=[dict(id=i,timeline=l,outage=bool(o),**{m:flag(f,l) for m,f in M.items()}) for i,l,o in F]; score={}
for m in M:
    both=[r for r in table if r['outage'] and r[m] and r['first positive report']]
    score[m]=dict(false_flags=[r['id'] for r in table if r[m] and not r['outage']],missed=[r['id'] for r in table if not r[m] and r['outage']],delay={r['id']:r[m]-r['first positive report'] for r in both})
same={}
for i,l,o in F: same.setdefault(l,[]).append((i,o))
twins=[[i for i,_ in v] for v in same.values() if len({o for _,o in v})>1]
unlinked=dict(note='same fixtures, copy link C -> A never recorded, so C looks like its own origin',**{'two active origins flags':{i:flag(lambda s:len(rules.origins(s)|(rules.messages(s,{})&{'C'}))>=2,l) for i,l,_ in F if 'C' in l}})
out=dict(informed='Before writing this the author had read 630 histories and 144 extra confirmations in the description of PR #45. All other numbers were unseen.',part1=part1,
  part2=dict(first_flag=table,score=score,identical_observations=twins,any_rule_errs_on_at_least=len(twins),missing_link=unlinked))
json.dump(out,open(os.path.join(here,'results.json'),'w'),indent=1); print(json.dumps(out,indent=1))
