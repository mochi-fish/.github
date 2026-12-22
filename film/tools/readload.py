"""把 readtime 的结果算成「够不够读」：python tools/readload.py a.json b.json …
要读完一行字，先花 0.4 秒看见它，再按每秒 6 个字读（画面在动、她还在说话，比看静止的字慢）。英文单词按两个字算。"""
import json,sys,re
R={}
for f in sys.argv[1:]:
    for r in json.load(open(f)):
        k=(r['t'],r['s']); 
        if k in R: R[k]['a']=min(R[k]['a'],r['a']); R[k]['b']=max(R[k]['b'],r['b'])
        else: R[k]=dict(r)
def n(t): z=len(re.findall(r'[\u3400-\u9fff]',t)); w=len(re.findall(r'[A-Za-z@][\w./@-]*|\d+',t)); return z+2*w
skip={'AUTO','跳过 ▶▶','能量','上下文','演示对话'}
o=[]
for r in R.values():
    if r['t'] in skip or re.fullmatch(r'\d+%?',r['t']) or n(r['t'])==0: continue
    need=.4+n(r['t'])/6; have=r['b']-r['a']+.1; o.append((r['a'],have,need,r['t'],r['s'],r['h']))
o.sort()
for a,h,nd,t,s,px in o: print(f"{'!!' if h<nd*.7 else ('! ' if h<nd else '  ')} {a:6.1f} 留 {h:4.1f} 要 {nd:4.1f}  {px:3d}px {s:6s} {t[:60]}")
print('不够读',sum(h<nd for _,h,nd,*_ in o),'/',len(o),'严重',sum(h<nd*.7 for _,h,nd,*_ in o))
