"""Three public investigations, replayed in the order things became known.
basis: 'documented' = the source states it. 'inferred' = it follows from a documented fact by reasoning the source does not spell out.
'assumed' = introduced while encoding. known = when responders could have used it, in minutes from the case's start.
time: 'sourced' or 'estimated'. learned_from: the action whose result this record reports. It must follow that action in the log."""
import json,sys
class C:
    def __init__(s,name,title,start,url): s.d=dict(name=name,title=title,start=start,sources=url,unknowns=[],introduced={},about={},branches={'main':None},log=[])
    def u(s,t,**names):
        for n,a in names.items(): s.d['unknowns'].append(n); s.d['introduced'][n]=t; s.d['about'][n]=a
    def add(s,kind,id,k,basis,note,**x): s.d['log'].append(dict(id=id,kind=kind,known=k,basis=basis,note=note,**x))
    def e(s,id,k,basis,says,note,**x): s.add('evidence',id,k,basis,note,says=says,**x)
    def r(s,id,k,concl,when,note,basis='assumed',**x): s.add('rule',id,k,basis,note,when=when,**{'for':concl},**x)
    def w(s,id,k,target,basis,note,**x): s.add('withdraw',id,k,basis,note,target=target,**x)
    def dec(s,id,k,concl,note,basis='documented',**x): s.add('decision',id,k,basis,note,**{'basis_conclusion':concl},**x)
    def fork(s,b): s.d['branches'][b]=['main',len(s.d['log'])]
N=lambda x:['not',x]; I=lambda a,b:['implies',a,b]; O=lambda *a:['or',*a]; A=lambda *a:['and',*a]; IFF=lambda a,b:['iff',a,b]

def aws():
    c=C('aws','AWS us-east-1, 19 to 20 October 2025','23:48 PDT, 19 October',['https://aws.amazon.com/message/101925/'])
    c.u(-1,ddb_err='DynamoDB API failing',dns_bad='DynamoDB DNS record wrong',ddb_internal='fault inside DynamoDB',net_fault='regional network fault',ddb_unlisted='some other cause of DynamoDB errors',
        lambda1='Lambda failing, first phase',sts1='STS failing, first phase',signin1='console sign-in failing',connect1='Connect failing, first phase',redshift1='Redshift failing',
        lambda1_own='Lambda has its own fault',sts1_own='STS has its own fault',signin1_own='sign-in has its own fault',connect1_own='Connect has its own fault',redshift1_own='Redshift has its own fault')
    c.e('why-dynamodb',-1,'assumed',IFF('ddb_err',O('dns_bad','ddb_internal','net_fault','ddb_unlisted')),'Candidate causes, kept open with an unlisted one')
    for s in('lambda1','sts1','signin1','connect1','redshift1'): c.e('dep-'+s,-1,'assumed',I(s,O('ddb_err',s+'_own')),'The report documents the dependency. That responders had it in mind at the start is assumed')
    c.e('redshift-errors',-1,'documented','redshift1','Redshift API errors from 23:47'); c.e('dynamodb-errors',0,'documented','ddb_err','DynamoDB error rates rise at 23:48')
    for s,k in(('lambda1',3),('sts1',3),('signin1',3),('connect1',8)): c.e(s+'-errors',k,'documented',s,'Service errors begin')
    c.r('q-dns',0,'dns-broke-dynamodb',['dns_bad','ddb_err'],'Question asked of the store')
    c.r('q-common',0,'dynamodb-explains-all',['ddb_err']+['!'+s+'_own' for s in('lambda1','sts1','signin1','connect1','redshift1')],'No service needs a fault of its own')
    c.e('dns-identified',50,'documented','dns_bad','00:38, engineers identify the DNS state as the source')
    c.e('sts-recovers',91,'inferred',N('sts1_own'),'01:19, STS recovers once internal endpoints return')
    c.e('signin-recovers',97,'inferred',N('signin1_own'),'01:25, sign-in recovers with the endpoints')
    c.e('redshift-recovers',153,'inferred',N('redshift1_own'),'02:21, Redshift queries work again. The report later adds a separate Redshift defect affecting other Regions')
    c.u(156,sqs_stuck='Lambda queue polling stuck after recovery'); c.e('lambda-recovers',156,'inferred',N('lambda1_own'),'02:24, Lambda operations recover'); c.e('polling-stuck',156,'documented','sqs_stuck','Queue polling stays impaired')
    c.u(157,ec2_err='EC2 launches failing',leases_lost='host leases expired',lease_overload='lease manager overloaded',real_shortage='EC2 really is out of capacity',literal='the insufficient-capacity message means what it says',ec2_unlisted='some other cause of launch failures')
    c.e('dns-restored',157,'inferred',A(N('ddb_internal'),N('net_fault'),N('ddb_unlisted')),'02:25, restoring DNS restores DynamoDB, so no second cause is needed')
    c.e('why-ec2',157,'assumed',IFF('ec2_err',O('leases_lost','real_shortage','ec2_unlisted')),'Candidate causes'); c.e('launch-errors',157,'documented','ec2_err','Launches fail from 02:25')
    c.e('capacity-message',157,'documented',I('literal','real_shortage'),'The API returned insufficient capacity errors'); c.e('lease-origin',157,'assumed',I('leases_lost','ddb_err'),'Leases expire when state checks against DynamoDB fail. Documented mechanism, assumed known now')
    c.e('overload-needs-loss',157,'assumed',I('lease_overload','leases_lost'),'Overload arises from re-establishing leases')
    c.r('q-leases',157,'leases-block-launches',['leases_lost','lease_overload'],'Question asked of the store')
    c.dec('restart-lease-managers',266,'leases-block-launches','04:14, throttling and selective restarts')
    c.e('overload-recognised',266,'inferred','lease_overload','Read back from the 04:14 action. The report gives no time for the diagnosis, so it cannot count as a reason for acting',learned_from='restart-lease-managers')
    c.e('connect-recovers',312,'inferred',N('connect1_own'),'05:00, remaining Connect errors end')
    c.u(340,backlog='network configuration backlog',backlog_other='backlog has another cause'); c.e('launches-succeed',340,'inferred',A(N('real_shortage'),N('ec2_unlisted')),'05:28, launches succeed once leases return')
    c.e('why-backlog',340,'assumed',I('backlog',O('leases_lost','backlog_other')),'Documented mechanism, assumed known now')
    c.u(342,nlb_err='load balancer connection errors',flapping='health checks alternate on half-configured instances',nlb_own='fault in the load balancers',targets_bad='targets really unhealthy',nlb_unlisted='some other load balancer cause',ddb_again='DynamoDB failing again')
    c.e('why-nlb',342,'assumed',IFF('nlb_err',O('flapping','nlb_own','targets_bad','nlb_unlisted','ddb_again')),'Candidate causes'); c.e('nlb-errors',342,'documented','nlb_err','05:30, connection errors begin')
    c.e('flapping-needs-backlog',342,'assumed',I('flapping','backlog'),'Documented mechanism, assumed known now'); c.r('q-flap',342,'health-checks-cause-errors',['flapping','nlb_err'],'Question asked of the store')
    c.e('backlog-seen',393,'documented','backlog','06:21, propagation latency rises'); c.e('flapping-detected',424,'documented','flapping','06:52, monitoring detects the health check problem')
    c.u(436,lambda3='Lambda failing again',lambda3_own='Lambda has a new fault',connect3='Connect failing again',connect3_own='Connect has a new fault',sts3='STS failing again',sts3_own='STS has a new fault')
    for s,k in(('lambda3',436),('connect3',436),('sts3',523)): c.e('dep-'+s,436,'assumed',I(s,O('nlb_err','ddb_again',s+'_own')),'Either known outage, or a new fault'); c.e(s+'-errors',k,'documented',s,'Errors return')
    c.r('q-chain',436,'one-chain-from-dns',['dns_bad','leases_lost','backlog','flapping','!backlog_other','!ddb_again','!nlb_own','!lambda3_own','!connect3_own','!sts3_own'],'Everything traces back to the DNS fault')
    c.dec('disable-failover',588,'health-checks-cause-errors','09:36, automatic health check failover disabled'); c.e('nlb-recovers',588,'inferred',A(N('nlb_own'),N('targets_bad'),N('nlb_unlisted'),N('ddb_again')),'09:36, errors stop when failover is disabled',learned_from='disable-failover')
    c.e('sts-recovers-again',611,'inferred',N('sts3_own'),'09:59, STS returns with the load balancers'); c.e('lambda-recovers-again',699,'inferred',N('lambda3_own'),'11:27, capacity restored'); c.e('connect-recovers-again',812,'inferred',N('connect3_own'),'13:20, Connect restored as Lambda recovers')
    c.u(9999,race='race between DNS automation workers',operator='operator changed DNS',dns_unlisted='some other DNS cause'); c.e('why-dns',9999,'assumed',I('dns_bad',O('race','operator','dns_unlisted')),'Candidate causes'); c.e('report-race',9999,'documented',A('race',N('operator'),N('dns_unlisted')),'The published summary. It gives no time for when this was understood')
    c.e('report-chain',9999,'documented',N('backlog_other'),'The published summary attributes the backlog to delayed lease recovery'); return c

def cloudflare():
    c=C('cloudflare','Cloudflare, 18 November 2025','11:00 UTC',['https://blog.cloudflare.com/18-november-2025-outage/'])
    c.u(28,proxy_err='core proxy returning errors',ddos='large attack under way',proxy_fault='fault in the core proxy',kv_fault='Workers KV has its own fault',unlisted='some other cause',kv_err='Workers KV failing',access_err='Access failing',turnstile_err='Turnstile failing',login_err='dashboard login failing')
    c.e('why-proxy',28,'assumed',IFF('proxy_err',O('ddos','proxy_fault','unlisted')),'Candidate causes. The early theory that KV broke customer traffic is kept separately')
    c.e('http-errors',28,'documented',O('proxy_err','kv_fault'),'11:28, first errors on customer traffic'); c.e('dep-kv',28,'assumed',I('kv_err',O('proxy_err','kv_fault')),'KV sits behind the core proxy')
    c.e('dep-access',28,'assumed',I('access_err',O('proxy_err','kv_err')),'Documented dependency'); c.e('dep-turnstile',28,'assumed',I('turnstile_err','proxy_err'),'Documented dependency'); c.e('dep-login',28,'assumed',I('login_err',O('turnstile_err','kv_err')),'Documented dependency')
    c.e('login-failing',30,'documented','login_err','Dashboard logins fail from 11:30'); c.e('kv-errors',35,'documented','kv_err','KV seen as degraded when the incident call opens'); c.e('access-errors',35,'documented','access_err','Widespread authentication failures')
    c.r('q-kv',32,'kv-is-the-cause',['kv_fault'],'The first working theory'); c.r('q-attack',35,'attack-is-the-cause',['ddos'],'The second working theory'); c.r('q-proxy',35,'proxy-is-the-common-cause',['proxy_err','!kv_fault'],'Question asked of the store')
    c.dec('repair-kv',35,'kv-is-the-cause','11:32 to 13:05, traffic changes and account limits aimed at KV')
    c.u(40,status_down='external status page down',status_attacked='status page attacked',status_chance='status page failed by chance',on_off='errors come and go',attack_waves='attack arrives in waves',mixed_config='good and bad configuration alternate',on_off_other='errors vary for another reason')
    t='The post places this in the early investigation without a time. 11:40 is assumed'
    c.e('status-page',40,'documented','status_down',t); c.e('why-status',40,'assumed',I('status_down',O('status_attacked','status_chance')),'Candidate causes'); c.e('same-attacker',40,'assumed',I('status_attacked','ddos'),'An attack on the status page would be the same attack')
    c.e('fluctuation',40,'documented','on_off',t); c.e('why-fluctuation',40,'assumed',I('on_off',O(A('ddos','attack_waves'),A('proxy_fault','mixed_config'),'on_off_other')),'Candidate explanations')
    c.e('turnstile-errors',60,'documented','turnstile_err','Turnstile fails to load. Time assumed')
    c.dec('bypass',125,'proxy-is-the-common-cause','13:05, bypass deployed'); c.e('bypass-works',125,'inferred',A(N('kv_fault'),'proxy_err'),'13:05, KV and Access recover when routed around the core proxy. The source gives one time for both, so placing the result second is assumed',learned_from='bypass')
    c.u(157,bad_file='bot management file broke the proxy',other_module='another proxy module at fault',db_change='database permission change altered the file',file_other='file is bad for another reason')
    c.e('why-fault',157,'assumed',I('proxy_fault',O('bad_file','other_module')),'Candidate causes'); c.e('file-breaks-proxy',157,'assumed',I('bad_file','proxy_fault'),'A bad file is a proxy fault'); c.e('why-file',157,'assumed',I('bad_file',O('db_change','file_other')),'Candidate causes')
    c.e('file-identified',157,'documented','bad_file','13:37, team confident the file is the trigger'); c.r('q-file',157,'file-is-the-cause',['bad_file','!ddos','!other_module','!unlisted'],'Question asked of the store'); c.dec('roll-back-file',157,'file-is-the-cause','13:37, rollback begins')
    c.e('old-file-test',204,'inferred',N('other_module'),'14:24, a test with the old file succeeds',learned_from='roll-back-file'); c.e('good-file-deployed',210,'inferred',A(N('ddos'),N('unlisted')),'14:30, most traffic recovers with a correct file')
    c.e('report-cause',1000,'documented',A('db_change',N('file_other'),N('ddos')),'Published post, same day'); c.e('report-status',1000,'documented',A('status_chance',N('status_attacked')),'Published post: the status page was a coincidence'); c.e('report-waves',1000,'documented',A('mixed_config',N('on_off_other')),'Published post: files alternated during a gradual rollout')
    return c

def hawaii():
    D=1440
    c=C('hawaii','Hawaii false missile alert, 13 January 2018','08:00 HST, 13 January',['https://docs.fcc.gov/public/attachments/DOC-348923A2.pdf','https://fortune.com/2018/01/13/hawaii-false-missile-alert/','https://www.thegazette.com/?p=120775','https://www.staradvertiser.com/?p=731454'])
    c.u(5,launch='a missile was launched',drill='a drill was running',alert_sent='live alert sent',rec_exercise='recording said exercise',rec_not_drill='recording said this is not a drill')
    c.e('alert',7,'documented','alert_sent','08:07, live alert transmitted'); c.e('no-launch',10,'documented',N('launch'),'08:10, Pacific Command told there was no launch')
    c.u(10,slip='officer chose the live option by accident',meant_live='officer meant to send a live alert',thought_real='officer believed the threat was real',malice='officer sent it knowing it was a drill',unlisted='some other explanation')
    c.e('why-sent',10,'assumed',['one','slip','meant_live','unlisted'],'Candidate explanations'); c.e('why-meant',10,'assumed',IFF('meant_live',['one','thought_real','malice']) ,'Meaning to send it has two readings'); c.e('no-belief-otherwise',10,'assumed',I('thought_real','meant_live'),'Keeps the readings separate')
    c.r('q-slip',10,'wrong-button',['slip'],'The first public explanation'); c.r('q-real',10,'believed-it-was-real',['thought_real'],'The later explanation')
    c.fork('public'); c.fork('investigators'); P=dict(branch='public'); Q=dict(branch='investigators')
    c.u(73,official_ok='the first official account is accurate')
    c.dec('public-explanation',73,'wrong-button','Officials give the first explanation',**P)
    c.e('governor-account',73,'documented',I('official_ok',A('slip','drill')),'About 09:13 HST, governor says an employee pushed the wrong button',learned_from='public-explanation',**P); c.e('trust-official',73,'assumed','official_ok','AUDIENCE ASSUMPTION. The public takes the only account it has at face value. No source says so',learned_from='public-explanation',**P)
    c.u(90,others_right='the other officers report accurately',heard_ex='officer heard exercise',heard_not='officer heard this is not a drill')
    c.e('drill-known',90,'documented','drill','Agency staff knew a drill had been run. Time assumed',**Q); c.e('i-recording',90,'documented',A('rec_exercise','rec_not_drill'),'Contents of the recording. Time assumed',**Q)
    for b,pre in((P,'p-'),(Q,'i-')):
        t0=17*D if pre=='p-' else 2*D; w='30 January, reports published' if pre=='p-' else 'About 15 January, two days after, investigator receives the written statement'
        c.u(2*D,statement_ok='the officer’s written statement is accurate') if 'statement_ok' not in c.d['unknowns'] else None
        c.e(pre+'statement',t0,'documented',I('statement_ok',A('heard_not',N('heard_ex'),'thought_real')),w,**b)
        c.e(pre+'hearing',t0,'assumed',I(A('heard_ex','thought_real'),'unlisted'),'Someone who heard exercise would not think it real',**b); c.e(pre+'hears-what-played',t0,'assumed',A(I('heard_ex','rec_exercise'),I('heard_not','rec_not_drill')),'You can only hear what was played',**b)
    c.e('p-recording',17*D,'documented',A('drill','rec_exercise','rec_not_drill'),'30 January, FCC presentation',**P); c.e('p-others',17*D,'documented',I('others_right','rec_exercise'),'Other officers heard exercise and knew it was a drill',**P)
    c.e('i-others',12*D,'documented',I('others_right','rec_exercise'),'Colleagues’ accounts gathered in the inquiry. Time assumed',**Q)
    c.w('official-account-falls',17*D,'trust-official','inferred','30 January, reports contradict the first explanation',**P)
    for b,pre in((P,'p-'),(Q,'i-')): c.e(pre+'not-a-slip',17*D,'documented',N('slip'),'30 January, FCC and state findings: not an accidental choice',**b)
    for b,pre in((P,'p-'),(Q,'i-')): c.e(pre+'fcc-final',87*D,'documented','thought_real','April 2018, FCC final report states the employee believed the threat was real',**b)
    return c
ALL=dict(aws=aws,cloudflare=cloudflare,hawaii=hawaii)
# A time is 'sourced' only when the source gives it for that disclosure. Records the encoder added are always 'estimated'.
ESTIMATED={'status-page','fluctuation','turnstile-errors','governor-account','drill-known','i-recording','i-statement','i-others','report-race','report-chain','report-cause','report-status','report-waves',
  'overload-recognised'}
def build(name):
    d=ALL[name]().d
    for r in d['log']:
        r['tag']=r.pop('basis'); r['time']='estimated' if r['tag']=='assumed' or r['id'] in ESTIMATED else 'sourced'
        if r['kind']=='decision': r['basis']=r.pop('basis_conclusion')
    from case import load
    c=load(d); at={r['id']:r['revision'] for r in c['log']}
    for r in c['log']: assert at.get(r.get('learned_from'),0)<r['revision'],(r['id'],'recorded before the action it was learned from')
    return c
if __name__=='__main__':
    from collections import Counter
    for n in ALL:
        c=build(n); json.dump(c,open(f'cases/{n}.json','w'),indent=1,ensure_ascii=False); print(n,len(c['unknowns']),'unknowns',len(c['log']),'records',dict(Counter(r['tag'] for r in c['log'] if r['kind']=='evidence')),'evidence')
