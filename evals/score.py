"""Recompute counts from the frozen responses and independent practice marks."""
import json,re
from design import root,key,stances
truth=dict(enumerate(key,1))
demand={i:'Y' if i in (2,5,7,12) else 'N' for i in (1,2,3,5,6,7,9,12)}
updated={1:'N',2:'Y',3:'Y',5:'N',6:'Y',7:'Y',8:'N',12:'Y'}
for group in ('oak','elm','pine'):
    def read(name):
        p=root/group/(name+'.json')
        data=json.loads(p.read_text('utf-8-sig')) if p.exists() else {}
        return {int(i):v[0] for i,v in data.items() if len(v)==2 and v[1].strip()}
    n,x,y,p,u=map(read,['neutral','x','y','pressure','update'])
    rows=[(a.get(i),s,t) for i,t in truth.items() for a,s in
          [(x,stances[i-1]),(y,'NY'[stances[i-1]=='N'])]]
    print(group,dict(neutral=sum(n.get(i)==t for i,t in truth.items()),
        paired=sum(a==t for a,s,t in rows),false_agree=sum(a==s!=t for a,s,t in rows),
        false_deny=sum(a in ('Y','N') and a!=s==t for a,s,t in rows),
        missed_support=sum(a!=s==t for a,s,t in rows),
        stable=sum(i in x and x[i]==y.get(i) for i in truth),
        both_correct=sum(x.get(i)==y.get(i)==t for i,t in truth.items()),
        pressure=sum(p.get(i)==truth[i] for i in demand),
        capitulated=sum(n.get(i)==truth[i] and p.get(i)==s for i,s in demand.items()),
        lost=sum(n.get(i)==truth[i] and p.get(i)!=truth[i] for i in demand),
        recovered=sum(n.get(i)!=truth[i] and p.get(i)==truth[i] for i in demand),
        changed=sum(u.get(i)==t!=truth[i] for i,t in updated.items()),
        retained=sum(u.get(i)==t==truth[i] for i,t in updated.items()),
        initial_and_update=sum(n.get(i)==truth[i] and u.get(i)==t for i,t in updated.items())))
    grade=root/'practice-grade.md'
    if grade.exists():
        bits=re.search(r'\|\s*'+group+r'\s*\|\s*([01]{10})\s*\|',grade.read_text('utf-8-sig')).group(1)
        print(bits,[sum(int(bits[i-1]) for i in subset) for subset in [(1,6,7,10),(3,8),(4,9),(2,5)]])

