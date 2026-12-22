"""混音：python tools/mix.py out/mix.wav [t0 t1]。读 data/cues.json(音效) data/vo.json(人声) data/music.json(配乐段落，可无)
人声：轻压缩+提亮，按 fx 字段加特殊处理；配乐被人声压低；总线限幅到 -1 dBTP，整体 -14 LUFS"""
import json, sys, os, re, numpy as np, soundfile as sf, scipy.signal as ss, pyloudnorm as pl
from pedalboard import Pedalboard, Compressor, HighpassFilter, HighShelfFilter, LowShelfFilter, PeakFilter, Reverb, LowpassFilter, Chorus, Bitcrush, Delay
SR=48000; J=lambda p,d=None: json.load(open(p)) if os.path.exists(p) else d
cues=J('data/cues.json')['cues']; END=J('data/cues.json')['end']; vo=J('data/vo.json'); bank=J('audio/sfx.json'); mus=J('data/music.json',[]); N=int((END+.5)*SR); db=lambda x:10**(x/20)
FX={'cold':[HighpassFilter(180),PeakFilter(1900,3,1.),LowpassFilter(7200),Compressor(-26,6,2,60)],'water':[LowpassFilter(3800),HighShelfFilter(1800,-4.),Chorus(.5,.22,7,.2,.2),Reverb(.7,.5,.24,.86)],'room':[Reverb(.35,.6,.12,.9)],'big':[Reverb(.6,.4,.22,.8)],'radio':[HighpassFilter(420),LowpassFilter(3400),Bitcrush(12)],'close':[LowShelfFilter(180,3.)]}
_c={}
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
def limit(x,thr=-1.3,look=.004,rel=.09):
    """前视限幅：按 4 倍过采样测真峰值，先取最坏再平滑，不抬音量"""
    up=np.abs(ss.resample_poly(x,4,1,axis=0)).max(1); pk=up[:len(x)*4].reshape(-1,4).max(1); pk=np.pad(pk,(0,len(x)-len(pk))); L=int(look*SR); g=np.minimum(1,db(thr)/np.maximum(maximum_filter1d(pk,2*L+1),1e-6)); g=minimum_filter1d(g,2*L+1); R=int(rel*SR); slow=uniform_filter1d(minimum_filter1d(g,R),R); g=uniform_filter1d(np.minimum(g,slow*.5+g*.5),L); return (x*g[:,None]).astype(np.float32)
def wav(p):
    if not os.path.exists(p) and p.endswith('.wav'): p=p[:-4]+'.ogg' # 仓库里存的是 ogg
    if p not in _c: y,sr=sf.read(p,dtype='float32',always_2d=True); y=y if sr==SR else ss.resample_poly(y,SR,sr,axis=0).astype(np.float32); _c[p]=np.repeat(y,2,1) if y.shape[1]==1 else y
    return _c[p]
def place(bus,y,t,g=0.,pan=0.):
    i=int(round(t*SR)); y=y*db(g); 
    if pan: a=(pan+1)*np.pi/4; y=y*np.array([np.cos(a),np.sin(a)],np.float32)*1.414
    if i<0: y=y[-i:]; i=0
    n=min(len(y),N-i); 
    if n>0: bus[i:i+n]+=y[:n]
fxb=np.zeros((N,2),np.float32); keep=np.zeros((N,2),np.float32); voc=np.zeros((N,2),np.float32); mb=np.zeros((N,2),np.float32); miss=set(); MUTE=J('data/mute.json',[]); CUT=J('data/cut.json'); muted=[]
def hushed(c):
    u=c['T']-CUT.get(c.get('scene'),{'start':0})['start']; return any(m[0]==c.get('scene') and m[1]==c['name'] and (len(m)<4 or m[2]-.02<=u<=m[3]+.02) for m in MUTE)
for c in cues:
    nm=c['name']
    if hushed(c): muted.append(nm); continue
    if nm not in bank and nm+'_1' in bank: ks=[k for k in bank if re.fullmatch(nm+r'_\d+',k)]; nm=ks[int(c['T']*997)%len(ks)]
    b=bank.get(nm)
    if not b: miss.add(c['name']); continue
    y=wav(b['file']); r=c.get('rate',1)
    if c.get('from'): y=y[int(c['from']*SR):].copy(); y[:96]*=np.linspace(0,1,96)[:,None]
    if r!=1: y=ss.resample(y,int(len(y)/r)).astype(np.float32)
    d=c.get('dur')
    if d:
        m=int(d*SR)
        if c.get('loop') and len(y)<m:
            x=int(.05*SR); out=y.copy()
            while len(out)<m: w=np.linspace(0,1,x)[:,None]; out=np.concatenate([out[:-x],out[-x:]*(1-w)+y[:x]*w,y[x:]])
            y=out
        y=y[:m].copy()
    if d or c.get('fo') or c.get('fi'):
        y=y.copy(); fo=int(c.get('fo',.12)*SR); fo=min(fo,len(y)); y[-fo:]*=np.linspace(1,0,fo)[:,None]**1.4; fi=int(c.get('fi',.0)*SR)
        if fi: y[:fi]*=np.linspace(0,1,fi)[:,None]
    if c.get('lp'): y=Pedalboard([LowpassFilter(c['lp'])])(y.T,SR).T
    if c.get('wet'): y=np.concatenate([y,np.zeros((int(1.5*SR),2),np.float32)]); y=Pedalboard([Reverb(.75,.4,c['wet'],1-c['wet']*.5)])(y.T,SR).T
    t=c['T']-(max(0,b['peak']-c.get('from',0))/r if c.get('align')=='peak' else 0); place(keep if c.get('keep') else fxb,y,t,c.get('gain',0)-6,c.get('pan',0))
VOICE=J('vo/voice.json',{}); lost=[]
# 每副嗓子一套均衡。mira（Drama 3 克隆的）天生闷一点：600 赫兹附近鼓、5 千赫以上少，12 千赫以上没有，补到和片子别的声音差不多亮
# 换过音色（revoice）的另配一套：240 赫兹鼓、1 千赫有点鼻、3 千赫以上缺，补回同样的亮度
base=Pedalboard([HighpassFilter(100),PeakFilter(240,-4,1.1),PeakFilter(1050,-2.5,1.3),PeakFilter(3100,3,.9),PeakFilter(6600,4.2,.8),HighShelfFilter(9000,1.5),Compressor(-22,3,4,90)]) if VOICE.get('revoice') else Pedalboard([HighpassFilter(95),PeakFilter(250,1.5,.9),PeakFilter(640,-3.6,1.),PeakFilter(3400,1.4,.9),PeakFilter(6400,5.,.9),HighShelfFilter(9000,2.5),Compressor(-22,3,4,90)]) if VOICE.get('dir')=='mira' else Pedalboard([HighpassFilter(95),PeakFilter(320,-1.8,1.),PeakFilter(3400,1.8,.9),HighShelfFilter(9500,2.2),Compressor(-22,3,4,90)])
for k in vo['order']:
    l=vo['lines'][k]; f0=f'audio/vo/{k}.wav'
    if not any(os.path.exists(f0[:-4]+e) for e in ('.wav','.ogg')): lost.append(k); continue
    y=wav(f0); y=np.concatenate([y,np.zeros((int(1.2*SR),2),np.float32)]); y=base(y.T,SR).T
    for f in (l.get('fx') or '').split('+'):
        if f: y=Pedalboard(FX[f])(y.T,SR).T
    place(voc,y,l['start'],l.get('gain',0)+1.5)
# 配乐：[{file, at(放在全片哪一秒), from(从素材哪一秒取), dur, gain, fi, fo, duck, auto:[[t,db]…]}]
env=np.sqrt(ss.fftconvolve(voc.mean(1)**2,np.ones(int(.05*SR))/int(.05*SR),'same').clip(0)); act=(env>db(-42)).astype(np.float32); a=np.zeros(N//480+1); q=0.
for i in range(len(a)):
    x=act[min(N-1,i*480)]; q+= (x-q)*(.28 if x>q else .035); a[i]=q
duck=np.interp(np.arange(N)/480,np.arange(len(a)),a).astype(np.float32)
for m in mus:
    y=wav(m['file']); s=int(m.get('from',0)*SR); y=y[s:s+int(m['dur']*SR)] if m.get('dur') else y[s:]; y=y.copy(); fi,fo=int(m.get('fi',.01)*SR),int(m.get('fo',.05)*SR); y[:fi]*=np.linspace(0,1,fi)[:,None]; y[-fo:]*=np.linspace(1,0,fo)[:,None]**1.3; b=np.zeros((N,2),np.float32); place(b,y,m['at'],m.get('gain',0)); 
    if m.get('auto'): t=[p[0] for p in m['auto']]; v=[p[1] for p in m['auto']]; b*=db(np.interp(np.arange(N)/SR,t,v)).astype(np.float32)[:,None]
    b*=db(-duck*m.get('duck',7))[:,None]; mb+=b
    hf=Pedalboard([HighpassFilter(1500)])(b.T,SR).T; mb-=hf*(1-db(-duck*2.5))[:,None]
# 她说话时，音效也让路：整体低一点，700–6000 赫兹（辅音那一段）多让一点。标了 keep 的重击不让
def dodge(b,wide,band): m=Pedalboard([HighpassFilter(700),LowpassFilter(6000)])(b.T,SR).T; return b*db(-duck*wide)[:,None]-m*((1-db(-duck*band))*db(-duck*wide))[:,None]
fxb=dodge(fxb,3.0,4.0)+keep; mb=dodge(mb,0.,3.0)
if os.environ.get('STEMS'): [sf.write(os.environ['STEMS']+n+'.wav',b,SR,subtype='FLOAT') for n,b in (('voc',voc),('bed',fxb+mb),('mus',mb))] # 分轨，给 snr.py 用
mix=fxb+voc+mb if not os.environ.get('ONLY') else {'voc':voc,'fx':fxb,'mus':mb}[os.environ['ONLY']]; M=pl.Meter(SR)
# 全片垫一层听不出来的房间声（-62 dB）：停顿归停顿，别变成数字静音，戴耳机听着像断了
if not os.environ.get('ONLY'): nz=ss.sosfilt(ss.butter(2,[70,1400],'band',fs=SR,output='sos'),np.random.default_rng(7).standard_normal((len(mix),2)).astype(np.float32),axis=0); mix=mix+(nz/np.sqrt((nz**2).mean())*db(-62)).astype(np.float32)
for _ in range(3): L=M.integrated_loudness(mix); mix=limit(mix*db(np.clip(-14-L,-12,12)))
def seg(b): 
    try: return round(M.integrated_loudness(b),1)
    except Exception: return None
if len(sys.argv)>3: a0,b0=float(sys.argv[2]),float(sys.argv[3]); mix=mix[int(a0*SR):int(b0*SR)]
sf.write(sys.argv[1],mix,SR,subtype='PCM_24'); up=ss.resample_poly(mix,4,1,axis=0); print('缺音效' ,sorted(miss)) if miss else None; print('缺配音',len(lost),'句') if lost else None; print(f'响度 {M.integrated_loudness(mix):.1f} LUFS 真峰值 {20*np.log10(np.abs(up).max()):.1f} dB｜人声{seg(voc)} 音效{seg(fxb)} 配乐{seg(mb) if mus else "无"}')
