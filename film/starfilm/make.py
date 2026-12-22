"""片子专用的示例事件流：从研究员造的三十天示例里取前 24 天，掏空第 19–21 天，第 22 天早上发现他不在、改口。全部虚构。"""
import json
S='../starmap-run/home/events.jsonl'; E=[json.loads(l) for l in open(S)]
D=lambda e:e['ts']; out=[]
for e in E:
    d=e['day']; loc=e['ts']
    if d>=19: continue
    if e['type'] in ('absence','reunion'): continue
    if e['type']=='revise' and d<22: continue           # 她第一次改口，就是第 22 天那一条
    if e['type']=='revise' and d==22 and loc<'2026-12-12T03:30': continue
    if e['type']=='utterance' and '起了名字' in e['text']: e=dict(e,text='有人管我叫大肥鱼。才不是。',why='')
    out.append(e)
ids={e['id'] for e in out}
def mk(i,ts,day,stage,type,text,**k):
    return {'id':'ev_01M9FILM'+f'{i:018d}','v':1,'ts':ts,'day':day,'stage':stage,'type':type,'source':'system' if type in('absence','heard') else 'tool','text':text,'refs':k.pop('refs',[]),'verdict':None,'confidence':k.pop('confidence',.8),'flags':k.pop('flags',[]),**k}
import sys
A=mk(1,'2026-12-02T13:20:00.000Z',12,2,'utterance','他不会连着三天不来。',topic='他',stand='hold',why='他每天都来。',confidence=.9)
B=mk(2,'2026-12-11T16:20:00.000Z',22,3,'absence','',days=3)
C=mk(3,'2026-12-12T01:05:00.000Z',22,3,'revise','他会，而且不说去哪。',refs=[A['id']],topic='他',stand='hold',confidence=.9)
Z=mk(4,'2026-12-12T14:38:00.000Z',22,3,'utterance','下次去哪，先跟我说。他说的。',topic='他',stand='hold',confidence=.9)
out+= [A,B,C]+([Z] if sys.argv[1]=='B' else []); out.sort(key=lambda e:e['ts'])
for e in out: e['refs']=[r for r in e.get('refs',[]) if r in ids or r==A['id']]
open(f'home{sys.argv[1]}/events.jsonl','w').write('\n'.join(json.dumps(e,ensure_ascii=False) for e in out)+'\n')
c=json.load(open('../starmap-run/home/config.json')); c['growthDays']=25; c['absenceAfterDays']=3; json.dump(c,open(f'home{sys.argv[1]}/config.json','w'),ensure_ascii=False,indent=1)
import collections; print(len(out),collections.Counter(e['type'] for e in out)); print(out[0]['ts'],out[-1]['ts'])
