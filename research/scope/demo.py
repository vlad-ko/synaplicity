"""The porch light and a contract, by hand. python3 demo.py"""
from grants import *
def contract(together):
    D=Desk(['owner'],['contracts','mail room','audit']); S=shape; say=lambda w,*b:D.hear((w,sum(k[0]==w for k in D.heard)+1,*b))
    G=[('contracts',S('say','it renews',(),('valid notice',))),('contracts',S('say','invoice',(),('it renews',))),('mail room',S('say','valid notice')),('audit',S('forbid',None,('it renews','address is wrong') if together else (),('it renews','address is wrong','invoice')))]
    for n,(h,sh) in enumerate(G): say('owner',1,f'g{n}',('grant',h,sh,False,1,99),True)
    say('owner',1,None,None,None); say('contracts',1,'r',('rule',(['it renews'],[],['valid notice'])),True); say('contracts',1,'i',('rule',(['invoice'],['it renews'],[])),True); say('contracts',1,None,None,None); say('mail room',1,None,None,None); return D,say
for together in(False,True):
    D,say=contract(together); print('audit may object',"only to 'it renews' and 'address is wrong' together:" if together else 'to anything it reads:',D.ask('invoice',1)); print('   cut:',D.cut('invoice',1))
say('audit',1,'x',('rule',(['clash'],['invoice'],[])),True); say('audit',1,None,None,None); print('audit oversteps:',D.ask('invoice',1))
