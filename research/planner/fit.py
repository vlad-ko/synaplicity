"""Fits the planner's constants on practice cases. python3 fit.py"""
import itertools,sys,time
import numpy as np
from methods import *; from practice import cases; import planner
def timed(f):
    b=9e9
    for _ in range(3): t=time.perf_counter(); f(); b=min(b,time.perf_counter()-t)
    return 1000*b
X=[];Y=[];A=[];B=[]; planner.LIST=dict(base=0,step=1,word=0); planner.SOLVE=dict(base=0,part=1)
for name,dense,m,q in cases(11,sizes=(3,5,7,9,11,13,15,17),each=2):
    Q=Question(Graph(),m,q)
    if Q.clash: continue
    planner.LIST=dict(base=0,step=1,word=0); a,p=planner.estimate(Q); planner.LIST=dict(base=0,step=0,word=1); b,_=planner.estimate(Q)
    if b==float('inf') or a*1e-4+b*1e-6>50: continue
    Y.append(timed(lambda:by_list(Q))); X.append([1,a,b]); B.append(timed(lambda:by_sat(Q))); A.append([1,p])
def fit(X,Y): # least relative error, no negative constants
    X=np.array(X,float); Y=np.array(Y); W=X/Y[:,None]; c=np.linalg.lstsq(W,np.ones(len(Y)),rcond=None)[0]; return c,np.percentile(np.abs(X@c/Y-1),[50,90])
c,e=fit(X,Y); d,f=fit(A,B); print(len(Y),'LIST',c,'relative error',e); print('SOLVE',d,'relative error',f)
