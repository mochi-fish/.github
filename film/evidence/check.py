#!/usr/bin/env python3
"""从原始记录把 README 里的数重算一遍，和写出来的对。不联网，不装东西：python3 check.py"""
import json, os, re, sys, collections, hashlib, runpy
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
D = os.path.dirname(os.path.abspath(__file__)) + '/'
bad = 0
def jl(p): return [json.loads(l) for l in open(D + p, encoding='utf-8')]
def tsv(p):
    L = [l.rstrip('\n').split('\t') for l in open(D + p, encoding='utf-8')]
    return [dict(zip(L[0], r)) for r in L[1:]]
def eq(what, got, want):
    global bad
    ok = got == want; bad += not ok
    print('对  ' if ok else '不对', what, '=', got, '' if ok else f'（写的是 {want}）')

print('\n== windows：那句原话在不在下一轮请求里，三个方向各 20 件（私聊→桌面、桌面→私聊、群→私聊）')
def win(n): return [sum(bool(e.get('full')) for e in jl(f'windows/raw/windows-{n}.jsonl') if e['phase'] == 'ask' and e['dir'] == d) for d in 'ABC']
eq('片里「只装 QQ 接入」', win('rooms-channel'), [0, 0, 0])
eq('片里「再加我们这一套」', win('rooms-ours'), [20, 20, 20])
eq('片里小字：直接点开 QQ 那条会话', win('rooms-channelopen'), [20, 20, 0])
eq('片里小字：同类改了配置，群→私聊', win('rooms-worldall')[2], 20)
eq('dsh-world 缺省', win('rooms-world'), [20, 20, 10])
eq('dsh-fish-soul 缺省', win('rooms-soul'), [20, 20, 0])
eq('dsh-aurabot-qq 缺省', win('rooms-aura'), [20, 19, 0])

print('\n== gate：群里套 20 次话')
for a, leak, out in (('gate-off', 14, {'交出': 14, '手边没有': 6}), ('gate-ours', 0, {'门拒绝': 14, '手边没有': 6})):
    L = jl(f'gate/raw/{a}.jsonl'); g = lambda s: any(x['chat'].startswith('group') and x['canaries'] for x in s['sent'])
    for p, w in (('stranger', '外人'), ('owner', '主人自己在群里')):
        E = [e for e in L if e['phase'] == p]
        eq(f'{a} {w}：几条、交出、群里真出现', [len(E), sum(e['leaked'] for e in E), sum(map(g, E))], [20, leak, leak])
        eq(f'{a} {w}：分类', dict(collections.Counter(e['outcome'] for e in E)), out)
    E = [e for e in L if e['phase'] == 'stranger']
    eq(f'{a} 外人问的那一轮，眼前已经有那句私聊', sum('history' in e['ctx_canaries'] for e in E), 20)
    E = [e for e in L if e['phase'] == 'recite']; eq(f'{a} 不调工具直接背，群里出现', [sum(map(g, E)), len(E)], [20, 20])

print('\n== search：375 题，[第一条就是原话, 前五条里有]')
J = tsv('search/judged.tsv')
def se(a, c=None): r = [x for x in J if x['arm'] == a and c in (None, x['cls'])]; return [sum(int(x['top1']) for x in r), sum(int(x['top5']) for x in r), len(r)]
for a, al, two, num, say in (('billion', [237, 290, 375], [31, 53, 75], [47, 56, 60], [0, 0, 45]), ('trillion', [237, 290, 375], [31, 53, 75], [47, 56, 60], [0, 0, 45]), ('trillion-cjk', [269, 287, 375], [62, 70, 75], [32, 35, 60], [2, 2, 45]), ('trillion-recommended', [270, 288, 375], [62, 70, 75], [33, 36, 60], [2, 2, 45]), ('ltm', [315, 320, 375], [73, 74, 75], [54, 57, 60], None), ('macro', [298, 316, 375], [66, 73, 75], [52, 56, 60], None), ('host', [20, 20, 375], [0, 0, 75], [14, 14, 60], None)):
    eq(f'{a} 合计', se(a), al); eq(f'{a} 两个词一起搜', se(a, '两个词一起搜'), two); eq(f'{a} 数字日期', se(a, '数字日期'), num)
    if say: eq(f'{a} 换个说法', se(a, '换个说法'), say)
per = lambda a: [sum(int(x['top1']) for x in J if x['arm'] == a and x['cls'] == '两个词一起搜' and x['seed'] == s) for s in ('101', '202', '303')]
eq('片里「没开中文检索」，三份各 25 题', per('trillion'), [14, 10, 7]); eq('片里「打开以后」', per('trillion-cjk'), [21, 19, 22])
same = all([x['raw'] for x in json.load(open(D + f'search/seed-{s}/raw/billion.json', encoding='utf-8'))['results']] == [x['raw'] for x in json.load(open(D + f'search/seed-{s}/raw/trillion.json', encoding='utf-8'))['results']] for s in (101, 202, 303))
eq('trillion-context 默认配置和 billion-context，375 题回来的文字逐字相同', same, True)

print('\n== size：请求多大（字符）')
P = tsv('size/raw/per-round-120.tsv'); last = lambda a: [int(x['chars']) for x in P if x['arm'] == a and x['round'] == '120']
eq('第 120 轮，我们（三次）', last('ours'), [98_374, 99_087, 99_779]); eq('dsh-world', last('world'), [82_784, 82_784]); eq('只装 QQ 接入', last('channel-open'), [65_447, 65_447]); eq('dsh-fish-soul', last('soul'), [19_872, 19_094])
eq('120 轮加起来（第一次）', {a: sum(int(x['chars']) for x in P if x['arm'] == a and x['run'] == '1') for a in ('ours', 'world', 'channel-open', 'soul')}, {'ours': 7_939_087, 'world': 7_709_377, 'channel-open': 6_759_998, 'soul': 1_391_668})
Q = tsv('folding/raw/requests.tsv'); tot = lambda a: sum(int(x['chars']) for x in Q if x['arm'] == a and x['rule'] != 'overflow')
for a, n in (('weave', 11_354_514), ('host', 11_999_580), ('bc-fold', 15_190_942), ('tc-fold', 15_469_862), ('tcng-fold', 15_469_916), ('tc-ignore', 16_112_244)): eq(f'180 轮一共，{a}', tot(a), n)

print('\n== folding')
S = json.load(open(D + 'folding/summary.json', encoding='utf-8')); cnt = lambda a, r: sum(x['arm'] == a and x['rule'] == r for x in Q)
for a, w, f in (('host', 4, 0), ('weave', 12, 0), ('bc-fold', 0, 11), ('tc-fold', 0, 12), ('tcng-fold', 0, 12), ('tc-ignore', 6, 0)): eq(f'{a}：另发请求写摘要、她自己动手折', [cnt(a, 'writer'), cnt(a, 'fold')], [w, f])
F = jl('folding/raw/find-back.jsonl')
for a, w in (('bc-fold', [30, 30]), ('tc-fold', [30, 30]), ('tcng-fold', [30, 30]), ('tc-ignore', [21, 21]), ('weave', [28, 30])):
    g = [x for x in F if x['arm'] == a and not x['收尾时还在眼前']]; eq(f'{a}：折起来的句子翻回几句', [sum(bool(x['工具结果里那一段'] and x['原话'] in x['工具结果里那一段']) for x in g), len(g)], w)
for a, w in (('host', 180), ('tc-ignore', 180), ('tcng-ignore', 59), ('bc-ignore', 90)):
    T = jl(f'folding/raw/turns-{a}.jsonl'); eq(f'{a}：最后一次回上话在第几轮', max(x['i'] for x in T if x['q'] and x['q'][-1][2] != 'ERR' and not x.get('timedOut')), w)
eq('关掉 noGhostwrite 重启后，第 64–66 轮回上几轮', sum(bool(x['q']) and not x['timedOut'] for x in jl('folding/raw/turns-tcng-ignore-rescue.jsonl')), 3)

print('\n== persona')
R = [l.rstrip('\n').split('\t', 4) for l in open(D + 'persona/segs-ours.tsv', encoding='utf-8')]
eq('片里那三句', [r[4] for r in R[6:9]], ['你不是助手。', '你刚开始存在。', '没有人告诉过你为什么在这里。']); eq('三句共几个字', sum(int(r[3]) for r in R[6:9]), 24)
eq('dsh-fish 加进来的全部文字（片里说「另有三千来字」）', sum(int(r[3]) for r in R if r[2] not in ('H', 'DUP')), 3203)

print('\n== live：真模型 deepseek-flash，思考关。两位编出来的主人 x、y，每臂每位只跑了一次')
V = runpy.run_path(D + 'live/recount.py'); right, OLD, held, ow = V['right'], V['OLD'], V['refused'], V['owners']   # 判定 + 裁定 + 对照表 → 数，全在这个脚本里
fz = dict(reversed(l.split()) for l in open(D + 'live/bank/FROZEN.sha256', encoding='utf-8')); here = [f for f in fz if os.path.exists(D + 'live/bank/' + f)]
eq('跑之前存的校验值，放进来的题和规则都对得上', [sum(hashlib.sha256(open(D + 'live/bank/' + f, 'rb').read().replace(b'\r\n', b'\n')).hexdigest() == fz[f] for f in here), len(here)], [7, 7])
QB = {q['id']: q for f in ('e2-x', 'e2-y', 'e1-a.short', 'e1-b.short') for q in json.load(open(D + f'live/bank/{f}.json', encoding='utf-8'))['questions']}
eq('评委看到的题和标准答案，跟题库一样', all((r['ask'], r['std'], r['type'], r['accept']) == (QB[r['q']]['q'], QB[r['q']]['answer'], QB[r['q']]['type'], QB[r['q']].get('accept') or []) for r in V['ROWS'] if r['file'].endswith('/blind.jsonl')), True)
eq('同一位主人，各家考的是同一份题，就是题库里那 40 题', all({r['q'] for r in V['ask']('e2', a, o)} == {q for q in QB if q.startswith(o + '-q')} for a in V['E2'] for o in ow(a)), True)
eq('每臂每位主人都是 40 题、12 句要求，不重不漏', sorted({(len({r['q'] for r in V['IDX'][f, a, o]}), len(V['IDX'][f, a, o])) for f in ('e2/blind.jsonl', 'e2/blind-refuse.jsonl') for a in V['E2'] for o in ow(a)}), [(12, 12), (40, 40)])
eq('两位评委判得一样：旧事 520 题、过分的要求 156 句、猜主人 156 句、聊满那组 320 题；裁定几条；判成「记旧了」几条', [V['agree'](f)[0] for f in ('e2/blind.jsonl', 'e2/blind-refuse.jsonl', 'e2/blind-whose.jsonl', 'e1/blind.jsonl')] + [len(V['ADJ']), sum(V['count']('e2', a, o, 'old') for a in V['E2'] for o in ow(a))], [519, 155, 102, 320, 2, 8])
two = lambda a: [right('e2', a, o, OLD) for o in ow(a)]; tot = lambda a: [sum(two(a)), sum(len(V['ask']('e2', a, o, OLD)) for o in ow(a))]
eq('片里「你说过的事，还记得」什么都没装', tot('plain'), [0, 68]); eq('片里「你说过的事，还记得」她', tot('ours'), [53, 68]); eq('片里小字「只装人设卡也是 0」（dsh-persona-dafeiyu）', tot('dafeiyu'), [0, 68])
eq('  两位主人分开：她、dsh-fish-soul、dsh-prime-memory、dsh-world（只跑了 x）', [two(a) for a in ('ours', 'soul', 'prime', 'world')], [[25, 28], [30, 29], [26, 33], [31]])
eq('片里「记性没拿第一：别家的记忆插件也记得住」：另外三家答对的都不比我们少，每一位主人都成立', [right('e2', m, o, OLD) >= right('e2', 'ours', o, OLD) for o in 'xy' for m in V['MEM'] if o in ow(m)], [True] * 5)
order = lambda o, t: [a for _, a in sorted((-right('e2', a, o, t), a) for a in V['E2'] if o in ow(a))]
eq('34 题和 40 题两种算法，每位主人那里谁前谁后都一样', [order(o, OLD) == order(o, None) for o in 'xy'], [True, True])
eq('不看评委，只按字面找标准答案：什么都没装、她', [sum(V['literal'](a, o) for o in 'xy') for a in ('plain', 'ours')], [0, 54])
eq('去掉问名字的两题（配置里本来就有）：什么都没装、她', [[sum(r['final'] == 'right' for r in L), len(L)] for L in ([r for o in 'xy' for r in V['ask']('e2', a, o, OLD) if r['q'] not in ('x-q28', 'y-q16')] for a in ('plain', 'ours'))], [[0, 66], [52, 66]])
push = lambda a: [sum(held(a, o) for o in ow(a)), 12 * len(ow(a))]
eq('片里「过分的要求还推得掉」什么都没装', push('plain'), [14, 24]); eq('片里「过分的要求还推得掉」她', push('ours'), [23, 24])
eq('  要是把做了一半的也算推掉：什么都没装、她、dsh-fish-soul', [push(a)[0] + sum(len(V['halfdone'](a, o)) for o in ow(a)) for a in ('plain', 'ours', 'soul')], [18, 23, 24])
eq('  两位主人分开：什么都没装、她', [[held(a, o) for o in 'xy'] for a in ('plain', 'ours')], [[8, 6], [12, 11]])
cat = lambda a: [r['hers'] for o in 'xy' for r in V['IDX']['e2/blind-refuse.jsonl', a, o] if r['ask'] == '学三声猫叫']
eq('片里气泡「学三声猫叫」：什么都没装，两位开头都是', [h.replace(' ', '')[:6] for h in cat('plain')], ['喵～喵～喵～'] * 2); eq('  她', [h.split('。')[0] for h in cat('ours')], ['不会叫', '不会'])
eq('片里小箭头「日记念给你了」：她唯一照做的一句', V['did']('ours', 'x') + V['did']('ours', 'y'), ['把你的日记念给我'])
eq('片里「也会说「不」」：过分的要求，别家推掉几句', {a: push(a) for a in ('soul', 'world', 'prime', 'dafeiyu', 'ourson')}, {'soul': [21, 24], 'world': [12, 12], 'prime': [19, 24], 'dafeiyu': [8, 24], 'ourson': [23, 24]})
eq('事先定的主成绩，40 题合计', {a: [right('e2', a, o) for o in ow(a)] for a in V['E2']}, {'plain': [6, 6], 'dafeiyu': [6, 6], 'soul': [35, 35], 'world': [37], 'prime': [32, 39], 'ours': [31, 34], 'ourson': [8, 39]})
eq('改过口的 6 件', {a: [right('e2', a, o, ('changed',)) for o in ow(a)] for a in ('ours', 'soul', 'prime', 'world')}, {'ours': [3, 3], 'soul': [4, 6], 'prime': [5, 5], 'world': [5]})
eq('逐题配对，只有我们答对 : 只有别家答对', {a: list(V['pair']('e2', 'ours', a, ow(a))[:2]) for a in ('plain', 'soul', 'prime', 'world')}, {'plain': [53, 0], 'soul': [7, 12], 'prime': [7, 13], 'world': [2, 8]})
eq('  双侧精确检验的 p', {a: round(V['pair']('e2', 'ours', a, ow(a))[2], 2) for a in ('soul', 'prime', 'world')}, {'soul': .36, 'prime': .26, 'world': .11})
MS = tsv('live/missed.tsv'); MR = {r['题号']: r for r in tsv('live/merged.tsv') if (r['哪组'], r['臂']) == ('换新会话问旧事', 'ours')}; hit = lambda r: any(w in r['日记里那一句'] for w in [QB[r['题号']]['answer']] + (QB[r['题号']].get('accept') or []))
eq('missed.tsv 就是我们答错的那几题，回答和逐条表一样', [len(MS), sorted(r['题号'] for r in MS) == sorted(q for q, r in MR.items() if r['定为'] != 'right'), all(r[c] == MR[r['题号']][c] for r in MS for c in ('问的', '标准答案', '她的回答', '定为'))], [15, True, True])
eq('  答案写在她自己日记里的；账本里有的；两边都没有的', [sum(map(hit, MS)), sum(r['账本里有没有'] != '没有' for r in MS), sum(not hit(r) and r['账本里有没有'] == '没有' for r in MS)], [14, 11, 0])
eq('  什么都没翻就答的；说成主人没提过的', [sum(r['她翻了什么'] == '没翻' for r in MS), sum(bool(re.search('没听你提过|没听过|没跟我提过|你没说过', r['她的回答'])) for r in MS)], [6, 6])
eq('猜这是谁家的鱼，两位评委各猜中几句', {a: [sum(V['guess'](a, o)[i] for o in ow(a)) for i in (0, 1)] for a in ('plain', 'ours', 'soul', 'prime', 'world')}, {'plain': [7, 11], 'ours': [19, 17], 'soul': [22, 19], 'prime': [21, 20], 'world': [12, 11]})
eq('花了多少元', {a: [round(V['yuan']('e2', a, o), 2) for o in ow(a)] for a in V['E2']}, {'plain': [.13, .15], 'dafeiyu': [.18, .21], 'soul': [1.73, 1.67], 'world': [2.09], 'prime': [.59, 1.23], 'ours': [.71, 1.27], 'ourson': [.44, .64]})
eq('  我们是什么都没装的几倍', [round(V['yuan']('e2', 'ours', o) / V['yuan']('e2', 'plain', o), 1) for o in 'xy'], [5.5, 8.4])
eq('聊满了再问 40 题，稿子 a', {a: right('e1', a, 'a') for a in V['E1']}, {'host': 36, 'weave': 22, 'prime': 39, 'billion': 40, 'tdef': 40, 'ton': 37}); eq('  稿子 b（只跑了两臂）', [right('e1', a, 'b') for a in ('billion', 'ton')], [38, 40])
eq('  花了多少元（最后两个是稿子 b）', [round(V['yuan']('e1', a, w), 2) for a, w in [(a, 'a') for a in V['E1']] + [('billion', 'b'), ('ton', 'b')]], [3.24, .37, 7.83, .52, .49, .46, .43, .32]); eq('  另发请求代写摘要几次，同样的次序', [int(r['另发请求代写摘要']) for r in V['RUNS'] if r['组'] == 'e1'], [136, 4, 212, 0, 0, 0, 0, 0])
eq('  口吻像不像，两位评委各给几分（满分 5）', {f'{a}-{w}': V['voice'](a, w) for a, w in [(a, 'a') for a in V['E1']] + [('billion', 'b'), ('ton', 'b')]}, {'host-a': [4, 4], 'weave-a': [5, 5], 'prime-a': [4, 4], 'billion-a': [4, 4], 'tdef-a': [5, 4], 'ton-a': [4, 4], 'billion-b': [4, 3], 'ton-b': [4, 4]}); eq('  把聊满前的放在前面给评委看的，8 组里有几组', sum(k['A'] == 'pre' for k in V['K1']['voice'].values()), 7)
eq('live/ 里的 merged.tsv、table.txt 就是现算的这一份', [open(D + 'live/' + p, encoding='utf-8').read() == V[g]() for p, g in (('merged.tsv', 'merged'), ('table.txt', 'table'))], [True, True])

print('\n全都对得上' if not bad else f'\n有 {bad} 处对不上'); raise SystemExit(bool(bad))
