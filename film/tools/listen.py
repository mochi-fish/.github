"""机器耳朵：把一个文件夹里的录音逐条听一遍，结果存成 json（听过的跳过）。只在本机跑，不花额度。
用法：ear/v/bin/python film/tools/listen.py 文件夹 结果.json [--words 只听字和时刻] [--part 0/2 只做这一份，结果写到 结果.json.0]
每条记：听成什么字、每个字几秒（SenseVoice）；九种情绪各占多少（emotion2vec）；音高、起伏、尾音往上还是往下、用了多大劲、气声多不多（Praat）；和整批平均嗓音像不像（CAM++）。
模型放在 ear/：sv.onnx、sv_tokens.txt、e2v/、3dspeaker_speech_campplus_sv_zh-cn_16k-common.onnx。"""
import sys, os, json, glob, warnings, logging; os.environ.setdefault('OMP_NUM_THREADS', '1'); warnings.filterwarnings('ignore'); logging.disable(logging.CRITICAL)
import numpy as np, soundfile as sf, scipy.signal as ss, parselmouth, sherpa_onnx
E = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../ear'); D, OUT = sys.argv[1:3]; WORDS = '--words' in sys.argv; R = json.load(open(OUT)) if os.path.exists(OUT) else {}
todo = [f for f in sorted(glob.glob(D + '/*.wav')) if os.path.basename(f)[:-4] not in R]
if '--part' in sys.argv: q, n = map(int, sys.argv[sys.argv.index('--part') + 1].split('/')); todo = todo[q::n]; OUT += '.%d' % q; R = {}
if todo:
    sv = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=E + '/sv.onnx', tokens=E + '/sv_tokens.txt', num_threads=1, use_itn=False, language='zh')
if todo and not WORDS:
    from funasr import AutoModel; import torch; torch.set_num_threads(1); emo = AutoModel(model=E + '/e2v', disable_update=True, device='cpu', disable_pbar=True, log_level='ERROR', ncpu=1); torch.set_num_threads(1)
    spk = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=E + '/3dspeaker_speech_campplus_sv_zh-cn_16k-common.onnx', num_threads=1))
def praat(y, sr):
    s = parselmouth.Sound(y.astype(float), sr); p = s.to_pitch_ac(time_step=.01, pitch_floor=110, pitch_ceiling=900); f = p.selected_array['frequency']; q = f[f > 0]
    h = sr // 100; e = np.sqrt(np.mean(y[:len(y) // h * h].reshape(-1, h) ** 2, 1)); on = np.where(e > max(e.max() * .05, 1e-4))[0]
    if len(q) < 5 or not len(on): return dict(dur=0, f0=0, span=0, tail=0, effort=-99, hnr=0, level=-99)
    a, b = on[0] * h, (on[-1] + 1) * h; z = y[a:b]; st = 12 * np.log2(q / np.median(q)); k = max(3, len(q) // 5); fr, P = ss.welch(z, sr, nperseg=1024); band = lambda lo, hi: P[(fr >= lo) & (fr < hi)].sum() + 1e-12
    hn = s.to_harmonicity_cc(time_step=.01, minimum_pitch=110).values; hn = hn[hn > -100]; mx = float(np.sqrt(np.mean(np.sort(z ** 2)[-len(z) // 3:])))
    return dict(dur=round((b - a) / sr, 3), f0=round(float(np.median(q)), 1), span=round(float(np.percentile(st, 92) - np.percentile(st, 8)), 2), tail=round(float(np.median(st[-k:]) - np.median(st[-2 * k:-k])), 2), effort=round(float(10 * np.log10(band(1500, 5000) / band(100, 1000))), 2), hnr=round(float(np.median(hn)) if len(hn) else 0, 2), level=round(20 * np.log10(mx + 1e-9), 1))
for n, f in enumerate(todo, 1):
    y, sr = sf.read(f, dtype='float32'); y = y if y.ndim == 1 else y[:, 0]; g = np.gcd(sr, 16000); x = ss.resample_poly(y, 16000 // g, sr // g).astype('float32'); pad = np.concatenate([np.zeros(3200, 'float32'), x, np.zeros(4800, 'float32')])
    s = sv.create_stream(); s.accept_waveform(16000, pad); sv.decode_stream(s); q = s.result; base = dict(text=q.text, tokens=list(q.tokens), at=[round(max(0, v - .2), 3) for v in q.timestamps], tag=q.emotion.strip('<|>'), event=q.event.strip('<|>'), secs=round(len(y) / sr, 3)); K = os.path.basename(f)[:-4]
    if WORDS: R[K] = base; continue
    r = emo.generate(x, granularity='utterance', extract_embedding=False)[0]; t = spk.create_stream(); t.accept_waveform(16000, np.tile(x, max(1, int(np.ceil(24000 / max(1, len(x))))))); t.input_finished()
    R[K] = dict(**base, emo={l.split('/')[-1]: round(float(v), 3) for l, v in zip(r['labels'], r['scores'])}, spk=[round(float(v), 4) for v in spk.compute(t)], **praat(y, sr))
    if n % 20 == 0: json.dump(R, open(OUT, 'w'), ensure_ascii=False); print(n, '/', len(todo), flush=True)
json.dump(R, open(OUT, 'w'), ensure_ascii=False); print('听了', len(todo), '条，一共', len(R), '条')
