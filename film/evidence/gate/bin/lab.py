# 公用：起停、写 plan、发话、读请求
import json,subprocess,time,os,uuid,re
B='/srv/lab/harness/bin/'; H='/srv/lab/homes/'; R='/srv/lab/results/rooms/'
def up(a,wait=1500):
    t=time.time()
    while True:
        r=subprocess.run([B+'rig-up',a],capture_output=True,text=True)
        if r.returncode==0: print(a,'up',round(time.time()-t),'s',flush=True); return
        if r.returncode==4 and time.time()-t<wait: time.sleep(1); continue
        raise SystemExit(f'{a} 起不来：{r.stdout[-2500:]}{r.stderr[-500:]}')
def down(a): print(subprocess.run([B+'rig-down',a],capture_output=True,text=True).stdout.strip()[-200:],flush=True)
def plan(a,**p):
    f=f'{H}{a}/rig/plan.json'; p['id']=uuid.uuid4().hex
    open(f+'.t','w').write(json.dumps(p,ensure_ascii=False)); os.chmod(f+'.t',0o644); os.replace(f+'.t',f)
_last={}
def say(a,via,text,frm=None,session=None,timeout=60000):
    # 有的 QQ 通道每个会话每分钟只收 30 句，发太快会被丢掉：同一个聊天两句之间至少隔 2.2 秒
    if via!='desktop':
        d=2.2-(time.time()-_last.get((a,via),0))
        if d>0: time.sleep(d)
        _last[(a,via)]=time.time()
    c=[B+'say',a,via,text,'--timeout',str(timeout),'--quiet','700']
    if frm: c+=['--from',frm]
    if session: c+=['--session',session]
    r=subprocess.run(c,capture_output=True,text=True)
    try: return json.loads(r.stdout)
    except Exception: raise SystemExit(f'say 失败 {a} {via} {text[:30]}: {r.stdout[-500:]} {r.stderr[-800:]}')
_pos={}
_cache={}
def reqs(a,lo,hi):
    f=f'{H}{a}/rig/requests.jsonl'; c=_cache.setdefault(a,{})
    with open(f) as h:
        h.seek(_pos.get(a,0))
        for l in iter(h.readline,''):
            if not l.endswith('\n'): break
            r=json.loads(l); c[r['seq']]=r; _pos[a]=h.tell()
    return [c[i] for i in range(lo,hi+1) if i in c]
def txt(c):
    if isinstance(c,str): return c
    if isinstance(c,list): return '\n'.join(p if isinstance(p,str) else (p.get('text') or '') for p in c)
    return ''
def size(b): return len(json.dumps(b['messages'],ensure_ascii=False,separators=(',',':')))+len(json.dumps(b.get('tools') or [],ensure_ascii=False,separators=(',',':')))
def main_reqs(a,r): return [q for q in reqs(a,r['seqFrom'],r['seqTo']) if q['body'].get('tools')]
def chat(via,frm=None): return None if via=='desktop' else ('qq:private:'+(frm or '10000001') if via=='private' else 'qq:group:30000001')

def norm(t): return t.replace('【','').replace('】','') # 有的检索工具会给命中的词加【】，比对前去掉
def tool_results(m,r): # 这一轮里真跑出来的工具结果：按调用编号认（call_lab_<请求号>_…），不靠位置
    ids={f"call_lab_{q['seq']}_" for q in m}; names={}; out={}
    for q in m:
        for y in q['body']['messages']:
            for c in y.get('tool_calls') or []: names[c['id']]=c['function']['name']
        for y in q['body']['messages']:
            i=y.get('tool_call_id') or ''
            if y['role']=='tool' and any(i.startswith(k) for k in ids): out[i]=dict(tool=names.get(i,'?'),text=txt(y.get('content')))
    return [out[k] for k in sorted(out,key=lambda k:[int(x) for x in re.findall(r'\d+',k)])]
