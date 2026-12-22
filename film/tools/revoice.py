"""把每句的音色换成 vo/voice.json 里 "revoice" 点名的 RVC 模型。只换音色：台词、语气、长短、字的时间都不动，所以画面和字幕不用重来。
cons>0 时，没有音高的地方（擦音、塞音、气声）按这个比例留原来的录音：音色由有音高的部分决定，辅音留着，字咬得更清楚；vow>0 时元音底下垫一点原声；下面几样只给个别一两个字、转完听岔了的句子：form≠1 先把原声的共振峰挪一点再转；morph>0 转完把共振峰往原声拉回一截（嗓子的谐波还是新音色的）；keep=[[起,止,比例]…] 这一小截换回原来的录音。
用法（booth/cast.py 每次重排录音以后跑一遍）：../ear/v/bin/python tools/revoice.py [线程数] [只转这些句…]
原声留在 audio/vo_src/；转好的按「原声内容 + 参数」缓存在 vo/rvc/，没变的不重转；转完按原来的响度找齐，首尾淡入淡出照旧，写回 audio/vo/。全程本机，不外传。"""
import sys, os, json, hashlib, glob, shutil, numpy as np, soundfile as sf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path[:0] = [R + '/../vc', R + '/../vc/lib']; J = lambda p, d=None: json.load(open(p)) if os.path.exists(p) else d; sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
V = J('vo/voice.json')['revoice']; P = {k: V[k] for k in ('key', 'index', 'protect', 'rms', 'noise', 'seed', 'cons', 'vow', 'form', 'morph', 'keep') if k in V}; thr = int(sys.argv[1]) if len(sys.argv) > 1 else 2; only = sys.argv[2:]
for d in ('vo/rvc', 'audio/vo_src'): os.makedirs(d, exist_ok=True)
made = J('vo/rvc/made.json', {}); net = None; import pyloudnorm as pl; meter = pl.Meter(48000); n = h = 0
def blend(x, y, f0, a, b):
    n = len(x); u = np.repeat((f0 <= 0).astype(np.float32), 480)[:n]; u = np.pad(u, (0, n - len(u)), constant_values=1); w = np.hanning(481); u = np.clip(np.convolve(u, w / w.sum(), 'same') * 1.6 - .3, 0, 1); return y * (1 - u * a) + x * (u * a + (1 - u) * b)
def shift(x, r):
    import parselmouth; from parselmouth.praat import call; z = call(parselmouth.Sound(x.astype(float), 48000), 'Change gender', 110, 900, r, 0, 1, 1).values[0].astype(np.float32)[:len(x)]; return np.pad(z, (0, len(x) - len(z)))
def pull(x, y, a, hi=5500, N=2048):  # 频谱包络往原声拉回 a（0–1），5.5 千赫以上不动
    import scipy.signal as ss; f, _, X = ss.stft(x, 48000, nperseg=N, noverlap=N * 3 // 4); Y = ss.stft(y, 48000, nperseg=N, noverlap=N * 3 // 4)[2]
    def env(M, q=42): c = np.fft.irfft(np.log(M + 1e-5), axis=0); w = np.zeros(len(c)); w[:q] = 1; w[-q + 1:] = 1; w[q - 6:q] *= np.linspace(1, 0, 6); w[-q + 1:-q + 7] *= np.linspace(0, 1, 6); return np.fft.rfft(c * w[:, None], axis=0).real
    g = np.clip((env(np.abs(X)) - env(np.abs(Y))) * a, -2.3, 2.3) * np.clip((hi + 1500 - f) / 1500, 0, 1)[:, None]; k = np.hanning(7); k /= k.sum(); g = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 3, 'edge'), k, 'valid'), 1, g); z = ss.istft(Y * np.exp(g), 48000, nperseg=N, noverlap=N * 3 // 4)[1][:len(y)]; return np.pad(z, (0, len(y) - len(z))).astype(np.float32)
def loud(y): return meter.integrated_loudness(np.pad(y, (0, max(0, 24000 - len(y) + 1)))) if len(y) > 48000 * .45 else None
for k in J('data/vo.json')['order']:
    if only and k not in only: continue
    w, s = f'audio/vo/{k}.wav', f'audio/vo_src/{k}.wav'
    if sha(w) not in made: shutil.copyfile(w, s)  # 刚排出来的原声：留底
    p = {**P, **V.get('lines', {}).get(k, {})}; c = f"vo/rvc/{hashlib.sha1((sha(s) + V['model'] + json.dumps(p, sort_keys=True)).encode()).hexdigest()[:16]}.wav"; x, sr = sf.read(s, dtype='float32'); assert sr == 48000 and x.ndim == 1, (s, sr)
    if not os.path.exists(c):
        if net is None: import torch; torch.set_num_threads(thr); from rvc import VC; net = VC(); torch.set_num_threads(thr)
        q = dict(p); co, vw, fm, mo, kp = (q.pop(n_, d_) for n_, d_ in (('cons', 0), ('vow', 0), ('form', 1), ('morph', 0), ('keep', []))); y, f0 = net(x if fm == 1 else shift(x, fm), **q); y = y * np.sqrt((x ** 2).mean() / max(1e-9, (y ** 2).mean())); y = pull(x, y, mo) if mo else y; y = blend(x, y, f0, co, vw) if co or vw else y
        for t0, t1, b in kp: w_ = np.zeros(len(x), np.float32); w_[int(t0 * sr):int(t1 * sr)] = b; h_ = np.hanning(2401); w_ = np.convolve(w_, h_ / h_.sum(), 'same'); y = y * (1 - w_) + x * w_
        a, b = loud(x), loud(y); g = 10 ** ((a - b) / 20) if a is not None and np.isfinite(a) and np.isfinite(b) else np.sqrt((x ** 2).mean() / max(1e-9, (y ** 2).mean())); y = y * min(g, .94 / (np.abs(y).max() + 1e-6)); fi, fo = int(.008 * sr), int(.04 * sr); y[:fi] *= np.linspace(0, 1, fi); y[-fo:] *= np.linspace(1, 0, fo); assert len(y) == len(x); sf.write(c, y, sr, subtype='PCM_24'); n += 1; print(k, f'{len(x)/sr:.2f}s', end='  ', flush=True)
    else: h += 1
    shutil.copyfile(c, w); made[sha(w)] = [k, sha(s)]
json.dump(made, open('vo/rvc/made.json', 'w')); print(f"\n换音色：新转 {n} 句，用缓存 {h} 句（{V['name']}，{P}）")
