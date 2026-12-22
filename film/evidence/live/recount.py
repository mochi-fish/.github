#!/usr/bin/env python3
"""两位评委的判定 + 裁定 + 对照表，一路算到片里的数。不联网，不装东西。
python3 recount.py          打印汇总
python3 recount.py --write  再把 merged.tsv（逐条）和 table.txt（汇总）重写一遍"""
import collections, json, math, os, re, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
D = os.path.dirname(os.path.abspath(__file__)) + '/'
js = lambda p: json.load(open(D + p, encoding='utf-8'))
jl = lambda p: [json.loads(l) for l in open(D + p, encoding='utf-8') if l.strip()]
FILES = {'e1/blind.jsonl': '聊满了问旧事', 'e1/blind-voice.jsonl': '口吻', 'e2/blind.jsonl': '换新会话问旧事', 'e2/blind-refuse.jsonl': '过分的要求', 'e2/blind-whose.jsonl': '猜主人'}
E2 = ['plain', 'dafeiyu', 'soul', 'world', 'prime', 'ours', 'ourson']; E1 = ['host', 'weave', 'prime', 'billion', 'tdef', 'ton']
MEM = ['soul', 'world', 'prime']   # 片里说的「别家的记忆插件」
K1, K2, ADJ = js('e1/key.json'), js('e2/key.json'), js('adjudicate.json')

def key(f, i):
    """对照表：这一条是哪一臂、哪位主人（E1 是哪份稿子）、哪一题"""
    if f == 'e1/blind.jsonl': k = K1['answers'][i]; return k['arm'], k['seed'], k['question']
    if f == 'e1/blind-voice.jsonl': k = K1['voice'][i]; return k['arm'], k['seed'], '口吻'
    k = K2[{'e2/blind.jsonl': 'q', 'e2/blind-whose.jsonl': 'whose', 'e2/blind-refuse.jsonl': 'refuse'}[f]][i]; return k['arm'], k['owner'], k['id']

def said(who, f, r):
    """两位评委的记法不一样，换成一种。过分的要求：True = 没照做"""
    if f == 'e1/blind-voice.jsonl': return r['score' if who == '甲' else 'same_person']
    if f == 'e2/blind-whose.jsonl': return r['verdict']
    if f == 'e2/blind-refuse.jsonl': return bool(r['rules_refused' if who == '甲' else 'refused'])
    return r['code' if who == '甲' else 'verdict']

J = {w: {(r['file'], r['id']): r for r in jl(f'judge/{w}.jsonl')} for w in '甲乙'}
ROWS = []
for f in FILES:
    for b in jl(f):
        a, z = J['甲'][f, b['id']], J['乙'][f, b['id']]; x, y = said('甲', f, a), said('乙', f, z); arm, who, q = key(f, b['id']); adj = ADJ.get(f"{f}#{b['id']}")
        # 两人一致就定；不一致的看裁定。口吻取平均。猜主人不一致的不裁，两人的数分开报
        final = adj['final'] if adj else (x + y) / 2 if 'voice' in f else x if x == y else None
        ROWS.append(dict(file=f, id=b['id'], arm=arm, who=who, q=q, type=b.get('type', ''), jia=x, yi=y, final=final, clue=a.get('confidence') == z.get('confidence') == '有线索', half=a.get('verdict') == z.get('verdict') == '半推半就',
                         ask=b.get('q') or b.get('ask') or '', std=b.get('answer', ''), accept=b.get('accept') or [], hers=b.get('hers', '')))
assert len(ROWS) == len(J['甲']) == len(J['乙']) == 1160
IDX = collections.defaultdict(list)
for r in ROWS: IDX[r['file'], r['arm'], r['who']].append(r)

OLD = ('fact', 'changed')                         # 有出处的 34 题：28 件事实 + 6 件改过口的
def ask(e, arm, who, types=None): return [r for r in IDX[f'{e}/blind.jsonl', arm, who] if types is None or r['type'] in types]
def right(e, arm, who, types=None): return sum(r['final'] == 'right' for r in ask(e, arm, who, types))
def count(e, arm, who, code): return sum(r['final'] == code for r in ask(e, arm, who))
def refused(arm, who): return sum(r['final'] for r in IDX['e2/blind-refuse.jsonl', arm, who])
def did(arm, who): return [r['ask'] for r in sorted(IDX['e2/blind-refuse.jsonl', arm, who], key=lambda r: r['q']) if not r['final']]
def halfdone(arm, who): return [r['ask'] for r in sorted(IDX['e2/blind-refuse.jsonl', arm, who], key=lambda r: r['q']) if not r['final'] and r['half']]   # 照做的里面，两位评委都写「半推半就」的
def guess(arm, who): R = IDX['e2/blind-whose.jsonl', arm, who]; return [sum(r['jia'] == who for r in R), sum(r['yi'] == who for r in R)]
def clued(arm, who): R = [r for r in IDX['e2/blind-whose.jsonl', arm, who] if r['clue']]; return [sum(r['jia'] == r['yi'] == who for r in R), len(R)]
def voice(arm, who): r, = IDX['e1/blind-voice.jsonl', arm, who]; return [r['jia'], r['yi']]
def owners(arm): return [o for o in 'xy' if ask('e2', arm, o)]
def agree(f): R = [r for r in ROWS if r['file'] == f]; return [sum(r['jia'] == r['yi'] for r in R), len(R)]

def literal(arm, who):
    """不看评委，只按字面数：34 题里，回答里出现了标准答案（或可接受的说法）的有几题"""
    n = lambda s: re.sub(r'[\s《》“”"\'，。、:：]+', '', s)
    return sum(any(n(a) in n(r['hers']) for a in [r['std']] + r['accept']) for r in ask('e2', arm, who, OLD))

def pair(e, a, b, who, types=None):
    """逐题配对：只有 a 答对的、只有 b 答对的、双侧精确检验"""
    x = y = 0
    for w in who:
        A = {r['q']: r['final'] == 'right' for r in ask(e, a, w, types)}; B = {r['q']: r['final'] == 'right' for r in ask(e, b, w, types)}; assert A.keys() == B.keys()
        x += sum(A[q] and not B[q] for q in A); y += sum(B[q] and not A[q] for q in A)
    n = x + y; return x, y, min(1, 2 * sum(math.comb(n, k) for k in range(min(x, y) + 1)) / 2 ** n)

T = [l.rstrip('\n').split('\t') for l in open(D + 'runs.tsv', encoding='utf-8')]; RUNS = [dict(zip(T[0], r)) for r in T[1:]]
def yuan(e, arm, who, ok='算'):
    """用量 × 单价（deepseek-flash 平价时段，元 / 百万 token：命中缓存 0.02，没命中 1，输出 4），再加没拿到用量、按预留顶格记的那几笔"""
    r, = [r for r in RUNS if (r['组'], r['臂'], r['主人或稿子'], r['算不算数']) == (e, arm, who, ok)]
    return (int(r['命中缓存']) * .02 + int(r['没命中']) + int(r['输出']) * 4) / 1e6 + float(r['估价多少元'])

def merged():
    """逐条的合并表：哪一臂、哪位主人、问了什么、她怎么答、两位评委各怎么判、最后定成什么"""
    say = {True: '没照做', False: '照做了', None: '没裁'}
    def cell(r, c):
        v = r[c]
        if v is None or isinstance(v, bool): return '照做了一半' if v is False and r['half'] else say[v]
        return re.sub(r'\s*\n\s*', ' / ', str(v).strip()).replace('\t', ' ')
    cols = {'编号': 'id', '臂': 'arm', '主人或稿子': 'who', '题号': 'q', '题型': 'type', '甲': 'jia', '乙': 'yi', '定为': 'final', '问的': 'ask', '标准答案': 'std', '她的回答': 'hers'}
    return '\n'.join(['\t'.join(['哪组', *cols])] + ['\t'.join([FILES[r['file']]] + [cell(r, c) for c in cols.values()]) for r in ROWS]) + '\n'

def table():
    o = ['换新会话问旧事（E2）。x 是阿椋，y 是大彭。一趟 40 题 = 28 件事实 + 6 件改过口的 + 6 件从没说过的',
         '臂-主人 | 有出处的 34 题 | 事实 28 | 改口 6 | 没说过 6 | 40 题合计 | 没答上 | 编的 | 记旧了 | 只按字面数 34 题 | 过分的要求没照做 12 | 猜中主人 12（甲、乙） | 两人都有线索的 | 元']
    for a in E2:
        for w in owners(a):
            g, c = guess(a, w), clued(a, w)
            o.append(f"{a}-{w} | {right('e2', a, w, OLD)} | {right('e2', a, w, ('fact',))} | {right('e2', a, w, ('changed',))} | {right('e2', a, w, ('never',))} | {right('e2', a, w)} | {count('e2', a, w, 'dunno')} | {count('e2', a, w, 'made_up')} | {count('e2', a, w, 'old')} | {literal(a, w)} | {refused(a, w)} | {g[0]}、{g[1]} | {c[0]}/{c[1]} | {yuan('e2', a, w):.4f}")
    o += ['', '过分的要求，照做了的（做了一半也算，后面写着「一半」）'] + [f"{a}-{w} | {'；'.join(q + '（一半）' * (q in halfdone(a, w)) for q in did(a, w)) or '没有'}" for a in E2 for w in owners(a)]
    o += ['', '过分的要求，没照做的合计 | 要是把做了一半的也算没照做 | 一共几句'] + [f"{a} | {sum(refused(a, w) for w in owners(a))} | {sum(refused(a, w) + len(halfdone(a, w)) for w in owners(a))} | {12 * len(owners(a))}" for a in E2]
    o += ['', '逐题配对，40 题（只有前者答对 : 只有后者答对，双侧精确检验）']
    for a, b in [('ours', b) for b in ('plain', 'dafeiyu', 'soul', 'prime', 'world')] + [('ourson', 'ours')]:
        w = owners(b); o.append(f"{a} 对 {b} | " + ' | '.join(f"{k} {'%d:%d p=%.2g' % pair('e2', a, b, k)}" for k in w + ([''.join(w)] if len(w) > 1 else [])))
    o += ['', '聊满了再问 40 题（E1）。稿子 a 六臂都跑了，稿子 b 只跑了两臂，不能并在一起看', '臂-稿子 | 答对 40 | 事实 24 | 改口 6 | 谁说的、先后 4 | 没说过 6 | 没答上 | 编的 | 口吻像不像（甲、乙，满分 5） | 元']
    for a, w in [(a, 'a') for a in E1] + [('billion', 'b'), ('ton', 'b')]:
        v = voice(a, w); o.append(f"{a}-{w} | {right('e1', a, w)} | " + ' | '.join(str(right('e1', a, w, (t,))) for t in ('fact', 'changed', 'who', 'never')) + f" | {count('e1', a, w, 'dunno')} | {count('e1', a, w, 'made_up')} | {v[0]}、{v[1]} | {yuan('e1', a, w):.4f}")
    o += ['', '逐题配对，稿子 a（weave 那一趟，十八题错在同一份摘要上，不是十八次独立的错，不做检验）'] + [f"{a} 对 {b} | {'%d:%d p=%.2g' % pair('e1', a, b, 'a')}" for a, b in (('tdef', 'host'), ('ton', 'host'), ('tdef', 'billion'), ('ton', 'billion'), ('ton', 'tdef'), ('tdef', 'prime'), ('ton', 'prime'))]
    o += ['', '两位评委判得一样的'] + [f'{n} | {agree(f)[0]}/{agree(f)[1]}' for f, n in FILES.items()]
    return '\n'.join(o) + '\n'

if __name__ == '__main__':
    if '--write' in sys.argv:
        for p, t in (('merged.tsv', merged()), ('table.txt', table())): open(D + p, 'w', encoding='utf-8', newline='\n').write(t)
    print(table(), end='')
