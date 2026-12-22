"""精确起拍：用 5ms 步长的频谱通量和梳子对齐，得出第 0 拍偏移；另列出大起音（钢琴、吉他用）"""
import sys,numpy as np,soundfile as sf,scipy.signal as ss,json
def flux(y,sr,h=240,n=1024):
    f,t,Z=ss.stft(y,sr,nperseg=n,noverlap=n-h,boundary=None,padded=False); M=np.log1p(80*np.abs(Z)); d=np.maximum(np.diff(M,axis=1),0).sum(0); return d,(n/2)/sr+np.arange(1,len(d)+1)*h/sr-(n/2)/sr+ .0
def grid(f,bpm):
    y,sr=sf.read(f,dtype='float32',always_2d=True); y=y.mean(1); d,t=flux(y,sr); d=d-np.median(d); d[d<0]=0; best=(-1,0,0)
    for b in np.arange(bpm-1.5,bpm+1.5,.05):
        p=60/b
        for o in np.arange(0,p,.005):
            k=np.arange(o,min(len(y)/sr-1.5,14),p); s=np.interp(k,t,d).mean()*1.0; k2=k+p/2; s-=.25*np.interp(k2,t,d).mean()
            if s>best[0]: best=(s,b,o)
    return best
def ons(f,th=.28):
    y,sr=sf.read(f,dtype='float32',always_2d=True); y=y.mean(1); d,t=flux(y,sr); d/=np.percentile(d,99.8); pk,_=ss.find_peaks(d,height=th,distance=int(.12*sr/240)); e=ss.fftconvolve(y**2,np.ones(int(.08*sr))/int(.08*sr))[:len(y)]
    return [(round(float(t[i]),2),round(float(d[i]),2),int(10*np.log10(e[min(len(e)-1,int((t[i]+.08)*sr))]+1e-9))) for i in pk]
if __name__=='__main__':
    for a in sys.argv[1:]:
        n,*b=a.split(':'); f=f'music/raw/{n}.mp3'
        if b: s,bp,o=grid(f,float(b[0])); print(n,f'BPM {bp:.2f} 首拍 {o:.3f} 分 {s:.1f}')
        else: print(n,' '.join(f'{t}({l})' for t,h,l in ons(f)))
