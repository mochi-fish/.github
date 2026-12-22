"""逐字对时间：录音 + 已知台词 → 每个字从几秒到几秒。只在本机跑（FunASR fa-zh），不把录音传给任何服务。
用法：ear/v/bin/python film/tools/align.py 清单.json 结果.json     清单 = [{"key":…, "wav":…, "text":…}]"""
import sys, os, json, re, warnings, logging; warnings.filterwarnings('ignore'); logging.disable(logging.CRITICAL)
import numpy as np, soundfile as sf, scipy.signal as ss, torch; torch.set_num_threads(1)
from funasr import AutoModel
E = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../ear'); J = json.load(open(sys.argv[1])); R = json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else {}
todo = [j for j in J if j['key'] not in R]
if todo: m = AutoModel(model=E + '/fa', disable_update=True, device='cpu', disable_pbar=True, log_level='ERROR')
for j in todo:
    y, sr = sf.read(j['wav'], dtype='float32'); y = y if y.ndim == 1 else y[:, 0]; g = np.gcd(sr, 16000); x = ss.resample_poly(y, 16000 // g, sr // g).astype('float32'); x = np.concatenate([np.zeros(4800, 'float32'), x, np.zeros(4800, 'float32')]); x = x / (np.abs(x).max() + 1e-6) * .7
    cs = [c for c in j['text'] if re.match(r'[\u4e00-\u9fffA-Za-z0-9]', c)]
    r = m.generate(input=(x, ' '.join(cs)), data_type=('sound', 'text'), fs=16000)[0]; t = r['timestamp']
    R[j['key']] = {'text': ''.join(cs), 'words': [[c, round(max(0, a / 1000 - .3), 3), round(max(0, b / 1000 - .3), 3)] for c, (a, b) in zip(cs, t)], 'ok': len(t) == len(cs)}
json.dump(R, open(sys.argv[2], 'w'), ensure_ascii=False); print('对了', len(todo), '条；字数对不上：', [k for k, v in R.items() if not v['ok']])
