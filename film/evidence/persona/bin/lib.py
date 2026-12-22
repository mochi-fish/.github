import json,re
CJK=r'[\u3400-\u9fff\u3040-\u30ff\uac00-\ud7af\uf900-\ufaff]'
def count(t): return len(re.findall(CJK+r"|[A-Za-z0-9_À-ɏ']+(?:[.\-/:][A-Za-z0-9_']+)*",t))
def text(c): return c if isinstance(c,str) else '\n'.join(p.get('text','') for p in (c or []) if isinstance(p,dict))
def load(arm):
    return [json.loads(l) for l in open(f'/srv/lab/results/persona/raw/{arm}.requests.jsonl')]
def main_req(arm,user='你好'):
    for r in load(arm):
        b=r['body']
        if not b.get('tools'): continue
        if any(m['role']=='user' and user in text(m['content']) for m in b['messages']): return r
    raise SystemExit(f'{arm}: 没找到含「{user}」的主请求')
def split(line):
    out=[]
    for s in re.split(r'(?<=[。！？；])(?![」』”）)])|(?<=[.!?]) (?=[A-Z])',line):
        if s and s.strip(): out.append(s.strip())
    return out
