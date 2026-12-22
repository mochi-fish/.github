"""RVC v2 推理，本机跑：只换音色，长短一点不动。
用法: ../ear/v/bin/python rvc.py <进> <出> [--key 0] [--index .75] [--protect .33] [--rms .25] [--seed 1] [--only a,b] [--thr 4]
进/出是文件夹；出来 48k 单声道 24 位，样本数和进来的一样。步骤照 RVC 自带的 pipeline 写，模型文件只按「纯权重」读。"""
import sys, os, types, json, time, argparse, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/src', HERE + '/lib']
def _bare(n):
    m = types.ModuleType(n); m.__path__ = [HERE + '/src/' + n.replace('.', '/')]; sys.modules[n] = m; return m
_bare('rvc_python'); _bare('rvc_python.lib'); _bare('rvc_python.lib.infer_pack'); sys.modules['rvc_python.lib.jit'] = types.ModuleType('rvc_python.lib.jit')  # 只拿模型结构，不跑它包里别的东西
import numpy as np, torch, torch.nn.functional as F, soundfile as sf, warnings; warnings.filterwarnings('ignore')
from scipy import signal
if not hasattr(torch.jit, 'script'): torch.jit.script = lambda f=None, *a, **k: f if f else (lambda g: g)  # 新版 torch 去掉了它，老代码还在用
SR16, WIN, OUT = 16000, 160, 40000
BH, AH = signal.butter(N=5, Wn=48, btype='high', fs=16000)
class VC:
    def __init__(s, pth=HERE + '/model/yu01.pth', index=HERE + '/model/yu01.index'):
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            from rvc_python.lib.infer_pack.models import SynthesizerTrnMs768NSFsid
            from rvc_python.lib.rmvpe import RMVPE
            c = torch.load(pth, map_location='cpu', weights_only=True); c['config'][-3] = c['weight']['emb_g.weight'].shape[0]; s.info = {k: v for k, v in c.items() if k != 'weight'}
            s.net = SynthesizerTrnMs768NSFsid(*c['config'], is_half=False); del s.net.enc_q; s.miss = s.net.load_state_dict({k: v.float() for k, v in c['weight'].items()}, strict=False); s.net.eval(); s.net.dec.remove_weight_norm()
            s.f0net = RMVPE(HERE + '/base/rmvpe.pt', is_half=False, device='cpu')
        from transformers import HubertModel, HubertConfig
        cfg = HubertConfig(**{k: v for k, v in json.load(open(HERE + '/base/config.json')).items() if k not in ('architectures', 'torch_dtype', 'transformers_version', 'classifier_proj_size')}); s.hu = HubertModel(cfg); w = torch.load(HERE + '/base/contentvec.bin', map_location='cpu', weights_only=True); w = {k: v for k, v in w.items() if not k.startswith('final_proj')}
        s.hmiss = s.hu.load_state_dict(w, strict=False); s.hu.eval()
        import faiss; s.ix = faiss.read_index(index); s.big = s.ix.reconstruct_n(0, s.ix.ntotal)
    @torch.no_grad()
    def f0(s, x): return s.f0net.infer_from_audio(x.astype(np.float32).copy(), thred=.03)
    @torch.no_grad()
    def __call__(s, y48, key=0, index=.75, protect=.33, rms=.25, seed=1, pad=1.0, f0edit=None, noise=.66666):
        n = len(y48); x = signal.resample_poly(y48.astype(np.float64), 1, 3); x = signal.filtfilt(BH, AH, x); tp = int(SR16 * pad); xp = np.pad(x, (tp, tp), mode='reflect').astype(np.float32); pl = len(xp) // WIN
        f0 = s.f0(xp); f0 = f0 * 2 ** (key / 12); f0 = f0edit(f0) if f0edit else f0; m = 1127 * np.log(1 + f0 / 700); a, b = 1127 * np.log(1 + 50 / 700), 1127 * np.log(1 + 1100 / 700); m = np.where(m > 0, (m - a) * 254 / (b - a) + 1, m); coarse = np.rint(np.clip(m, 1, 255)).astype(int)
        h = s.hu(torch.from_numpy(xp)[None]).last_hidden_state; h0 = h.clone()
        if index > 0:
            q = h[0].numpy(); sc, ix = s.ix.search(q, k=8); w = np.square(1 / np.maximum(sc, 1e-9)); w /= w.sum(1, keepdims=True); h = torch.from_numpy((s.big[ix] * w[..., None]).sum(1).astype(np.float32))[None] * index + (1 - index) * h
        up = lambda z: F.interpolate(z.permute(0, 2, 1), scale_factor=2).permute(0, 2, 1); h, h0 = up(h), up(h0); pl = min(pl, h.shape[1]); h, h0 = h[:, :pl], h0[:, :pl]; pc = torch.from_numpy(coarse[:pl])[None].long(); pf = torch.from_numpy(f0[:pl].astype(np.float32))[None]
        if protect < .5: g = torch.where(pf < 1, torch.tensor(protect), torch.tensor(1.)).unsqueeze(-1); h = h * g + h0 * (1 - g)
        torch.manual_seed(seed); N = s.net; g_ = N.emb_g(torch.tensor([0])).unsqueeze(-1); mp, lp, xm = N.enc_p(h, pc, torch.tensor([pl])); zz = N.flow((mp + torch.exp(lp) * torch.randn_like(mp) * noise) * xm, xm, g=g_, reverse=True); o = N.dec(zz * xm, pf, g=g_)[0, 0].numpy(); o = o[int(OUT * pad):]; need = int(np.ceil(n * OUT / 48000)); o = np.pad(o, (0, max(0, need - len(o))))[:need]
        if rms < 1: o = mixrms(x, SR16, o, OUT, rms)
        z = signal.resample_poly(o.astype(np.float64), 6, 5); return np.pad(z, (0, max(0, n - len(z))))[:n].astype(np.float32), f0[tp // WIN: tp // WIN + len(x) // WIN + 1]
def mixrms(a, ra, b, rb, rate):
    import librosa; r1 = librosa.feature.rms(y=a.astype(np.float32), frame_length=ra // 2 * 2, hop_length=ra // 2); r2 = librosa.feature.rms(y=b.astype(np.float32), frame_length=rb // 2 * 2, hop_length=rb // 2); I = lambda r: F.interpolate(torch.from_numpy(r).unsqueeze(0), size=len(b), mode='linear').squeeze().numpy(); r1, r2 = I(r1), np.maximum(I(r2), 1e-6); return b * r1 ** (1 - rate) * r2 ** (rate - 1)
if __name__ == '__main__':
    P = argparse.ArgumentParser(); P.add_argument('src'); P.add_argument('dst'); [P.add_argument('--' + k, type=float, default=d) for k, d in (('key', 0), ('index', .75), ('protect', .33), ('rms', .25), ('pad', 1.), ('noise', .66666))]; P.add_argument('--seed', type=int, default=1); P.add_argument('--only', default=''); P.add_argument('--thr', type=int, default=4); A = P.parse_args(); torch.set_num_threads(A.thr); os.makedirs(A.dst, exist_ok=True); t = time.time(); v = VC(); print('装好', round(time.time() - t, 1), '秒', v.info.get('config'), {k: str(x)[:60] for k, x in v.info.items() if k != 'config'}, '缺', v.miss.missing_keys[:4], '多', v.miss.unexpected_keys[:4], '| 内容网 缺', v.hmiss.missing_keys[:4], '多', v.hmiss.unexpected_keys[:4], '| 索引', v.ix.ntotal, flush=True)
    for f in sorted(glob.glob(A.src + '/*.wav')):
        k = os.path.basename(f)[:-4]
        if A.only and k not in A.only.split(','): continue
        t = time.time(); y, sr = sf.read(f, dtype='float32', always_2d=True); y = y.mean(1); assert sr == 48000, (f, sr); o, f0 = v(y, A.key, A.index, A.protect, A.rms, A.seed, A.pad, noise=A.noise); sf.write(f'{A.dst}/{k}.wav', o, 48000, subtype='PCM_24'); q = f0[f0 > 0]; print(f"{k:6s} {len(y)/48000:.2f}s  用 {time.time()-t:.1f}s  基频中位 {np.median(q) if len(q) else 0:.0f}  峰 {np.abs(o).max():.2f}", flush=True)
