"""Fast checks: every explanation method describes the same thing, and every storage layout gives the replayed answer."""
import explain,history
print('ok explanations agree on',explain.agree(),'conclusions')
for kind in('log','status','bynode','lmdb'):
    for job in((1000,100,50,8,1),(1000,100,50,40,1,1)): r=history.run(kind,*job); print('ok',kind,'forks',r['forks'],'hot',r['hot'],r['checked'],'answers match a full replay')
import test_inplace,pins,durable; test_inplace.run(8)
print('ok old pins on deep forks,',len(pins.run(60,1000,50,True)),'methods agree')
for kind in durable.KINDS: r=durable.crash(kind,5); assert not r['lost'] and not r['wrong_after_reopen'],r; w=durable.writers(kind,2,40); assert w['answers_match'],w; print('ok',kind,'survives 5 kills and 2 writers')
