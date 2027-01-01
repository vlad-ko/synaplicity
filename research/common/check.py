"""Every question in every domain: the answer written by hand, the evaluator that lists every world and the symbolic engine must all agree."""
import json,glob,os,sys,time; from kernel import Listed,ask; from symbolic import Symbolic
bad=n=0
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'domains','*.json'))):
    d=json.load(open(f)); L,S=Listed(d),Symbolic(d); t=time.time()
    for q in d['questions']:
        a,b=ask(L,q)['answer'],ask(S,q)['answer']; n+=1
        if not(a==b==q['expect']): bad+=1; print('DIFFERENT',q['id'],q['text'],'| by hand:',q['expect'],'| listed:',a,ask(L,q).get('name',''),'| symbolic:',b)
    print(os.path.basename(f),len(d['questions']),'questions',round(time.time()-t,2),'s')
print(n,'questions,',bad,'disagreements'); sys.exit(bad>0)
