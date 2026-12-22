# tally.py <臂…>：按 labels/<臂>.txt（每行「起-止 标签」）合计；没标完就报错。挑出来的原文写进 picked/<臂>.md
import sys; sys.path.insert(0,'/srv/lab/results/persona/bin')
from lib import *
import os
R='/srv/lab/results/persona/'; out={}
for arm in sys.argv[1:]:
    rows=[l.rstrip('\n').split('\t',4) for l in open(R+f'segs/{arm}.tsv')]
    lab={}
    for l in open(R+f'labels/{arm}.txt'):
        l=l.split('#')[0].split()
        if not l: continue
        a,_,b=l[0].partition('-')
        for k in range(int(a),int(b or a)+1):
            assert k not in lab,(arm,k,'标了两次'); lab[k]=l[1]
    c={}; pick={k:[] for k in 'IPVRB'}
    for n,where,tag,w,s in rows:
        n=int(n); t=tag or lab.get(n)
        assert t,(arm,n,'没标',s); assert t in('H','DUP') or t in 'IPVRTFSMOB',(arm,n,t)
        c[t]=c.get(t,0)+int(w)
        if t in pick: pick[t].append((n,where,s))
    main=sum(c.get(k,0) for k in 'IPVR'); allp=sum(v for k,v in c.items() if k not in('H','DUP'))-0
    out[arm]={'性格字数':main,'含两可':main+c.get('B',0),'插件加的全部文字':allp,'宿主原有':c.get('H',0),'分项':c}
    with open(R+f'picked/{arm}.md','w') as f:
        f.write(f'# {arm}：性格文字 {main} 字（I {c.get("I",0)} / P {c.get("P",0)} / V {c.get("V",0)} / R {c.get("R",0)}），两可 {c.get("B",0)} 字\n')
        for k,name in zip('IPVRB',['她是谁','什么性格','怎么说话','跟主人什么关系','两可（不进主数）']):
            f.write(f'\n## {k} {name}（{c.get(k,0)} 字）\n'); [f.write(f'- [{n} {w}] {s}\n') for n,w,s in pick[k]]
json.dump(out,open(R+'counts.json','w'),ensure_ascii=False,indent=1); print(json.dumps(out,ensure_ascii=False,indent=1))
