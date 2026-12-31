"""The 20-unknown incident. Fictional. Times are hours after the first alert; known times run to day 4."""
import json
U=['deploy_bad','db_lock','cache_stampede','network_loss','flag_change','cert_expired','noisy_neighbor','traffic_spike',
   'db_slow','cache_cold','pool_exhausted','checkout_down','rollback_helped',
   'clock_ok','probe_ok','tracer_ok','oncall_ok','synthetic_ok','deploy_before_errors','errors_before_rollback']
E=lambda i,k,s,o=None,**x:dict(id=i,kind='evidence',known=k,occurred=o,says=s,**x)
R=lambda i,k,f,*w,**x:dict(id=i,kind='rule',known=k,**{'for':f},when=list(w),**x)
X=lambda i,k,t,**x:dict(id=i,kind='withdraw',known=k,target=t,**x)
log=[
 # What the team accepts about how the system behaves. Claims, not discovered causes.
 E('runbook-db',0,['iff','db_slow',['or','db_lock','noisy_neighbor']]),
 E('runbook-cache',0,['iff','cache_cold',['or','cache_stampede','flag_change']]),
 E('runbook-pool',0,['implies','pool_exhausted',['or','db_slow','traffic_spike','deploy_bad']]),
 E('runbook-checkout',0,['implies','checkout_down',['or','pool_exhausted','network_loss','cert_expired',['and','cache_cold','traffic_spike']]]),
 E('single-trigger',0,['one','deploy_bad','db_lock','cache_stampede','network_loss','flag_change','cert_expired','noisy_neighbor','traffic_spike']),
 # First day.
 E('synthetic-alert',1,['implies','synthetic_ok','checkout_down'],0),
 E('support-tickets',1,'checkout_down',0),
 E('synthetic-check',1,'synthetic_ok',0),
 E('trace-pool',2,['implies','tracer_ok','pool_exhausted'],0),
 E('tracer-check',2,'tracer_ok',1),
 E('trace-order',2,['implies',['and','clock_ok','tracer_ok'],'deploy_before_errors'],0),
 E('clock-assumed',2,'clock_ok',0),
 E('probe-db',2,['implies','probe_ok',['not','db_slow']],1),
 E('probe-check',2,'probe_ok',1),
 R('r-down-a',2,'checkout-was-down','checkout_down','@synthetic-alert'),
 R('r-down-b',2,'checkout-was-down','checkout_down','@support-tickets'),
 R('r-cause-a',2,'deploy-caused-it','deploy_bad','deploy_before_errors','pool_exhausted'),
 E('spike-ruled-out',3,['not','traffic_spike'],0),
 R('r-roll',3,'rollback-justified','=checkout-was-down','=deploy-caused-it'),
 dict(id='rollback',kind='decision',known=3,basis='rollback-justified'),
 E('oncall-note',5,['implies','oncall_ok',['and','rollback_helped','errors_before_rollback']],4),
 E('rollback-effect',5,['implies','rollback_helped',['or','deploy_bad','flag_change']],4),
 # Day 3: the collector clock was wrong. Day 4: an independent record, then the audit is partly retracted.
 X('clock-retracted',72,'clock-assumed'),
 E('clock-audit',72,['not','clock_ok'],-6),
 X('order-retracted',72,'trace-order'),
 X('probe-retracted',80,'probe-check'),
 E('ci-record',90,'deploy_before_errors',-1),
 X('probe-restored',96,'probe-retracted'),
 # Two agents continue separately from revision 26 (after the probe was retracted).
 E('a-lock-log',100,'db_lock',0,branch='agent-a'),
 R('a-cause',100,'database-caused-it','db_lock','db_slow',branch='agent-a'),
 E('b-oncall-ok',100,'oncall_ok',4,branch='agent-b'),
 E('b-no-flag',101,['not','flag_change'],0,branch='agent-b'),
 E('b-ci',102,'deploy_before_errors',-1,branch='agent-b'),
]
case=dict(unknowns=U,branches={'main':None,'agent-a':['main',26],'agent-b':['main',26]},log=log)
if __name__=='__main__':
    json.dump(case,open('incident.json','w'),indent=1); print(len(U),len(log),[ (i,r['id']) for i,r in enumerate(log,1) if r['id'] in('probe-retracted','ci-record')])
