"""字幕文件：python tools/srt.py out/看我干嘛.srt（和画面里压的字幕同一份数据；B 站可作 CC 字幕上传）"""
import json,sys
v=json.load(open('data/vo.json')); f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t%3600//60,t%60,round(t%1*1000)%1000); L=[v['lines'][k] for k in v['order']]; o=[]
for i,l in enumerate(L):
    s=(l.get('sub') or l['text']).replace('|',''); w=l['words']; a=max(0,w[0]['start']-.06); b=w[-1]['end']+.45
    if i+1<len(L): b=min(b,L[i+1]['words'][0]['start']-.1)
    o.append(f"{i+1}\n{f(a)} --> {f(max(b,a+.6))}\n{s}\n")
open(sys.argv[1],'w',encoding='utf8').write('\n'.join(o)); print(len(o),'条')
