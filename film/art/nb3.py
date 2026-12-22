#!/usr/bin/env python3
"""Nano Banana 3 小客户端：密钥由出网代理注入，这里不碰。"""
import argparse, base64, json, mimetypes, os, sys, time, urllib.request, urllib.error
URL='https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent'
def call(prompt, refs=(), out='out', model='gemini-nano-banana-3', aspect=None, size='2K', background=None, task=None, temperature=None, retries=5):
    parts=[]
    for r in refs:
        mt=mimetypes.guess_type(r)[0] or 'image/png'
        parts.append({'inlineData':{'mimeType':mt,'data':base64.b64encode(open(r,'rb').read()).decode()}})
    parts.append({'text':prompt})
    ic={}
    if aspect: ic['aspectRatio']=aspect
    if size: ic['imageSize']=size
    if background: ic['background']=background
    if task: ic['task']=task
    gc={'responseModalities':['TEXT','IMAGE'],'imageConfig':ic}
    if temperature is not None: gc['temperature']=temperature
    body=json.dumps({'contents':[{'role':'user','parts':parts}],'generationConfig':gc}).encode()
    last=None
    for a in range(retries):
        try:
            t=time.time()
            req=urllib.request.Request(URL.format(m=model),data=body,headers={'Content-Type':'application/json'})
            r=json.load(urllib.request.urlopen(req,timeout=600)); break
        except urllib.error.HTTPError as e:
            last=f'HTTP {e.code}: '+e.read().decode(errors='replace')[:900]
            if e.code in (429,500,502,503,504): time.sleep(8*(a+1)); continue
            raise SystemExit(last)
        except Exception as e:
            last=repr(e); time.sleep(6*(a+1))
    else: raise SystemExit('failed: '+str(last))
    saved=[]; texts=[]; n=0
    for c in r.get('candidates',[]):
        for p in c.get('content',{}).get('parts',[]):
            if p.get('thought'): continue
            if 'text' in p: texts.append(p['text'])
            d=p.get('inlineData')
            if d:
                ext={'image/png':'png','image/jpeg':'jpg','image/svg+xml':'svg','image/webp':'webp'}.get(d['mimeType'],'bin')
                f=f'{out}.{ext}' if n==0 else f'{out}.{n}.{ext}'
                open(f,'wb').write(base64.b64decode(d['data'])); saved.append(f); n+=1
    meta={'saved':saved,'text':'\n'.join(texts)[:3000],'finish':[c.get('finishReason') for c in r.get('candidates',[])],'usage':r.get('usageMetadata'),'sec':round(time.time()-t,1),'block':r.get('promptFeedback')}
    json.dump(meta,open(f'{out}.json','w'),ensure_ascii=False,indent=1)
    return meta
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('-p','--prompt',required=True); ap.add_argument('-r','--ref',action='append',default=[]); ap.add_argument('-o','--out',required=True)
    ap.add_argument('-a','--aspect'); ap.add_argument('-s','--size',default='2K'); ap.add_argument('-b','--background'); ap.add_argument('-t','--task'); ap.add_argument('-m','--model',default='gemini-nano-banana-3')
    a=ap.parse_args(); pr=open(a.prompt[1:]).read() if a.prompt.startswith('@') else a.prompt
    m=call(pr,a.ref,a.out,a.model,a.aspect,a.size,a.background,a.task); print(json.dumps(m,ensure_ascii=False,indent=1)[:2500])
