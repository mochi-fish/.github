"""fontcheck.cjs 的后半：按 base.css 的 @font-face 逐字查 cmap，列出掉到系统字体的字"""
import re, json, os
from fontTools.ttLib import TTFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); F = {}
for m in re.finditer(r'@font-face\{([^}]*)\}', open('src/base.css').read()):
    d = dict(x.split(':', 1) for x in m[1].split(';') if ':' in x); fam = d['font-family'].strip('"\' '); wt = int(d.get('font-weight', 400) if str(d.get('font-weight', 400)).isdigit() else 400); p = re.search(r'url\(/?([^)]*)\)', d['src'])[1]; ur = None
    if 'unicode-range' in d: ur = [(int(a, 16), int(b or a, 16)) for a, b in re.findall(r'U\+([0-9A-Fa-f]+)(?:-([0-9A-Fa-f]+))?', d['unicode-range'])]
    F.setdefault(fam, []).append((wt, p, ur))
C = {}; cm = lambda p: C.setdefault(p, set(TTFont(p, lazy=True).getBestCmap())); bad = n = 0; miss = {}
def has(fam, wt, c):
    for w, p, ur in sorted(F.get(fam, []), key=lambda f: abs(f[0] - wt)):
        if ur and not any(a <= c <= b for a, b in ur): continue
        if c in cm(p): return True
    return False
for k, chars in json.load(open('out/_fonts.json')):
    fam, wt = k.rsplit('|', 1); L = [x.strip().strip('"\'') for x in fam.split(',')]; un = [x for x in L if x not in F and x not in ('sans-serif', 'serif', 'monospace', 'system-ui')]
    for c, wh in chars:
        n += 1
        if ord(c) < 33 or c in '\u200b\u200d\ufe0f\u3000\xa0': continue
        if not any(has(x, float(wt), ord(c)) for x in L): miss.setdefault((fam, wt), []).append((c, wh))
    if un and not any(x in F for x in L): print('字体名没声明：', fam, wt, '例：', chars[0][1])
for (fam, wt), l in sorted(miss.items(), key=lambda x: -len(x[1])):
    bad += len(l); print(f'{fam} {wt}：', '  '.join(f'「{c}」({wh})' for c, wh in l[:14]), f'…共 {len(l)}' if len(l) > 14 else '')
print(f'查了 {n} 个「字体×字」，掉出自带字体的 {bad} 个')
