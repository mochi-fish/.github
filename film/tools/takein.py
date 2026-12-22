"""收录音：把 Drama 3 那边录好的一批（takes.json + part_NN.flac）切成一条条，听写核字，按每句该有的语气排名，挑出要用的那遍。
用法（在 film/ 里）：python tools/takein.py 名字 批次文件夹…（可以不写批次，只重新排名）
  切出来的全部录音  vo/takes/<名字>/raw/<台词>.<写法>.<第几遍>.wav
  机器听的结果      vo/takes/<名字>/heard.json（tools/listen.py 写的）
  排好名次的        vo/takes/<名字>/rank.json；每句最好的几遍另存成 vo/takes/<名字>/<台词>_<名次>.wav，cast.py 从这里挑（0 是第一名）
整场连着录的（id 是 b04.scene.brk 这种）先按台词切开，再和单句录的一起比。每句该是什么语气写在 vo/mood.json。"""
import sys, os, json, re, glob, subprocess, difflib, argparse, numpy as np, soundfile as sf
from pypinyin import lazy_pinyin
HERE = os.path.dirname(os.path.abspath(__file__)); EAR = os.environ.get('EAR', os.path.join(HERE, '../../ear/v/bin/python')); LISTEN = os.environ.get('LISTEN', os.path.join(HERE, 'listen.py'))
words = lambda s: re.sub(r'[^\u4e00-\u9fffA-Za-z0-9]', '', re.sub(r'<\|phoneme_start\|>.*?<\|phoneme_end\|>', '得', re.sub(r'\[[^\]]*\]', '', s)))
SAME = {'nin': 'nin', 'lia': 'liang', 'a': 'a', 'ya': 'a', 'la': 'la', 'o': 'o', 'ou': 'o', 'ei': 'ei', 'ai': 'ai'}
py = lambda s: [SAME.get(p, p) for p in lazy_pinyin(s)]
def same(heard, want):
    """听成的字和台词对得上几成（只比读音）。儿化、「等一下／等下」这类口语差别不算错"""
    h, w = words(heard), words(want)
    if '儿' not in w: h = h.replace('儿', '')
    if '等下' in w: h = h.replace('等一下', '等下')
    h, w = re.sub('[哈哼呵嘿]+', '', h), re.sub('[哈哼呵嘿]+', '', w)  # 笑声听成几个「哈」都算对
    a, b = py(h), py(w); return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() if a or b else 0
def level(y, sr, ms=10):
    h = sr * ms // 1000; n = len(y) // h; return np.sqrt(np.mean(y[:n * h].reshape(n, h) ** 2, 1) + 1e-12), h / sr
def trim(y, sr, pad=.12):
    """两头静音只留一点点；开头的吸气声保留，末尾的气声也保留"""
    e, dt = level(y, sr); on = np.where(e > max(e.max() * .02, 3e-4))[0]
    if not len(on): return y
    a, b = max(0, int((on[0] * dt - pad) * sr)), min(len(y), int(((on[-1] + 1) * dt + pad + .05) * sr)); z = y[a:b].copy(); k = min(len(z) // 4, sr // 100); r = np.linspace(0, 1, k); z[:k] *= r; z[-k:] *= r[::-1]; return z
def listen(d, out, words_only=False, jobs=1):
    """听过的不重听（同名但声音换了的，按长度认出来，重听）"""
    R = json.load(open(out)) if os.path.exists(out) else {}; now = {os.path.basename(f)[:-4]: round(sf.info(f).frames / sf.info(f).samplerate, 3) for f in glob.glob(d + '/*.wav')}; R = {k: v for k, v in R.items() if k in now and v.get('secs') == now[k]}; json.dump(R, open(out, 'w'), ensure_ascii=False)
    if len(R) < len(now):
        P = [subprocess.Popen([EAR, LISTEN, d, out, '--part', f'{i}/{jobs}'] + ['--words'] * words_only, stdout=subprocess.DEVNULL, stderr=open(f'{out}.{i}.log', 'w')) for i in range(jobs)]
        for i, q in enumerate(P):
            if q.wait(): sys.exit(f'听写出错，看 {out}.{i}.log')
            R.update(json.load(open(f'{out}.{i}'))); os.remove(f'{out}.{i}'); os.remove(f'{out}.{i}.log')
        json.dump(R, open(out, 'w'), ensure_ascii=False)
    return R
def split(y, sr, heard, lines):
    """整场录音 → 每句一段。heard 是整段的字和时刻；对不上的句子返回 None"""
    H = [(c, t) for c, t in zip(heard['tokens'], heard['at']) if words(c)]; W = [(c, i) for i, l in enumerate(lines) for c in words(l['say'])]
    a, b = [py(c)[0] for c, _ in H], [py(c)[0] for c, _ in W]; hit = [None] * len(W)
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(n): hit[j + k] = H[i + k][1]
    e, dt = level(y, sr); e = np.convolve(e, np.ones(3) / 3, 'same'); span = []
    for i, l in enumerate(lines):
        q = [t for t, (_, m) in zip(hit, W) if m == i and t is not None]; span.append((q[0], q[-1]) if len(q) >= max(1, len(words(l['say'])) * .6) else None)
    cut = []
    for p, q in zip(span, span[1:]):
        if not p or not q: cut.append(None); continue
        i, j = int((p[1] + .1) / dt), max(int((p[1] + .1) / dt) + 3, int((q[0] - .02) / dt)); z = e[i:j]; lo = z < max(z.min() * 2, 6e-4); best = (0, int(np.argmin(z))); s = None
        for k, v in enumerate(list(lo) + [False]):       # 最长的一段安静，从它中间下刀；安静里要是有吸气，留给后一句
            if v and s is None: s = k
            if not v and s is not None:
                if k - s > best[0]: best = (k - s, s + min((k - s) // 2, int(.35 / dt)))
                s = None
        cut.append((i + best[1]) * dt)
    out = []
    for i in range(len(lines)):
        a = 0 if i == 0 else cut[i - 1]; b = len(y) / sr if i == len(lines) - 1 else cut[i]; out.append(None if a is None or b is None or not span[i] else y[int(a * sr):int(b * sr)])
    return out
def rank(R, lines, mood, slots):
    """R: {录音: 机器听到的}。返回 {台词: [从好到坏…]}，每条带扣分理由"""
    E = {k: np.array(r['spk']) for k, r in R.items() if r['dur'] > .4}; c = np.mean([v / np.linalg.norm(v) for v in E.values()], 0); c /= np.linalg.norm(c); like = {k: float(v @ c / np.linalg.norm(v)) for k, v in E.items()}; mid, dev = np.median(list(like.values())), np.std(list(like.values())) + 1e-6
    ok = [r for k, r in R.items() if r['dur'] > .3]; G = {q: (float(np.median([r[q] for r in ok])), float(np.std([r[q] for r in ok])) + 1e-6) for q in ('f0', 'span', 'effort', 'hnr')}; out = {}
    for k, r in R.items():
        i = k.split('.')[0]
        if i not in lines: continue
        n = len(words(lines[i])); m = same(r['text'], lines[i]); w = mood.get(i, {}); z = {q: (r[q] - a) / b for q, (a, b) in G.items()}; rate = n / max(.15, r['dur']); why = []; s = 10 * m
        if m < .999: why.append('听成「%s」' % r['text']); s -= 3
        L = like.get(k); d = 0 if L is None else (mid - L) / dev
        if d > 2.2: why.append('嗓音不像 %.2f' % L); s -= min(4, d - 1.2)
        want = w.get('emo', {}); g = sum(r['emo'].get(e, 0) * v for e, v in want.items()) if want else 0; s += 2.5 * g
        f = {'loud': z['effort'] * .5 + z['f0'] * .5, 'soft': -z['effort'] * .5 - z['hnr'] * .3 - z['f0'] * .2, 'high': z['f0'], 'low': -z['f0'], 'lively': z['span'], 'flat': -z['span'], 'up': np.tanh(r['tail'] / 4), 'down': -np.tanh(r['tail'] / 4), 'slow': (4 - rate) / 1.5, 'quick': (rate - 4) / 1.5}
        p = sum(np.clip(f[q], -2, 2) * v for q, v in w.items() if q in f); s += p
        room = slots.get(i, 9) - .15; over = r['dur'] - room
        if over > 0: why.append('长了 %.2f 秒' % over); s -= min(5, 1 + over * 4)
        if rate > 8: why.append('太赶 %.1f 字/秒' % rate); s -= (rate - 8)
        if rate < 1.6: why.append('太拖 %.1f 字/秒' % rate); s -= 1.5
        if r['dur'] < .12: why.append('没声'); s -= 9
        out.setdefault(i, []).append(dict(key=k, score=round(float(s), 2), same=round(m, 2), mood=round(float(g), 2), act=round(float(p), 2), like=None if L is None else round(L, 2), rate=round(rate, 1), why=why, top=max(r['emo'], key=r['emo'].get), **{q: r[q] for q in ('text', 'dur', 'f0', 'span', 'tail', 'effort', 'hnr', 'event')}))
    return {i: sorted(v, key=lambda q: -q['score']) for i, v in out.items()}
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('name'); p.add_argument('batch', nargs='*'); p.add_argument('--top', type=int, default=8); p.add_argument('--full', action='store_true', help='每句把前几名都打印出来'); a = p.parse_args()
    O = 'vo/takes/' + a.name; RAW = O + '/raw'; os.makedirs(RAW, exist_ok=True); rows = [dict(r, part=b + '/' + r['part']) for b in a.batch for r in json.load(open(b + '/takes.json'))]; S = [json.load(open(f)) for f in sorted(glob.glob('vo/scenes/*.json'))]; say = {l['id']: words(l['say']) for s in S for l in s.get('lines', [])}; scene = {s['id']: s for s in S}
    slots = {l['id']: (LL[i + 1]['at'] if i + 1 < len(LL) else s.get('len', 99) + (1.5 if s.get('spill') else 0)) - l['at'] for s in S for LL in [s.get('lines', [])] for i, l in enumerate(LL)}; P = {}; whole = {}
    for r in rows:
        if r['part'] not in P: P[r['part']] = sf.read(r['part'], dtype='float32')
        y, sr = P[r['part']]; z = y[int(round(r['at'] * sr)):int(round((r['at'] + r['sec']) * sr))]
        if '.scene.' in r['key']: whole[r['key']] = (z, sr)
        else: sf.write(f"{RAW}/{r['key']}.wav", trim(z, sr), sr, subtype='PCM_16')
    if whole:
        W = O + '/whole'; os.makedirs(W, exist_ok=True); [sf.write(f'{W}/{k}.wav', y, sr, subtype='PCM_16') for k, (y, sr) in whole.items()]; H = listen(W, O + '/whole.json', True); lost = []
        for k, (y, sr) in whole.items():
            sid, _, how, n = k.split('.'); LL = [dict(id=l['id'], say=l['say']) for l in scene[sid]['lines']]
            for l, z in zip(LL, split(y, sr, H[k], LL)):
                if z is None: lost.append(f"{k}:{l['id']}")
                else: sf.write(f"{RAW}/{l['id']}.scene-{how}.{n}.wav", trim(z, sr), sr, subtype='PCM_16')
        if lost: print('整场里没切出来：', ' '.join(lost))
    R = listen(RAW, O + '/heard.json'); mood = json.load(open('vo/mood.json')) if os.path.exists('vo/mood.json') else {}; K = rank(R, say, mood, slots); json.dump(K, open(O + '/rank.json', 'w'), ensure_ascii=False, indent=0)
    for f in glob.glob(O + '/*_*.wav'): os.remove(f)
    for i in say:
        v = K.get(i, [])
        for n, r in enumerate(v[:a.top]): os.link(f"{RAW}/{r['key']}.wav", f'{O}/{i}_{n}.wav')
        good = [r for r in v if r['same'] > .999 and not r['why']]; t = v[0] if v else None
        print(f"{i:5s} {'—— 没有录音' if not t else '%2d/%2d 能用  %-20s %5.1f分 %.2f秒 %3.0fHz 起伏%4.1f %-9s 语气%.2f %s' % (len(good), len(v), t['key'], t['score'], t['dur'], t['f0'], t['span'], t['top'], t['mood'], '；'.join(t['why']))}")
        if a.full:
            for r in v[1:a.top]: print('            %-22s %5.1f分 %.2f秒 %3.0fHz 起伏%4.1f %-9s 语气%.2f 演法%+.1f %s' % (r['key'], r['score'], r['dur'], r['f0'], r['span'], r['top'], r['mood'], r['act'], '；'.join(r['why'])))
    other = [k for k in R if k.split('.')[0] not in say]; [print('另：', k, R[k]['text'], R[k]['dur']) for k in other]
if __name__ == '__main__': main()
