"""录音棚：cd el && ../venv/bin/python cast.py ../film/vo [只打印这些镜头…]
vo/voice.json 声音；vo/scenes/NN_id.json = {id, lead(开口前秒数), tail(说完后秒数), min?, len?, lines:[{id, say(带情绪标签), sub(字幕,用 | 断条，"" 不出字幕), gap(离上一句), take?, speed?, stability?, flat?, fx?(cold|water|room|big|radio|close 可用+连), gain?}]}
voice.json 里写了 "dir" 就不合成、也不听写：每句用 vo/pick.json 里点名的那条录音 vo/takes/<dir>/raw/<名字>.wav（tools/takein.py 收进来、排过名的），没点名就用第一名。逐字时间由 tools/align.py 在本机对，录音不外传。
每句录 takes 条 → 语音识别核对字音 → 按「准、有起伏、尾巴干净」打分挑一条 → 写 film/vo/lines.json → 调 vo_build 出 data/vo.json 与 data/cut.json。结果按内容缓存，改一句只重录一句。"""
import json, sys, os, re, hashlib, subprocess, numpy as np, warnings; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
from pypinyin import lazy_pinyin
FILM=os.path.abspath(os.environ.get('FILM','../film')); sys.path.insert(0,'.'); sys.path.insert(0,FILM+'/tools'); from tts import tts
import librosa
C='cache'; os.makedirs(C,exist_ok=True); spent=[0]
src=lambda f: f+('.mp3' if os.path.exists(f+'.mp3') else '.wav')
strip=lambda s: re.sub(r'[^\u4e00-\u9fffA-Za-z0-9]','',re.sub(r'\[[^\]]*\]','',s))
def stt(f):
    o=f+'.stt.json'
    if not os.path.exists(o):
        r=subprocess.run(['curl','-s','-m','60','-X','POST','https://api.us.elevenlabs.io/v1/speech-to-text','-F','model_id=scribe_v2','-F','language_code=zho','-F','file=@'+src(f)],capture_output=True).stdout; json.dump({'text':json.loads(r).get('text','')},open(o,'w'),ensure_ascii=False)
    return json.load(open(o))['text']
def feats(f):
    o=f+'.feat.json'
    if os.path.exists(o): return json.load(open(o))
    r=_feats(f); json.dump(r,open(o,'w')); return r
def _feats(f):
    y,sr=librosa.load(src(f),sr=22050); r=librosa.feature.rms(y=y,hop_length=256)[0]; on=np.where(r>r.max()*.04)[0]; f0,v,_=librosa.pyin(y,fmin=110,fmax=800,sr=sr,frame_length=1024); q=f0[v&~np.isnan(f0)]; al=json.load(open(f+'.align.json'))['alignment']; keep=[(c,a,b) for c,a,b in zip(al['characters'],al['character_start_times_seconds'],al['character_end_times_seconds'])]
    return dict(dur=round((on[-1]-on[0])*256/sr,2),pitch=float(np.median(q)) if len(q) else 0,span=float(12*np.log2(np.percentile(q,92)/np.percentile(q,8))) if len(q)>8 else 0,pk=float(np.abs(y).max()))
def outside(v,l):
    """外来的录音：按内容存进缓存，字时间先平均铺开（真正的字时间由 vo_build 叫 align.py 在本机对）"""
    d=f"{FILM}/vo/takes/{v['dir']}"; p=v['pick'].get(l['id']); w=f"{d}/raw/{p}.wav" if p else f"{d}/{l['id']}_0.wav"
    if not os.path.exists(w): sys.exit(f"{l['id']} 还没有录音：{w}")
    b=open(w,'rb').read(); f=f"{C}/x_{hashlib.sha1(b).hexdigest()[:14]}"
    if not os.path.exists(f+'.align.json'):
        open(f+'.wav','wb').write(b); y,sr=librosa.load(f+'.wav',sr=22050); r=librosa.feature.rms(y=y,hop_length=256)[0]; on=np.where(r>r.max()*.04)[0]*256/sr; t=re.sub(r'\[[^\]]*\]\s*','',l['say']); q=np.linspace(on[0],on[-1],len(t)+1).tolist()
        json.dump({'text':t,'alignment':{'characters':list(t),'character_start_times_seconds':q[:-1],'character_end_times_seconds':q[1:]}},open(f+'.align.json','w'),ensure_ascii=False)
    x=feats(f); return dict(file=f,k=p or '第一名',heard='',match=1,score=0,rate=round(len(strip(l['say']))/max(.2,x['dur']),1),**{a:round(b,2) for a,b in x.items()})
def one(a):
    v,l,k,prev,nxt=a
    if v.get('dir'): return outside(v,l)
    vs=dict(stability=l.get('stability',v.get('stability',.35)),similarity=l.get('similarity',v.get('similarity',.8))); key=hashlib.sha1(json.dumps([v['id'],l['say'],vs,k,prev,nxt],ensure_ascii=False).encode()).hexdigest()[:14]; f=f'{C}/{key}'
    if not os.path.exists(f+'.align.json'):
        d,h=tts(l['say'],v['id'],f,'eleven_v4',seed=101+k*37,**vs); spent[0]+=int(h.get('Character-Cost') or h.get('character-cost') or 0)
    t=stt(f); a_=lazy_pinyin(strip(t)); b_=lazy_pinyin(strip(l['say'])); import difflib; m=difflib.SequenceMatcher(None,a_,b_).ratio(); x=feats(f); n=max(1,len(strip(l['say']))); rate=n/max(.2,x['dur']); slot=l.get('slot'); over=max(0,x['dur']/l.get('speed',v.get('speed',1))/l.get('fast',1)-slot) if slot else 0; s=m*10-(0 if m>.99 else 3)-min(4,over*5)-(2 if len(a_)>len(b_)+1 else 0)+(-x['span']*.25 if l.get('flat') else min(x['span'],14)*.12)-max(0,rate-7.5)*.6-max(0,2.6-rate)*.8-(1 if x['pk']>.999 else 0)-(3 if x['pitch']==0 and x['dur']>.25 else 0)-(2 if x['pitch']>600 else 0); return dict(file=f,k=k,heard=t,match=round(m,2),score=round(s,2),rate=round(rate,1),**{a:round(b,2) for a,b in x.items()})
def main(p,only):
    import fcntl, glob; lk=open('./el/.lock','w'); fcntl.flock(lk,fcntl.LOCK_EX)
    v=json.load(open(p+'/voice.json')); v['pick']=json.load(open(p+'/pick.json')) if v.get('dir') and os.path.exists(p+'/pick.json') else {}; S={'voice':v,'takes':v.get('takes',3),'scenes':[json.load(open(f)) for f in sorted(glob.glob(p+'/scenes/*.json'))]}; J=[]; ctx={}
    for sc in S['scenes']:
        LL=sc.get('lines',[])
        for i,l in enumerate(LL):
            if 'at' in l and 'slot' not in l: l['slot']=round((LL[i+1]['at'] if i+1<len(LL) and 'at' in LL[i+1] else sc.get('len',99))-l['at']-.1,2)
            for k in range(1 if v.get('dir') else l.get('takes',S.get('takes',3))): J.append((v,l,k,'',''))
    if v.get('dir'): [l.pop('take',None) for sc in S['scenes'] for l in sc.get('lines',[])]
    with ThreadPoolExecutor(2 if v.get('dir') else 4) as ex: R=list(ex.map(one,J))
    by={}; [by.setdefault(j[1]['id'],[]).append(r) for j,r in zip(J,R)]; L=[]; t=0.; cut={}
    import soundfile as sf
    from vo_build import build, load, SR
    for sc in S['scenes']:
        a=t; x=t+sc.get('lead',.4); first=True
        for l in sc.get('lines',[]):
            c=sorted(by[l['id']],key=lambda r:-r['score']); r=next((q for q in c if q['k']==l['take']),c[0]) if 'take' in l else c[0]; sp=l.get('speed',v.get('speed',1)); (not only or sc['id'] in only) and print(f"{sc['id']:7s}{l['id']:5s} 选{r['k']} 准{r['match']:.2f} {r['dur']/sp/l.get('fast',1):.2f}s {r['rate']*sp*l.get('fast',1):.1f}字/秒 音高{r['pitch']:.0f} 起伏{r['span']:.1f}  {l['say']}"+('' if r['match']>.99 else '   ← 听成：'+r['heard']))
            one_={'id':l['id'],'text':re.sub(r'\[[^\]]*\]\s*','',l['say']),'sub':l.get('sub',re.sub(r'\[[^\]]*\]\s*','',l['say'])),'file':os.path.abspath(r['file']),'speed':sp,'fast':l.get('fast',1),'lufs':l.get('lufs',-18),'speaker':l.get('speaker','her'),'fx':l.get('fx',sc.get('fx','')),'gain':l.get('gain',0),**({'ears':'local'} if v.get('dir') else {})}
            if 'first' in l: one_['first']=l['first']
            if 'at' in l:
                w=a+l['at']; y=x+l.get('gap',.1)+.1 if not first else w; x=max(w,y) if not l.get('over') else w
                if x>w+.02: print(f"  → {l['id']} 往后让了 {x-w:.2f} 秒")
            elif not first: x+=l.get('gap',.25)
            else: x+=l.get('gap',0)
            first=False; one_['start']=round(x,3); json.dump([one_],open(FILM+'/vo/_one.json','w'),ensure_ascii=False); cwd=os.getcwd(); os.chdir(FILM); o=build('vo/_one.json',words=not v.get('dir')); os.chdir(cwd); x=o['lines'][l['id']]['end']-.1; L.append(one_)
        t=max(x+sc.get('tail',.5),a+sc.get('min',0)); 
        if 'len' in sc: t=max(a+sc['len'],0 if sc.get('spill') else x+.25)
        t=round(t*60)/60; cut[sc['id']]={'start':round(a,4),'end':round(t,4)}
    ov=[]; Z=[(sc['id'],l['id']) for sc in S['scenes'] for l in sc.get('lines',[])]
    json.dump(L,open(FILM+'/vo/lines.json','w'),ensure_ascii=False,indent=0); cwd=os.getcwd(); os.chdir(FILM); o=build('vo/lines.json'); json.dump(o,open('data/vo.json','w'),ensure_ascii=False); json.dump(cut,open('data/cut.json','w')); os.chdir(cwd); q=[o['lines'][i] for i in o['order']]; [print(f"  !! {a['text']} 到 {a['end']:.2f}，下一句 {b['text']} 从 {b['start']:.2f} 开始，空 {b['start']-a['end']:.2f}") for a,b in zip(q,q[1:]) if b['start']-a['end']<.12]; print('花费',spent[0],'积分；全长',round(t,2),'秒'); print('  '.join(f"{k}@{c['start']:.1f}+{c['end']-c['start']:.1f}" for k,c in cut.items()))
if __name__=='__main__': main(sys.argv[1],sys.argv[2:])
