"""用转写接口的「音频事件」查配乐里有没有混进人声。python mus_tag.py 名字…"""
import sys,json,subprocess,os,urllib.request,uuid
from concurrent.futures import ThreadPoolExecutor
def tag(n):
    f=f'music/raw/{n}.mp3'; b=uuid.uuid4().hex; body=b''
    for k,v in (('model_id','scribe_v2'),('tag_audio_events','true')): body+=f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body+=f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode()+open(f,'rb').read()+f'\r\n--{b}--\r\n'.encode()
    try:
        r=urllib.request.Request('https://api.us.elevenlabs.io/v1/speech-to-text',data=body,headers={'Content-Type':f'multipart/form-data; boundary={b}'}); d=json.loads(urllib.request.urlopen(r,timeout=60).read()); return n,d.get('text','')[:160]
    except urllib.error.HTTPError as e: return n,'HTTP %d %s'%(e.code,e.read()[:200])
    except Exception as e: return n,repr(e)
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(tag,sys.argv[1:]): print(*r)
