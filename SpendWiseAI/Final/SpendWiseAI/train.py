import csv, json, random
from collections import defaultdict, Counter
import numpy as np
from planner import allocate

topics={'1':'Film','2':'Autos','10':'Music','15':'Pets','17':'Sports','19':'Travel','20':'Gaming','22':'Lifestyle','23':'Comedy','24':'Entertainment','25':'News','26':'Style','27':'Education','28':'Tech','29':'Community'}
groups=defaultdict(list)
for r in csv.DictReader(open('posts.csv')):
    groups[r['creator']].append(r)
cut='2024-12-03'
parts=[[],[],[]]
catalog=[]
future={}
weeks=[defaultdict(list),defaultdict(list)]
for key,rows in groups.items():
    rows.sort(key=lambda r:r['start'])
    for row in rows:
        t=row['end']
        if '2024-11-19'<=t<cut:
            weeks[int(t>='2024-11-26')][row['topic']].append(int(row['views']))
        hist=[int(x['views']) for x in rows if x['end']<row['start']]
        if len(hist)<3:
            continue
        part=0 if t<'2024-11-29' else 1 if row['start']>='2024-11-29' and t<cut else 2 if row['start']>=cut else None
        if part is not None:
            parts[part].append(hist[-3:]+[int(row['views'])])
    past=[x for x in rows if x['end']<cut]
    later=[x for x in rows if x['start']>=cut]
    if len(past)<3 or not later:
        continue
    cat=Counter(x['topic'] for x in past).most_common(1)[0][0]
    if cat not in topics:
        continue
    cid=f'C{len(catalog)+1:03}'
    h=[int(x['views']) for x in past[-3:]]
    subs=int(past[-1]['subs'])
    price=1000*round(55+min(245,subs**.5/7))
    catalog.append(dict(id=cid,topic=topics[cat],history=h,subs=subs,cost=price,
                        flag=max(h)>5*max(1,min(h))))
    future[cid]=int(later[0]['views'])

def features(h):
    x=np.log1p(h)
    return np.column_stack((np.ones(len(x)),x,np.sort(x,axis=1)))

train,cal,test=map(np.array,parts)
weights=np.linalg.lstsq(features(train[:,:3]),np.log1p(train[:,3]),rcond=None)[0]
def predict(x):
    return features(x[:,:3])@weights
q=float(np.quantile(abs(predict(cal)-np.log1p(cal[:,3])),.8,method='higher'))
p=predict(test)
y=test[:,3]
v=np.maximum(0,np.expm1(p)).round().astype(int)
def mae(z):
    return round(np.mean(abs(y-z)).item())
stats=dict(sizes=list(map(len,parts)),model=mae(v),mean=mae(test[:,:3].mean(axis=1)),
           coverage=round(100*np.mean(abs(p-np.log1p(y))<=q).item(),2),
           medianWidth=round(np.median(np.exp(p+q)-np.exp(p-q)).item()))
rng=random.Random(27)
sample=[]
for i in rng.sample(range(len(y)),100):
    h=test[i,:3].tolist()
    options=[round(sum(h)/3*k) for k in (.25,.5,1,1.5,2)]
    rng.shuffle(options)
    sample.append(dict(history=h,options=options,pred=int(v[i]),actual=int(y[i])))
json.dump(sample,open('sample.json','w'))
for item in catalog:
    z=predict(np.array([item['history']]))[0]
    a,b=[np.median(w[k]) if w[k] else 0 for w in weeks for k in [next(k for k,vv in topics.items() if vv==item['topic'])]]
    item.update(pred=max(0,round(np.expm1(z))),low=max(0,round(np.expm1(z-q))),high=round(np.expm1(z+q)),
                trend=round(float(np.clip(100*(b-a)/(a+1),-10,10))))
for name,basket in [('planner',allocate(catalog,1000000)),('followers',sorted(catalog,key=lambda r:-r['subs']))]:
    cost=views=0
    picks=[]
    for r in basket:
        if cost+r['cost']<=1000000:
            cost+=r['cost']
            views+=future[r['id']]
            picks.append(r['id'])
    stats[name]=dict(cost=cost,views=views,picks=picks)
print(stats,Counter(r['topic'] for r in catalog))
for name,data in [('model',dict(weights=weights.tolist(),radius=q)),('metrics',stats),('catalog',catalog),('outcomes',future)]:
    json.dump(data,open(name+'.json','w'),indent=2)

