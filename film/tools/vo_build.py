"""配音 → data/vo.json。用法：python tools/vo_build.py vo/lines.json
lines.json: [{id, text, file(不带后缀), start, speaker, trim(默认 true), speed(默认 1)}]，file 指向 tts.py 产出的 .mp3 + .align.json
做的事：去掉首尾静音 → 可选整体加速(音高一起上去) → 响度统一 → 写 audio/vo/<id>.wav；逐字时间换算 → 口型序列 vis、字时间 words、60fps 音量 env。"""
import json, sys, re, os, subprocess, numpy as np, soundfile as sf, pyloudnorm as pl
from pypinyin import pinyin, Style
SR = 48000
def load(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, np.float32).copy()
def shapes(ch):
    """一个字 → [(相对时刻 0-1, 口型, 开口度)]"""
    ini = pinyin(ch, style=Style.INITIALS, strict=False)[0][0]; fin = pinyin(ch, style=Style.FINALS, strict=False)[0][0]
    if not fin: return [(0, 'x', 0)]
    out = []; t0 = 0
    if ini in ('b', 'p', 'm'): out.append((0, 'm', 0)); t0 = .22
    elif ini == 'f': out.append((0, 'n', .3)); t0 = .2
    M = {'a': 'a', 'ia': 'ia', 'ua': 'ua', 'o': 'o', 'uo': 'uo', 'e': 'e', 'ie': 'ie', 've': 've', 'ue': 've', 'ai': 'ai', 'uai': 'uai', 'ei': 'ei', 'uei': 'uei', 'ui': 'uei', 'ao': 'ao', 'iao': 'iao', 'ou': 'ou', 'iou': 'iou', 'iu': 'iou', 'i': 'i', 'u': 'u', 'v': 'v', 'er': 'e', '-i': 'i'}
    n = bool(re.search(r'n(g)?$', fin)); ng = fin.endswith('ng'); b = re.sub(r'n(g)?$', '', fin) if n else fin
    if ng and b == 'o': b = 'u'
    if fin in ('en', 'eng', 'uen', 'un'): b = b.replace('un', 'u') + ('e' if fin in ('uen', 'un') and 'e' not in b else '')
    seq = {'a': 'a', 'o': 'o', 'e': 'e', 'i': 'i', 'u': 'u', 'v': 'v', 'ü': 'v'}; vs = [seq[c] for c in b if c in seq] or ['e']; k = len(vs)
    for i, v in enumerate(vs):
        amp = 1 if v in 'ae' or k == 1 else (.55 if i == 0 or i == k - 1 else 1)
        if k > 1 and i == k - 1 and v in 'iou': amp = .7
        out.append((t0 + (.82 - t0) * i / max(1, k), v, amp))
    if n: out.append((.72, 'n', .45))
    return out
def build(spec):
    L = json.load(open(spec)); out = {'lines': {}, 'order': []}; meter = pl.Meter(SR); root = os.path.dirname(os.path.abspath(spec)); film = os.path.join(root, '..') if os.path.basename(root) == 'vo' else '.'
    for l in L:
        f = l['file'] if os.path.isabs(l['file']) else os.path.join(film, l['file']); y = load(f + '.mp3'); al = json.load(open(f + '.align.json'))['alignment']; sp = l.get('speed', 1)
        cs = [(c, a, b) for c, a, b in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds'])]; txt = ''.join(c for c, _, _ in cs); keep = [True] * len(cs)
        for m in re.finditer(r'\[[^\]]*\]', txt):
            for i in range(*m.span()): keep[i] = False
        cs = [c for c, k in zip(cs, keep) if k]
        hop = SR // 200; r = np.sqrt(np.convolve(y ** 2, np.ones(hop * 2) / (hop * 2), 'same'))[::hop]; on = np.where(r > max(r.max() * .02, 10 ** (-50 / 20)))[0]; a = max(0, on[0] * hop / SR - .02); b = min(len(y) / SR, on[-1] * hop / SR + .12)
        if l.get('trim', True) is False: a, b = 0, len(y) / SR
        y = y[int(a * SR):int(b * SR)]
        if sp != 1: n = int(len(y) / sp); import scipy.signal as ss; y = ss.resample_poly(y, 1000, int(round(1000 * sp))).astype(np.float32)
        lu = meter.integrated_loudness(np.pad(y, (0, max(0, SR // 2 - len(y) + 1)))) if len(y) > SR * .45 else -20; g = 10 ** ((l.get('lufs', -18) - (lu if np.isfinite(lu) else -20)) / 20); y = y * min(g, .94 / (np.abs(y).max() + 1e-6)); fi = int(.008 * SR); y[:fi] *= np.linspace(0, 1, fi); fo = int(.04 * SR); y[-fo:] *= np.linspace(1, 0, fo)
        os.makedirs(os.path.join(film, 'audio/vo'), exist_ok=True); sf.write(os.path.join(film, f"audio/vo/{l['id']}.wav"), y, SR, subtype='PCM_24')
        words, vis = [], []
        for i, (c, s, e) in enumerate(cs):
            s, e = (s - a) / sp, (e - a) / sp
            if not re.match(r'[\u4e00-\u9fffA-Za-z0-9]', c): 
                if words and re.match(r'[，。？！、…：；—]', c): vis.append([round(max(0, s), 3), 'x', 0]); 
                continue
            words.append({'c': c, 'start': round(max(0, s), 3), 'end': round(max(0, e), 3)})
            for r0, v, k in shapes(c): vis.append([round(max(0, s + (e - s) * r0), 3), v, k])
        if words: vis.append([round(words[-1]['end'], 3), 'x', 0])
        n = int(np.ceil(len(y) / SR * 60)) + 1; h = SR // 60; env = [float(np.sqrt(np.mean(y[i * h:i * h + h * 2] ** 2))) if i * h < len(y) else 0 for i in range(n)]; mx = max(env) or 1; env = [round(min(1, e / mx), 3) for e in env]
        st = l.get('start', 0); D = len(y) / SR
        out['lines'][l['id']] = {'start': round(st, 3), 'end': round(st + D, 3), 'dur': round(D, 3), 'text': l['text'], 'speaker': l.get('speaker', 'her'), 'sub': l.get('sub', l['text']), 'words': [{'c': w['c'], 'start': round(st + w['start'], 3), 'end': round(st + w['end'], 3)} for w in words], 'vis': vis, 'env': env, 'fx': l.get('fx', ''), 'gain': l.get('gain', 0)}; out['order'].append(l['id'])
    return out
if __name__ == '__main__':
    o = build(sys.argv[1]); dst = sys.argv[2] if len(sys.argv) > 2 else 'data/vo.json'; json.dump(o, open(dst, 'w'), ensure_ascii=False); print(dst, *(f"{k}:{v['start']}-{v['end']}" for k, v in o['lines'].items()))
