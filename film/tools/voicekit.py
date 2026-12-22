"""出配音清单（给 voicekit/dub.py 用）。在 film/ 里跑：python tools/voicekit.py pilot|all|redo [只录哪几种写法 s,t,zh] b01c b12a …
台词以 vo/scenes 为准，送给 Drama 3 的写法在 vo/drama3.json：zh 中文语气，en 英文语气，x 慢版（多加停顿和语气，标点可以不同），s、t 补录用的慢版。光写「说得很慢」没用，字中间加停顿（看我……干嘛。）才会真的慢下来。两边的字对不上就停。
所有写法都录两种采样：hot 放开，cool 收着。试音的结论：语气标签很听话，中文略好于英文，收着更准、放开更有花样，所以每句都混着录几遍再挑。"""
import json, glob, re, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); D = json.load(open('vo/drama3.json', encoding='utf8')); V = json.load(open('data/vo.json', encoding='utf8'))['lines']
bare = lambda t: re.sub(r'\[[^\]]*\]\s*', '', t); only = lambda t: re.sub(r'[^\u4e00-\u9fffA-Za-z0-9]', '', t); S = {}
for f in sorted(glob.glob('vo/scenes/*.json')):
    s = json.load(open(f, encoding='utf8')); S[s['id']] = [l['id'] for l in s['lines']]
    for l in s['lines']:
        w = D['lines'].get(l['id']) or sys.exit('drama3.json 里没有 ' + l['id'])
        for q in w:
            if (only if q in 'xst' else str)(bare(w[q])) != (only if q in 'xst' else str)(re.sub('^……', '', bare(l['say']))): sys.exit('%s 的字对不上：%s ／ %s' % (l['id'], bare(w[q]), bare(l['say'])))
IDS = [i for L in S.values() for i in L]; sec = lambda i: round(max(.6, V[i]['dur'] if i in V else .26 * len(bare(D['lines'][i]['zh']))), 2)
def scene(L, sep='[long-break]'): return dict(text=sep.join(D['lines'][i]['zh'] for i in L), sec=round(sum(sec(i) + 1 for i in L), 1), gap=4, single_chunk=True)
hot, cool = dict(temperature=1.0, top_p=.9), dict(temperature=.7, top_p=.7); J = []; mode = sys.argv[1]
if mode == 'pilot':  # 探路：语气写法 × 采样，各两遍；再试两种连着演的分隔、多音字标音
    for i in ['b01a', 'b01c', 'b02b', 'b03a', 'b06b', 'b07g', 'b09d', 'b10k']:
        for q in ('zh', 'en', 'no'):
            t = bare(D['lines'][i]['zh']) if q == 'no' else D['lines'][i][q]
            for n, o in (('hot', hot), ('cool', cool)): J.append(dict(id=f'{i}.{q}.{n}', text=t, n=2, sec=sec(i), **o))
    for i in ('b04', 'b07'):
        for n, sep in (('brk', '[long-break]'), ('nl', '\n')): J.append(dict(id=f'{i}.scene.{n}', n=2, **scene(S[i], sep), **hot))
    J.append(dict(id='dei.tag', text='[照着念]有的开关<|phoneme_start|>dei3<|phoneme_end|>自己开。', n=2, sec=1.4, **hot)); J.append(dict(id='dei.plain', text='[照着念]有的开关得自己开。', n=2, sec=1.4, **hot))
else:  # 每句：中文收着 2 放开 1，英文各 1，有慢版的再加 2+1；试音录过的 8 句，中英文那几遍不重录
    DONE = {j['id'] for j in json.load(open('voicekit/pilot.json', encoding='utf8'))['jobs']} if mode == 'all' else set()
    A = sys.argv[2:]; WAY = A.pop(0).split(',') if A and A[0] not in IDS else ['zh', 'en', 'x']
    for i in (A or IDS if mode == 'redo' else IDS):
        for q, c, h in (('zh', 2, 1), ('en', 1, 1), ('x', 2, 1), ('s', 2, 2), ('t', 1, 1)):
            if q not in D['lines'][i] or q not in WAY: continue
            slow = dict(gap=2.5, sec=round(sec(i) * 1.6, 2)) if q in 'xst' else dict(sec=sec(i))
            for n, o, k in (('cool', cool, c), ('hot', hot, h)):
                if f'{i}.{q}.{n}' not in DONE: J.append(dict(id=f'{i}.{q}.{n}', text=D['lines'][i][q], n=k, **slow, **o))
out = f'voicekit/{mode}.json'; open(out, 'w', encoding='utf8').write('{"voice": ' + json.dumps(D['voice']) + ', "jobs": [\n' + ',\n'.join(json.dumps(j, ensure_ascii=False) for j in J) + '\n]}\n')
n = sum(j['n'] for j in J); s = sum(j['n'] * j['sec'] for j in J); print(f'{out}：{len(J)} 条，{n} 遍，约 {s:.0f} 秒声音；按每秒 18 帧算，大概 {s * 21.5 / 18 / 60 + n * .5 / 60:.0f} 分钟')
