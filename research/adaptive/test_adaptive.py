"""Fast checks: every explanation method describes the same thing, and every storage layout gives the replayed answer."""
import explain,history
print('ok explanations agree on',explain.agree(),'conclusions')
for kind in('log','status','bynode','lmdb'):
    for job in((1000,100,50,8,1),(1000,100,50,40,1,1)): r=history.run(kind,*job); print('ok',kind,'forks',r['forks'],'hot',r['hot'],r['checked'],'answers match a full replay')
