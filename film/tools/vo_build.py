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
def heard(wav, local=False):
    """听写成品音频，拿真实的逐字时间（按音频内容缓存）。配音接口自带的对齐不准，差得最多有一秒多"""
    import hashlib; k = hashlib.sha1(open(wav, 'rb').read()).hexdigest()[:16]; d = os.path.join(os.path.dirname(wav), '../../vo/stt'); os.makedirs(d, exist_ok=True); c = os.path.join(d, k + '.json')
    if local and not os.path.exists(c): raise SystemExit('这句标了只许本机听，却没有对好字：' + wav)
    if not os.path.exists(c):
        for _ in range(3):
            r = subprocess.run(['curl', '-sS', '-m', '60', '-X', 'POST', 'https://api.us.elevenlabs.io/v1/speech-to-text', '--form-string', 'model_id=scribe_v2', '--form-string', 'language_code=zho', '--form-string', 'timestamps_granularity=character', '--form-string', 'tag_audio_events=false', '-F', 'file=@' + wav], capture_output=True, text=True)
            try: j = json.loads(r.stdout); j['words']; break
            except Exception: j = None
        if not j: return []
        json.dump({'text': j['text'], 'words': j['words']}, open(c, 'w'), ensure_ascii=False)
    out = []
    for w in json.load(open(c))['words']:
        for q in (w.get('characters') or [w]):
            if re.match(r'[\u4e00-\u9fffA-Za-z0-9]', q['text']): out.append((q['text'], q['start'], q['end']))
    return out
def real_words(wav, text, y, local=False):
    """台词的每个字 → 真实开口/收口时刻。字数对不上时按拼音对齐，中间的均分"""
    import difflib; from pypinyin import lazy_pinyin
    cs = [c for c in text if re.match(r'[\u4e00-\u9fffA-Za-z0-9]', c)]; H = heard(wav, local)
    if not H or not cs: return None
    got = [None] * len(cs)
    if len(H) == len(cs): got = [(s, e) for _, s, e in H]
    else:
        for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, [lazy_pinyin(c)[0] for c in cs], [lazy_pinyin(c)[0] for c, _, _ in H]).get_opcodes():
            if tag == 'equal' or (tag == 'replace' and i1 - i0 == j1 - j0):
                for k in range(i1 - i0): got[i0 + k] = H[j0 + k][1:]
    D = len(y) / SR; i = 0
    while i < len(cs):
        if got[i] is None:
            j = i
            while j < len(cs) and got[j] is None: j += 1
            a = got[i - 1][1] if i else .05; b = got[j][0] if j < len(cs) else min(D - .05, a + .2 * (j - i)); n = j - i
            for k in range(n): got[i + k] = (a + (b - a) * k / n, a + (b - a) * (k + 1) / n)
            i = j
        else: i += 1
    h = SR // 200; r = np.sqrt(np.convolve(y ** 2, np.ones(h * 3) / (h * 3), 'same'))[::h]; pk = r.max(); st = []
    for i, (s, e) in enumerate(got):
        a, b = max(0, int((s - .055) * 200)), max(1, int((s + .045) * 200))
        if i == 0:
            a = max(0, int((s - .12) * 200)); w = np.where(r[a:b + 6] > pk * .12)[0]; s2 = (a + (w[0] if len(w) else (b - a) // 2)) / 200
        else: s2 = (a + int(np.argmin(r[a:b]))) / 200 if b > a and b <= len(r) else s
        st.append(max(st[-1] + .04 if st else 0, s2))
    out = []
    for i, c in enumerate(cs):
        n = st[i + 1] if i + 1 < len(cs) else None; e = max(got[i][1], st[i] + .06); e = min(e, n) if n else min(e, D); e = n if n and n - e < .09 else e; out.append((c, st[i], e))
    return out
def align(todo):
    """不外传的录音：在本机把字对好，写成和听写一样的缓存"""
    import hashlib, tempfile; J = []
    for wav, text in todo:
        c = os.path.join(os.path.dirname(wav), '../../vo/stt', hashlib.sha1(open(wav, 'rb').read()).hexdigest()[:16] + '.json'); os.makedirs(os.path.dirname(c), exist_ok=True)
        if not os.path.exists(c): J.append({'key': c, 'wav': os.path.abspath(wav), 'text': text})
    if not J: return
    T = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(); json.dump(J, open(d + '/l.json', 'w'), ensure_ascii=False); r = subprocess.run([os.path.join(T, '../../ear/v/bin/python'), os.path.join(T, 'align.py'), d + '/l.json', d + '/r.json'], capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS='1'))
    if r.returncode: raise SystemExit('本机对字失败：' + r.stderr[-600:])
    for k, v in json.load(open(d + '/r.json')).items(): json.dump({'text': v['text'], 'words': [{'text': c, 'start': a, 'end': b} for c, a, b in v['words']]}, open(k, 'w'), ensure_ascii=False)
def build(spec, words=True):
    want = words; L = json.load(open(spec)); out = {'lines': {}, 'order': []}; meter = pl.Meter(SR); root = os.path.dirname(os.path.abspath(spec)); film = os.path.join(root, '..') if os.path.basename(root) == 'vo' else '.'
    for l in L:
        f = l['file'] if os.path.isabs(l['file']) else os.path.join(film, l['file']); y = load(f + ('.mp3' if os.path.exists(f + '.mp3') else '.wav')); al = json.load(open(f + '.align.json'))['alignment']; sp = l.get('speed', 1); fa = l.get('fast', 1)
        cs = [(c, a, b) for c, a, b in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds'])]; txt = ''.join(c for c, _, _ in cs); keep = [True] * len(cs)
        for m in re.finditer(r'\[[^\]]*\]', txt):
            for i in range(*m.span()): keep[i] = False
        cs = [c for c, k in zip(cs, keep) if k]
        hop = SR // 200; r = np.sqrt(np.convolve(y ** 2, np.ones(hop * 2) / (hop * 2), 'same'))[::hop]; on = np.where(r > max(r.max() * .02, 10 ** (-50 / 20)))[0]; a = max(0, on[0] * hop / SR - .02); b = min(len(y) / SR, on[-1] * hop / SR + .12)
        if l.get('trim', True) is False: a, b = 0, len(y) / SR
        y = y[int(a * SR):int(b * SR)]
        if sp != 1: n = int(len(y) / sp); import scipy.signal as ss; y = ss.resample_poly(y, 1000, int(round(1000 * sp))).astype(np.float32)
        if fa != 1:
            from pedalboard import time_stretch; y = np.asarray(time_stretch(y[None], SR, stretch_factor=fa, pitch_shift_in_semitones=0)).reshape(-1).astype(np.float32)
        sp *= fa
        lu = meter.integrated_loudness(np.pad(y, (0, max(0, SR // 2 - len(y) + 1)))) if len(y) > SR * .45 else -20; g = 10 ** ((l.get('lufs', -18) - (lu if np.isfinite(lu) else -20)) / 20); y = y * min(g, .94 / (np.abs(y).max() + 1e-6)); fi = int(.008 * SR); y[:fi] *= np.linspace(0, 1, fi); fo = int(.04 * SR); y[-fo:] *= np.linspace(1, 0, fo)
        os.makedirs(os.path.join(film, 'audio/vo'), exist_ok=True); sf.write(os.path.join(film, f"audio/vo/{l['id']}.wav"), y, SR, subtype='PCM_24')
        l['_'] = (y, cs, a, sp)
    if want: align([(os.path.join(film, f"audio/vo/{l['id']}.wav"), l['text']) for l in L if l.get('ears') == 'local'])
    for l in L:
        y, cs, a, sp = l.pop('_')
        words, vis = [], []; wav = os.path.join(film, f"audio/vo/{l['id']}.wav"); R = (real_words(wav, l['text'], y, l.get('ears') == 'local') if want else None) or [(c, (s - a) / sp, (e - a) / sp) for c, s, e in cs if re.match(r'[\u4e00-\u9fffA-Za-z0-9]', c)]
        if 'first' in l: R[0] = (R[0][0], l['first'], R[0][2])  # 开口先笑再说字的句子，听写只认得字，嘴得从笑声那会儿就动
        for i, (c, s, e) in enumerate(R):
            words.append({'c': c, 'start': round(max(0, s), 3), 'end': round(max(0, e), 3)})
            for r0, v, k in shapes(c): vis.append([round(max(0, s + (e - s) * r0), 3), v, k])
            if i + 1 < len(R) and R[i + 1][1] - e > .09: vis.append([round(e, 3), 'x', 0])
        if words: vis.append([round(words[-1]['end'], 3), 'x', 0])
        n = int(np.ceil(len(y) / SR * 60)) + 1; h = SR // 60; env = [float(np.sqrt(np.mean(y[i * h:i * h + h * 2] ** 2))) if i * h < len(y) else 0 for i in range(n)]; mx = max(env) or 1; env = [round(min(1, e / mx), 3) for e in env]
        st = l.get('start', 0); D = len(y) / SR
        out['lines'][l['id']] = {'start': round(st, 3), 'end': round(st + D, 3), 'dur': round(D, 3), 'text': l['text'], 'speaker': l.get('speaker', 'her'), 'sub': l.get('sub', l['text']), 'words': [{'c': w['c'], 'start': round(st + w['start'], 3), 'end': round(st + w['end'], 3)} for w in words], 'vis': vis, 'env': env, 'fx': l.get('fx', ''), 'gain': l.get('gain', 0)}; out['order'].append(l['id'])
    return out
if __name__ == '__main__':
    o = build(sys.argv[1]); dst = sys.argv[2] if len(sys.argv) > 2 else 'data/vo.json'; json.dump(o, open(dst, 'w'), ensure_ascii=False); print(dst, *(f"{k}:{v['start']}-{v['end']}" for k, v in o['lines'].items()))
