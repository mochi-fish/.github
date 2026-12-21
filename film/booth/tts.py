#!/usr/bin/env python3
"""ElevenLabs 小客户端：密钥由出网代理注入。返回音频 + 逐字时间点。"""
import base64,json,sys,time,urllib.request,urllib.error
B='https://api.us.elevenlabs.io'
def post(path,body,timeout=180,retries=4,raw=False):
    last=None
    for a in range(retries):
        try:
            r=urllib.request.Request(B+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
            with urllib.request.urlopen(r,timeout=timeout) as h:
                d=h.read(); return (d,dict(h.headers)) if raw else (json.loads(d),dict(h.headers))
        except urllib.error.HTTPError as e:
            last=f'HTTP {e.code} '+e.read().decode(errors='replace')[:700]
            if e.code in (429,500,502,503,504): time.sleep(4*(a+1)); continue
            raise RuntimeError(last)
        except Exception as e: last=repr(e); time.sleep(3*(a+1))
    raise RuntimeError(last)
def tts(text,voice,out,model='eleven_v4',stability=0.5,similarity=0.75,seed=None,lang='zh',fmt='mp3_44100_192',**vs):
    b={'text':text,'model_id':model,'voice_settings':{'stability':stability,'similarity_boost':similarity,**vs}}
    if lang: b['language_code']=lang
    if seed is not None: b['seed']=seed
    d,h=post(f'/v1/text-to-speech/{voice}/with-timestamps?output_format={fmt}',b)
    ext='mp3' if fmt.startswith('mp3') else 'pcm'
    open(f'{out}.{ext}','wb').write(base64.b64decode(d['audio_base64']))
    json.dump({'text':text,'alignment':d.get('alignment'),'normalized':d.get('normalized_alignment')},open(f'{out}.align.json','w'),ensure_ascii=False)
    return d,h
if __name__=='__main__':
    d,h=tts(sys.argv[1],sys.argv[2],sys.argv[3]); a=d['alignment']
    print('cost',h.get('character-cost') or h.get('Character-Cost'),'chars',''.join(a['characters'])); print([round(x,2) for x in a['character_start_times_seconds']],'end',a['character_end_times_seconds'][-1])
