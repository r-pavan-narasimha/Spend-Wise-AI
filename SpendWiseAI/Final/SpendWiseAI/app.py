import json, re, os, math
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from planner import allocate

ROOT=Path(__file__).parent
catalog=json.loads((ROOT/'catalog.json').read_text())
model=json.loads((ROOT/'model.json').read_text())
app=FastAPI(title='SpendWise AI')
themes={
 'Beauty':['Style','Lifestyle'],'Gaming':['Gaming','Tech'],'Fitness':['Sports','Lifestyle'],
 'Learning':['Education','Tech'],'Entertainment':['Film','Entertainment','Comedy','Music'],
 'Mobility':['Autos','Tech'],'Open':sorted(set(p['topic'] for p in catalog))
}
phrases=['sunscreen skincare beauty fashion makeup lifestyle products','gaming video games headsets console esports',
         'training sport fitness running shoes protein outdoor exercise','education courses coding study student learning app',
         'cinema comedy songs concerts movies entertainment music','cars vehicles bikes automobiles',
         'general campaign all categories any creator',
         'avoid risk cautious conservative only dependable creators safer plan',
         'aggressive maximize reach accept risk','balanced default strategy',
         'why did you leave out this creator explain the choice','include require add this creator',
         'remove drop exclude this creator']
encoder=None
if os.getenv('RULES_ONLY')!='1':
    import torch
    from sentence_transformers import SentenceTransformer
    torch.set_num_threads(3)
    encoder=SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2',device='cpu')
    prototypes=encoder.encode(phrases,normalize_embeddings=True)

class Request(BaseModel):
    messages:list[str]=Field(min_length=1,max_length=30)

def parse(messages):
    theme,mode,budget='Open','balanced',1000000
    pinned,excluded=set(),set()
    target=None
    for index,raw in enumerate(messages):
        t=raw.lower().replace(',','').strip()
        if not t or len(t)>500:
            raise ValueError('Use 1–500 characters per message.')
        scores=encoder.encode(t,normalize_embeddings=True)@prototypes.T if encoder else None
        target=None
        match=re.search(r'(?<![\w.-])(\d+(?:\.\d+)?)\s*(lakhs?|lacs?|l|k|crores?)\b|(?<![\w.-])(\d{4,9})\b',t)
        if re.search(r'[-−]\s*₹?\s*\d',t):
            raise ValueError('Enter a positive budget.')
        if match:
            unit=(match[2] or '')[:1]
            amount=int(float(match[1] or match[3])*{'l':100000,'k':1000,'c':10000000,'':1}[unit])
            if re.search(r'(cut|reduce|lower|decrease)\s+(?:the )?(?:budget )?by|less\b',t):
                budget-=amount
            elif re.search(r'(increase|raise|boost)\s+(?:the )?(?:budget )?by|more money',t):
                budget+=amount
            else:
                budget=amount
            if not 1000<=budget<=10000000:
                raise ValueError('Budget must be between ₹1,000 and ₹1 crore.')
        elif re.search(r'(cut|reduce|lower|decrease|raise|increase).*?\d+\s*%',t):
            percent=int(re.search(r'(\d+)\s*%',t)[1])
            budget=budget*(100+(percent if re.search('raise|increase',t) else -percent))//100
        elif 'double' in t:
            budget=min(10000000,budget*2)
        elif 'half' in t:
            budget//=2
        elif re.search(r'₹\s*\d|budget.*\d',t):
            raise ValueError('Use a budget such as ₹600000 or 6 lakh.')
        if not 1000<=budget<=10000000:
            raise ValueError('Budget must be between ₹1,000 and ₹1 crore.')
        ids=re.findall(r'\bc\d{3}\b',t)
        if not ids:
            if scores is not None and (index==0 or max(scores[:7])>.44):
                theme=list(themes)[int(scores[:7].argmax())] if max(scores[:7])>.18 else 'Open'
            for label,pattern in zip(themes,['sunscreen|beauty|skincare|fashion','gaming|esports','fitness|sport|running','education|learning|course','movies|music|film','cars|automobile','all categories|open pool']):
                if re.search(pattern,t):
                    theme=label
                    break
        if scores is not None and max(scores[7:10])>.4:
            mode=['safe','reach','balanced'][int(scores[7:10].argmax())]
        if re.search('avoid.*risk|safe|conservative|low risk|no flags',t):
            mode='safe'
        elif 'aggressive' in t:
            mode='reach'
        elif 'balanced' in t:
            mode='balanced'
        for cid in ids:
            cid=cid.upper()
            action=int(scores[10:].argmax()) if scores is not None else 0
            if re.search('why|explain|compare',t):
                action=0
            elif re.search('exclude|remove|drop|avoid c|without',t):
                action=2
            elif re.search('add|include|pin|require',t):
                action=1
            if action==0:
                target=cid
            else:
                pinned.discard(cid)
                excluded.discard(cid)
                (pinned if action==1 else excluded).add(cid)
    return theme,mode,budget,pinned,excluded,target

def forecast(p):
    h=[math.log1p(x) for x in p['history']]
    z=sum(x*w for x,w in zip([1,*h,*sorted(h)],model['weights']))
    return dict(p,pred=max(0,round(math.expm1(z))))

@app.post('/plan')
def plan(req:Request):
    try:
        theme,mode,budget,pins,blocked,target=parse(req.messages)
        pool=[forecast(p) for p in catalog if p['topic'] in themes[theme]]
        if (pins|blocked|({target} if target else set()))-{p['id'] for p in pool}:
            raise ValueError('That creator is outside this pool. Try Open pool or undo an earlier constraint.')
        picks=allocate(pool,budget,mode,blocked,pins)
        total=sum(p['pred'] for p in picks)
        spend=sum(p['cost'] for p in picks)
        other=sorted([p for p in pool if p not in picks],key=lambda p:-p['pred'])
        reason=f'I picked {len(picks)} posts across {len(set(p["topic"] for p in picks))} categories. '
        flags=sum(p['flag'] for p in picks)
        reason+= f'{flags} need review because recent views varied more than fivefold.' if flags else 'None of the selected channels triggered the volatility check.'
        if not picks:
            reason='No eligible post fits. Raise the budget, undo exclusions or open the pool.'
        switch=None
        if target:
            p=next(p for p in pool if p['id']==target)
            if p in picks:
                alt=allocate(pool,budget,mode,blocked|{target},pins-{target})
                change='Removing'
            elif target in blocked or (mode=='safe' and p['flag']):
                alt=None
                reason=f'{target} is excluded by your instructions or the safe policy. Its recent views were {p["history"]}.'
            else:
                alt=allocate(pool,budget,mode,blocked,pins|{target})
                change='Including'
            if alt is not None:
                switch=dict(cost=sum(a['cost'] for a in alt),
                            views=sum(a['pred'] for a in alt),
                            added=[a['id'] for a in alt if a not in picks],
                            removed=[a['id'] for a in picks if a not in alt])
                delta=sum(a['pred'] for a in alt)-total
                reason=f'{change} {target} changes the total by {delta:+,} projected views after reallocating. Its price is ₹{p["cost"]:,}. ' + ('Recent results vary more than fivefold.' if p['flag'] else 'Its last three posts passed the variability check.')
        strategies=[]
        for policy in ('balanced','safe','reach'):
            try:
                option=allocate(pool,budget,policy,blocked,pins)
            except ValueError:
                continue
            strategies.append(dict(mode=policy,cost=sum(a['cost'] for a in option),
                              views=sum(a['pred'] for a in option),flags=sum(a['flag'] for a in option),
                              channels=[a['id'] for a in option]))
        return dict(switch=switch,strategies=strategies,theme=theme,mode=mode,budget=budget,picks=picks,other=other,total=total,spend=spend,reason=reason,
                    topics=themes[theme],pins=sorted(pins),blocked=sorted(blocked),language='MiniLM' if encoder else 'Rules')
    except (ValueError,OverflowError) as e:
        raise HTTPException(422,str(e))

@app.get('/')
def home():
    return FileResponse(ROOT/'index.html')

if __name__=='__main__':
    import uvicorn
    uvicorn.run(app,host='127.0.0.1',port=8187,access_log=False)

