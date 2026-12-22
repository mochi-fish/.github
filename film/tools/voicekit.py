"""出配音清单（给 voicekit/dub.py 用）。在 film/ 里跑：python tools/voicekit.py pilot|all|redo b01c b12a …
台词以 vo/scenes 为准，送给 Drama 3 的写法在 vo/drama3.json；两边的字对不上就停。"""
import json, glob, re, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); D = json.load(open('vo/drama3.json', encoding='utf8')); V = json.load(open('data/vo.json', encoding='utf8'))['lines']
bare = lambda t: re.sub(r'\[[^\]]*\]\s*', '', t); S = {}
for f in sorted(glob.glob('vo/scenes/*.json')):
    s = json.load(open(f, encoding='utf8')); S[s['id']] = [l['id'] for l in s['lines']]
    for l in s['lines']:
        w = D['lines'].get(l['id']) or sys.exit('drama3.json 里没有 ' + l['id'])
        for q in ('zh', 'en'):
            if bare(w[q]) != re.sub('^……', '', bare(l['say'])): sys.exit('%s 的字对不上：%s ／ %s' % (l['id'], bare(w[q]), bare(l['say'])))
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
else:
    P = json.load(open('voicekit/how.json', encoding='utf8')) if os.path.exists('voicekit/how.json') else {}; o = P.get('sampling', hot)
    for i in (sys.argv[2:] if mode == 'redo' else IDS):
        for q in P.get('styles', ['zh', 'en']): J.append(dict(id=f'{i}.{q}', text=D['lines'][i][q], n=P.get('n', 3), sec=sec(i), **o))
    if mode == 'all':
        for i, L in S.items():
            if len(L) > 1: J.append(dict(id=f'{i}.scene', n=P.get('scenes', 3), **scene(L, P.get('sep', '[long-break]')), **o))
out = f'voicekit/{mode}.json'; open(out, 'w', encoding='utf8').write('{"voice": ' + json.dumps(D['voice']) + ', "jobs": [\n' + ',\n'.join(json.dumps(j, ensure_ascii=False) for j in J) + '\n]}\n')
n = sum(j['n'] for j in J); s = sum(j['n'] * j['sec'] for j in J); print(f'{out}：{len(J)} 条，{n} 遍，约 {s:.0f} 秒声音；按每秒 18 帧算，大概 {s * 21.5 / 18 / 60 + n * .5 / 60:.0f} 分钟')
