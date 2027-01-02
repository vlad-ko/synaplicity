"""After the freeze: Codex's #80 cases, read from its file, through this engine. python3 codex80.py path/to/cases.json"""
import itertools,json,sys
from relate import *
def main(path):
    ok=n=0; states=flips=bad=0
    for title,worlds,raw,label,least in json.load(open(path)):
        src=sorted({s for _,d,_ in raw for s in d.split()}); rules=[(['world >= 1',f'world <= {len(worlds)}'],[],[],None)]+[([f'has {s}'],[],[],s) for s in src]
        for _,deps,allow in raw: rules.append(([f'world != {i+1}' for i,w in enumerate(worlds) if w not in allow.split()],[f'has {s}' for s in deps.split()],[],None))
        rules=[r for r in rules if r[0]]; Q=Question(Rules(rules)); possible=lambda on:[w for w in worlds if all(w in a.split() for _,d,a in raw if set(d.split())<=on)]
        C,_=Q.conflicts(src); fix=next((f for k in range(len(src)+1) for f in [[c for c in itertools.combinations(src,k) if all(set(c)&set(x) for x in C)]] if f),[]); mine=sorted({s for f in fix for s in f}) if C else []; n+=1; good=(('conflict' if C else 'compatible')==label) and mine==sorted(least); ok+=good
        if not good: print('DIFFERENT',title,C,mine,least)
        for k in range(len(src)+1):
            for c in itertools.combinations(src,k):
                on=set(c); left=possible(on); states+=1
                for i,w in enumerate(worlds): bad+=Q.ask(f'world = {i+1}',on)!=('contradiction' if not left else 'ruled out' if w not in left else 'must' if left==[w] else 'open')
    print(f"{ok} of {n} of Codex's labels match, {states} states checked against its direct scan, {bad} wrong")
    # Its negative control, with the bad mapping as something that can be withdrawn
    R=Rules([(['mara day = 12'],[],[],'Mara'),(['kit day = 19'],[],[],'Kit'),(['mara day = kit day'],[],[],'the calendars mean the same date')]); Q=Question(R); S=[w for w in R.switch]; C=Q.conflicts(S)[0]; on={'Mara','Kit'}
    print('bad mapping:',C,'| withdrawn:',Q.ask('mara day = kit day',on),Q.ask('mara day = 12',on),Q.ask('kit day = 19',on)); return bad or ok!=n or C!=[sorted(S)]
if __name__=='__main__': sys.exit(bool(main(sys.argv[1])))
