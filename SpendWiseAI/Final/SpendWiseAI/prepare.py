"""Convert only the pinned Zenodo snapshot, discarding all creator names."""
import pickle, datetime, hashlib, sys, csv, math
from pathlib import Path

class Stub:
    def __init__(self,*args):
        self.args=args
    def __setstate__(self,state):
        self.state=state

class Reader(pickle.Unpickler):
    def find_class(self,m,n):
        if m=='datetime' and n in ('datetime','timezone','timedelta'):
            return getattr(datetime,n)
        return Stub

path=Path(sys.argv[1])
if hashlib.md5(path.read_bytes()).hexdigest()!='c87a70e4ff0c437d58513f5e60830225':
    raise ValueError('Wrong archive')
frame=Reader(path.open('rb')).load()
values=frame.state['_mgr'].args[0][0].args[0].state[-1]
n=len(values)//9
ids={}
seen=set()
with open('posts.csv','w',newline='') as f:
    out=csv.writer(f)
    out.writerow(['creator','start','end','views','subs','topic'])
    for i in range(n):
        title,points,_,video,subs,name,cat,blocked,_=values[i::n]
        if blocked is True or not name or not points or video in seen or not isinstance(subs,int):
            continue
        seen.add(video)
        start=points[0][1].date()
        for views,stamp in points:
            if (stamp.date()-start).days==2 and views>=0:
                out.writerow([ids.setdefault(name,len(ids)),start,stamp.date(),views,subs,cat])
                break

