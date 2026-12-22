"""听得清吗：把混好的整条音轨按句切出来丢给转写接口，和台词逐字对。python tools/hear.py out/mix.wav [句号…]"""
import sys,json,re,io,uuid,urllib.request,numpy as np,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
y,sr=sf.read(sys.argv[1],dtype='float32',always_2d=True); v=json.load(open('data/vo.json')); ids=sys.argv[2:] or v['order']; Z=lambda s:re.sub(r'[^\u4e00-\u9fffA-Za-z0-9]','',s)
def one(k):
    l=v['lines'][k]; a=max(0,int((l['start']-.12)*sr)); b=int((l['end']+.12)*sr); s=y[a:b].mean(1); s=np.concatenate([np.zeros(sr//4),s,np.zeros(sr//4)]); m=io.BytesIO(); sf.write(m,s,sr,format='WAV',subtype='PCM_16'); B=uuid.uuid4().hex; body=b''
    for n,q in (('model_id','scribe_v2'),('language_code','zho'),('tag_audio_events','false')): body+=f'--{B}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{q}\r\n'.encode()
    body+=f'--{B}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode()+m.getvalue()+f'\r\n--{B}--\r\n'.encode()
    for t in range(4):
        try: r=urllib.request.Request('https://api.us.elevenlabs.io/v1/speech-to-text',data=body,headers={'Content-Type':f'multipart/form-data; boundary={B}'}); return k,json.loads(urllib.request.urlopen(r,timeout=60).read()).get('text','')
        except Exception as e: err=repr(e); import time; time.sleep(2*(t+1))
    return k,'!'+err
bad=0
with ThreadPoolExecutor(2) as ex:
    for k,t in ex.map(one,ids):
        a,b=Z(v['lines'][k]['text']),Z(t); ok=a==b; bad+=not ok
        if not ok: print('×',k,v['lines'][k]['text'],'→ 听成',t)
print(f'{len(ids)-bad}/{len(ids)} 句一字不差')
