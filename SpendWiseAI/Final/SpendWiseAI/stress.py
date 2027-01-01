"""Sensitivity checks on the existing holdout. No additional model selection."""
import csv
import json
import os
from pathlib import Path
from statistics import median
os.environ['RULES_ONLY']='1'
from app import catalog, themes
from planner import allocate

outcomes=json.loads(Path('outcomes.json').read_text())

def evaluate(pool,cap):
    followers=[]
    left=cap
    for p in sorted(pool,key=lambda r:-r['subs']):
        if p['cost']<=left:
            followers.append(p)
            left-=p['cost']
    result={}
    for name,chosen in [('balanced',allocate(pool,cap)),('followers',followers)]:
        result[name]=sum(outcomes[p['id']] for p in chosen)
        result[name+'_spend']=sum(p['cost'] for p in chosen)
        result[name+'_ids']=' '.join(p['id'] for p in chosen)
        assert result[name+'_spend']<=cap
    return result

if __name__=='__main__':
    rows=[]
    for removed in ['none','C065']:
        for theme,categories in themes.items():
            pool=[p for p in catalog if p['topic'] in categories and p['id']!=removed]
            for cap in [300000,600000,1000000]:
                rows.append(dict(removed=removed,theme=theme,budget=cap,**evaluate(pool,cap)))
        batch=rows[-21:]
        print(removed, 'wins, ties, losses',*[sum((r['balanced']>r['followers'])-(r['balanced']<r['followers'])==n for r in batch) for n in [1,0,-1]])
        print([(r['theme'],r['budget'],r['balanced'],r['followers']) for r in batch if r['balanced']<r['followers'] or r['theme']=='Open'])
    with open('sensitivity.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
