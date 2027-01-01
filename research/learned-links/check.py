"""Fast checks of the promises. python3 check.py"""
import copy,json,math
import numpy as np
from links import *
import answers
rng=np.random.default_rng(5); x=(rng.random((3000,600))<.1).astype(int); y=(rng.random((3000,600))<.1).astype(int)
for bet in(direct,neighbours): r=float((bet(x,y)>=math.log(20)).any(-1).mean()); assert r<=.065,(bet,r)
c=rng.random((200,1))<.3; err=((rng.random((200,4))<.08)|(c&np.array([1,1,0,0],bool))).astype(int); reg=Registry('abcd').learn(err); assert list(reg.links)==['a+b'],reg.links
link=reg.links['a+b']; assert link['kind']=='hypothesis' and link['does_not_say']
seen=dict(a=True,b=True); before=copy.deepcopy(reg.links); got=answers.ask(seen,reg); assert got['established']==answers.ask(seen,Registry('abcd'))['established']=='must' and got['if_true'][0]['answer']=='open' and reg.links==before
assert answers.ask(dict(a=True,c=True),reg)['if_true']==[] # two sources that are not linked
again=Registry('abcd').learn(err); assert again.links==reg.links; old=reg.links['a+b']['id']; reg.learn(err[:150]); assert reg.links['a+b']['id']!=old and reg.version==2
print('ok',json.dumps(got))
