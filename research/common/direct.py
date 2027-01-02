"""The four domains written as ordinary simulations, by hand, sharing nothing with the kernel. Random worlds and random changes must match name by name."""
import json,os,random,sys
from kernel import Listed
H=os.path.dirname(os.path.abspath(__file__))
def warning(u,wait=1,silent_from=None):
    out=[]; siren=fear=False
    for minute in range(6):
        feed=u['threat'] or u['drill']; radar=u['threat'] or u['fault']; third=feed if u['copy3'] else radar; recalled=u['drill'] and minute>=3
        if minute:
            siren=siren or (feed and third and minute>=wait and not recalled)
            if silent_from is not None and minute>=silent_from: siren=False
            fear=fear or siren
        out.append(dict(screen1=feed,screen3=third,recalled=recalled,siren=siren,fear=fear,origins=int(feed or (third and u['copy3']))+int(third and not u['copy3'])))
    return out
def service(u,rollback=99,cut=0):
    out=[]; q=0; down=False
    for minute in range(7):
        retries=0
        if minute:
            retries=(2-(cut if minute>=rollback else 0)) if q>3 else 0; served=1 if u['bad'] and minute<rollback else 4; q=max(0,q+3+retries-served); down=down or q>6
        out.append(dict(queue=q,retries=retries,outage=down,probe=not u['muted'] and q>3))
    return out
def conversation(u,explained=False):
    heard=u['heard'] or explained; out=[]
    for m in range(3): line=(u['wants'] and u['custom']) or u['kind']; out.append(dict(line=line,coming=bool(m and line and heard and u['custom']),memory='never heard of it' if not heard else 'it meant tea' if u['custom'] else 'it meant nothing'))
    return out
def grappling(u,shift=0,when=1):
    out=[]; hip=u['hip0']; lean=0; swept=False; posted=False; felt=hip>=10
    for m in range(6):
        if m:
            if m==when: hip=u['hip0']+shift
            posted=u['post-heavy'] if felt else u['post-light']; lean=0 if posted else min(6,lean+2); felt=hip>=10; swept=swept or (m==4 and lean>=4 and felt)
        out.append(dict(hip=hip,heavy=felt,posted=posted,lean=lean,swept=swept))
    return out
def changes(name,g):
    """The same change in the words of each side."""
    if name=='warning':
        if g.random()<.5: w=g.randint(1,5); return dict(wait=w),{'from':1,'set':{'siren':['or',['was','siren'],['and','screen1','screen2','screen3',['<=',w,'minute'],['not','recalled']]]}}
        t=g.randint(1,5); return dict(silent_from=t),{'from':t,'set':{'siren':False}}
    if name=='service': t,c=g.randint(1,6),g.randint(0,2); return dict(rollback=t,cut=c),{'from':t,'set':{'rolled':True,'retries':['if',['<',3,['was','queue']],2-c,0]}}
    if name=='conversation': return dict(explained=True),{'from':0,'set':{'heard':True}}
    t,x=g.randint(1,5),g.randint(0,6); return dict(shift=x,when=t),{'from':t,'set':{'hip':['+','hip0',x]}}
if __name__=='__main__':
    n=0; g=random.Random(7)
    for name,sim in dict(warning=warning,service=service,conversation=conversation,grappling=grappling).items():
        L=Listed(json.load(open(f'{H}/domains/{name}.json')))
        for _ in range(40):
            kw,ch=changes(name,g)
            for u,a,b in L.worlds(ch):
                for v,w in((a,sim(u)),(b,sim(u,**kw))):
                    for t,row in enumerate(w):
                        for k,x in row.items(): assert v[k,t]==x,(name,kw,u,k,t,v[k,t],x); n+=1
    print('ok',n,'values from four plain simulations match the kernel, with and without a change')
