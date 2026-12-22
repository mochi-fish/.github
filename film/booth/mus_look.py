"""听不见就量：调性、速度、起拍、响度曲线、频谱平衡、有没有人声（转写接口查）。python mus_look.py 文件…"""
import sys,numpy as np,librosa,soundfile as sf,warnings; warnings.filterwarnings('ignore')
K=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']; MA=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]); MI=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
def key(y,sr):
    c=librosa.feature.chroma_cqt(y=librosa.effects.harmonic(y),sr=sr).mean(1); r=[(np.corrcoef(np.roll(MA,i),c)[0,1],K[i]+'大') for i in range(12)]+[(np.corrcoef(np.roll(MI,i),c)[0,1],K[i]+'小') for i in range(12)]; r.sort(reverse=True); return ' '.join(f'{b}{a:.2f}' for a,b in r[:3])
def look(f,cuts=None):
    y,sr=librosa.load(f,sr=22050,mono=True); D=len(y)/sr; cuts=cuts or [0,D]; print('##',f.split('/')[-1],f'{D:.1f}s')
    for a,b in zip(cuts,cuts[1:]):
        s=y[int(a*sr):int(b*sr)]; o=librosa.onset.onset_strength(y=s,sr=sr,hop_length=256); t,bt=librosa.beat.beat_track(onset_envelope=o,sr=sr,hop_length=256,units='time'); r=librosa.feature.rms(y=s,hop_length=int(sr*.5))[0]; S=np.abs(librosa.stft(s))**2; fr=librosa.fft_frequencies(sr=sr); q=lambda l,h:10*np.log10(S[(fr>=l)&(fr<h)].sum()/S.sum()+1e-9)
        print(f'  {a:5.1f}-{b:5.1f} 调 {key(s,sr)} | 速 {float(np.atleast_1d(t)[0]):.0f} 首拍 {bt[0] if len(bt) else -1:.2f} 拍距差 {np.std(np.diff(bt))*1000 if len(bt)>2 else -1:.0f}ms | 低{q(20,120):.0f} 中{q(120,2000):.0f} 高{q(2000,11000):.0f} | 响 '+' '.join(f'{20*np.log10(x+1e-6):.0f}' for x in r))
if __name__=='__main__':
    import os
    for a in sys.argv[1:]:
        f,*c=a.split('@')
        if os.path.exists(f): look(f,[float(x) for x in c[0].split(',')] if c else None)
        else: print('没有',f)
