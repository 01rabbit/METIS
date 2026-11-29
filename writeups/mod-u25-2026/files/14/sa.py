import json,random,math,sys
d=json.load(open(sys.argv[1]));m=d['meta'];T=d['tasks'];C=d['constraints']
ids=[t['id'] for t in T];idx={t['id']:i for i,t in enumerate(T)}
opts=[[o for o in t['options'] if o['quality']>=m['quality_min_task']] for t in T]
oy=m['om_years']
def ev(a):
    cost=0;wq=0;fin={}
    for i,t in enumerate(T):
        o=opts[i][a[i]];c=o['cost']*(oy if t['phase']=='om' else 1);cost+=c;wq+=c*o['quality']
    for i,t in enumerate(T):  # tasks in topological order? compute recursively
        pass
    memo={}
    def f(i):
        if i in memo: return memo[i]
        t=T[i];v=max([f(idx[p]) for p in t['prereq']] or [0])+opts[i][a[i]]['duration'];memo[i]=v;return v
    ms=max(f(i) for i in range(len(T)))
    viol=0
    for c in C:
        ia,ib=idx[c['task_a']],idx[c['task_b']]
        oa=opts[ia][a[ia]]['id'];ob=opts[ib][a[ib]]['id']
        if c['type']=='conflict' and oa==c['option_a'] and ob==c['option_b']: viol+=1
        if c['type']=='requires' and oa==c['option_a'] and ob!=c['option_b']: viol+=1
    q=wq/cost
    J=cost+m['lambda_penalty']*max(0,m['quality_min_avg']-q)
    pen=viol*1e4+max(0,ms-m['deadline_months'])*1e4+max(0,cost-m['budget'])*10
    return J,pen,cost,ms,q,viol
best=None
random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 0)
for r in range(30):
    a=[random.randrange(len(o)) for o in opts];cur=ev(a);curs=cur[0]+cur[1];Tm=2000
    for it in range(40000):
        b=a[:];k=random.randrange(len(T));b[k]=random.randrange(len(opts[k]))
        if random.random()<0.3:
            k2=random.randrange(len(T));b[k2]=random.randrange(len(opts[k2]))
        e=ev(b);s=e[0]+e[1]
        if s<curs or random.random()<math.exp((curs-s)/Tm): a,cur,curs=b,e,s
        Tm*=0.9997
    if cur[1]==0 and (best is None or cur[0]<best[0][0]): best=(cur,a[:]);print(r,cur,flush=True)
cur,a=best
json.dump({"assignment":{T[i]['id']:opts[i][a[i]]['id'] for i in range(len(T))}},open(sys.argv[1].replace('input.json','')+'solution.json' if False else '.metis-state/work/u25-14/solution.json','w'))
print('BEST',cur)
