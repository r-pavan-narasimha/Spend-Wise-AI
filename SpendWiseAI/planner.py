"""Exact 0/1 allocation in units of 1,000 simulated rupees."""
def allocate(pool, budget, mode='balanced', excluded=(), pinned=()):
    candidates = [p for p in pool if p['id'] not in excluded and
                  (mode != 'safe' or not p['flag'])]
    fixed = [p for p in candidates if p['id'] in pinned]
    remaining = budget - sum(p['cost'] for p in fixed)
    if remaining < 0 or len(fixed) != len(set(pinned)):
        raise ValueError('A required creator conflicts with the budget, risk policy or exclusions.')
    states = {0:(0, [])}
    for p in candidates:
        if p in fixed:
            continue
        # Topic momentum may lift a forecast by at most 10%. A review flag costs 35%.
        risk = .65 if p['flag'] else 1
        base = p['pred']
        if mode == 'safe':
            base = .5*(base+p['low'])
        score = base*(1+p['trend']/100)*(1 if mode=='reach' else risk)
        cost = p['cost']
        for spent,(value,chosen) in list(states.items()):
            next_cost = spent+cost
            if next_cost <= remaining and value+score > states.get(next_cost,(-1,))[0]:
                states[next_cost] = value+score,chosen+[p]
    picks = fixed+max(states.values(),key=lambda x:x[0])[1]
    return sorted(picks,key=lambda p:-p['pred'])
