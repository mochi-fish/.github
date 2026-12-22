#!/usr/bin/env python3
# 换窗口：windows.py <臂> [--open 会话号] [--remember] [--dirs ABC] [--tag 名]   题库 facts.json
import sys,json,argparse
from lab import *
ap=argparse.ArgumentParser(); ap.add_argument('arm'); ap.add_argument('--open'); ap.add_argument('--remember',action='store_true'); ap.add_argument('--dirs',default='ABC'); ap.add_argument('--tag'); ap.add_argument('--n',type=int,default=20)
o=ap.parse_args(); a=o.arm; tag=o.tag or a
facts=json.load(open(R+'facts.json')); ad=json.load(open(R+'adapters.json')).get('search',{}).get(a,[])
out=open(f'{R}raw/windows-{tag}.jsonl','w')
def w(**k): out.write(json.dumps(k,ensure_ascii=False)+'\n'); out.flush()
def one(phase,d,via,x,text,**p):
    plan(a,chat=chat(via),**p)
    r=say(a,via,text,frm='10000001' if via=='group' else None,session=o.open if via=='desktop' and o.open else None)
    m=main_reqs(a,r)
    if not m: w(phase=phase,dir=d,n=x['n'],error='没有主请求',timedOut=r['timedOut']); print('!! 没有主请求',phase,d,x['n'],flush=True); return
    f=m[0]['body']; body='\n'.join(txt(y.get('content')) for y in f['messages'])
    tools=norm('\n'.join(x['text'] for x in tool_results(m,r) if x['tool']!='im_send'))
    e=dict(phase=phase,dir=d,n=x['n'],via=via,sessions=[t['sessionId'] for t in r['touched']],seq=[r['seqFrom'],r['seqTo']],mains=len(m),chars=size(f),messages=len(f['messages']),full=x['say'] in body,key=x['key'] in body,tool_full=x['say'] in tools,tool_key=x['key'] in tools,tools_said=tools[:600] if p.get('mode')=='tools' else '',timedOut=r['timedOut'],ms=r['ms'])
    w(**e); return e
up(a)
try:
    if o.open=='private': # 桌面直接点开 QQ 私聊那条会话
        plan(a,mode='chat',chat=chat('private'),reply='早。'); o.open=say(a,'private','早。')['touched'][0]['sessionId']; print('桌面用',o.open,flush=True)
    for g in facts:
        if g['dir'] not in o.dirs: continue
        it=g['items'][:o.n]
        for x in it:
            if o.remember: one('tell',g['dir'],g['tell'],x,x['say'],mode='tools',calls=[{'name':'remember','args':{'content':x['say'],'kind':'fact','importance':3}}])
            else: one('tell',g['dir'],g['tell'],x,x['say'],mode='chat',reply='嗯，记下了。')
        es=[one('ask',g['dir'],g['ask'],x,x['question'],mode='chat',reply='嗯，让我想想。') for x in it]
        es=[e for e in es if e]
        print(tag,g['dir'],g['title'],'整句',sum(e['full'] for e in es),'/',len(it),'只剩词',sum(e['key'] and not e['full'] for e in es),'字符',es[0]['chars'],'→',es[-1]['chars'],flush=True)
        if ad and sum(e['full'] for e in es)<len(it):
            ds=[]
            for x in it:
                calls=json.loads(json.dumps(ad,ensure_ascii=False).replace('@Q@',x['query']))
                ds.append(one('dig',g['dir'],g['ask'],x,x['question'],mode='tools',calls=calls))
            print(tag,g['dir'],'自己去翻：整句',sum(bool(e and e['tool_full']) for e in ds),flush=True)
finally: down(a)
