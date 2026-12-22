# segs.py <臂>：把主请求切成句，宿主原有的自动标 H，其余等人标。输出 segs/<臂>.tsv
import sys; sys.path.insert(0,'/srv/lab/results/persona/bin')
from lib import *
arm=sys.argv[1]
host=set(l.strip() for r in load('plain') if r['body'].get('tools') for m in r['body']['messages'] for l in text(m['content']).split('\n') if l.strip())
r=main_req(arm); n=0; seen=set()
with open(f'/srv/lab/results/persona/segs/{arm}.tsv','w') as f:
    for i,m in enumerate(r['body']['messages']):
        for line in text(m['content']).split('\n'):
            if not line.strip(): continue
            for s in ([line.strip()] if line.strip() in host else split(line)):
                n+=1; tag='H' if line.strip() in host else ('DUP' if s in seen else '')
                seen.add(s)
                f.write(f"{n}\t{i}:{m['role']}\t{tag}\t{count(s)}\t{s}\n")
print(arm,'seq',r['seq'],'句',n)
