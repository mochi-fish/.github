"""把音效整理成一套可直接用的库：掐头去尾、统一响度、记下峰值时刻（转场声的峰要正好落在切点上）。
产出 film/audio/sfx/<名>.wav + film/audio/sfx.json {名: {file, dur, peak}}；同名多版本用 名_2 名_3"""
import json, os, numpy as np, soundfile as sf, scipy.signal as ss, sys; sys.path.insert(0,'.')
from listen import load
SR=48000; O='../film/audio/sfx'; os.makedirs(O,exist_ok=True); B={}; R=np.random.default_rng(7)
def env(y,h=240): return np.sqrt(np.convolve(y**2,np.ones(h)/h,'same')+1e-12)
def put(n,y,peak=None,lv=-3,fi=.002,fo=.03):
    y=np.asarray(y,np.float32); y=y-y.mean(); a=int(fi*SR); b=int(min(fo,len(y)/SR*.4)*SR); y[:a]*=np.linspace(0,1,a); y[-b:]*=np.linspace(1,0,b)**1.5; y*=10**(lv/20)/(np.abs(y).max()+1e-9); sf.write(f'{O}/{n}.wav',y,SR,subtype='PCM_16'); e=env(y); B[n]={'file':f'audio/sfx/{n}.wav','dur':round(len(y)/SR,3),'peak':round(float(e.argmax())/SR if peak is None else peak,3)}
def cut(src,pre=.012,thr=.06,tail=.02,t0=0,t1=None):
    y=load(f'sfx/{src}.mp3',SR); y=y[int(t0*SR):None if t1 is None else int(t1*SR)]; e=env(y); m=e.max(); on=np.argmax(e>m*thr); off=len(e)-np.argmax(e[::-1]>m*tail); return y[max(0,on-int(pre*SR)):off]
def hp(y,f): return ss.sosfiltfilt(ss.butter(2,f,'hp',fs=SR,output='sos'),y)
def lp(y,f): return ss.sosfiltfilt(ss.butter(2,f,'lp',fs=SR,output='sos'),y)
def bp(y,a,b): return ss.sosfiltfilt(ss.butter(2,[a,b],'bp',fs=SR,output='sos'),y)
T=lambda d: np.arange(int(d*SR))/SR
def tone(d,f,dec,h=((1,1),),bend=0): t=T(d); ph=2*np.pi*np.cumsum(f*(1+bend*np.exp(-t*30)))/SR; return sum(a*np.sin(ph*k)*np.exp(-t*dec*(.7+.3*k)) for k,a in h)
def sweep(d,f0,f1,k,dec): t=T(d); f=f1+(f0-f1)*np.exp(-t*k); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*dec)
def nz(d,dec,a=200,b=8000): t=T(d); return bp(R.standard_normal(len(t)),a,b)*np.exp(-t*dec)
def add(*L): n=max(len(x) for x in L); o=np.zeros(n); [o.__iadd__(np.pad(x,(0,n-len(x)))) for x in L]; return o
# —— 直接用生成的 ——
for n,src,k in [('clap',['clap1'],{}),('slam',['slam3','slam1','slam2'],dict(tail=.004)),('riser',['riser1','riser2'],{}),('subdrop',['subdrop2','subdrop1'],{}),('swish',['swish1','swish2','swish3'],dict(thr=.02,pre=.05)),('whoosh',['whoosh3','whoosh2','whoosh1'],dict(thr=.02,pre=.02)),('whooshbig',['whooshbig1','whooshbig2'],dict(thr=.02,pre=.02)),('crack',['crack1','crack2'],{}),('shatter',['shatter1','shatter2'],dict(tail=.004)),('page',['page2','page3','page1'],dict(thr=.03)),('rip',['rip1','rip2'],dict(thr=.03)),('crumple',['crumple2','crumple1'],{}),('pen',['pen2','pen1'],dict(thr=.03)),('splash',['splash1','splash2'],{}),('emerge',['emerge1','emerge2'],{}),('bubbles',['bubbles2','bubbles1'],dict(thr=.03)),('meow',['meow3','meow2','meow1'],dict(thr=.04)),('rewind',['rewind1','rewind2'],{}),('tapestop',['tapestop1','tapestop2'],{}),('scratch',['scratch2','scratch1'],{}),('glitch',['glitch1','glitch2','glitch3'],{}),('error',['error1'],{}),('gate',['gate1','gate2'],{}),('unlock',['unlock2','unlock1'],{}),('shimmer',['shimmer2','shimmer1'],dict(tail=.004)),('ding',['ding2','ding1'],dict(tail=.004)),('sand',['sand1','sand2'],{}),('notify',['notify1','notify2'],{}),('suitcase',['suitcase2','suitcase1'],{}),('run',['run1'],{}),('servo',['servo1','servo2'],{}),('slap',['slap1','slap2'],{}),('blip',['blip3','blip1','blip2'],{}),('purr',['purr1'],{}),('river',['river1'],{}),('underwater',['underwater1'],{}),('night',['night1'],{}),('crowd',['crowd1'],{}),('machine',['machine1'],{})]:
    for i,s in enumerate(src): put(n if i==0 else f'{n}_{i+1}',cut(s,**k))
# —— 从长录音里切单个按键 ——
i=1
for s in ('type1','type2'):
    y=load(f'sfx/{s}.mp3',SR); e=env(hp(y,800),96); pk,_=ss.find_peaks(e,height=e.max()*.16,distance=int(.11*SR))
    for p in pk[:7]: put(f'key_{i}',y[max(0,p-int(.012*SR)):p+int(.09*SR)],lv=-4); i+=1
print('按键',i-1); put('enter',cut('enter2'),lv=-3)
# —— 自己合成 ——
put('thud',add(sweep(.5,150,46,26,9),nz(.12,60,90,900)*.7),0); put('stamp',add(sweep(.32,210,70,40,16),nz(.09,75,300,5200)*.9,np.r_[np.zeros(int(.012*SR)),nz(.05,90,1800,7000)*.35]),0)
for k,f in enumerate((1.,1.09,.92,1.18)): put('snap' if k==0 else f'snap_{k+1}',add(tone(.12,1650*f,75,((1,1),(1.93,.6),(3.1,.3))),tone(.14,310*f,45),nz(.018,320,2500,12000)*1.1),0)
put('bonk',add(tone(.34,560,17,((1,1),(2.42,.45),(4.1,.12)),bend=.22),nz(.02,260,900,6000)*.6),0); put('sub',add(sweep(1.5,120,34,9,2.6),nz(.05,70,60,600)*.4),0); put('kick',add(sweep(.42,190,48,32,10),nz(.012,400,1500,9000)*.35),0); put('boom',add(sweep(2.2,95,29,5,1.7),lp(nz(1.4,4,30,420),300)*1.3,nz(.03,120,300,4000)*.5),0)
MAR=((1,1),(3.93,.26),(9.4,.05))
def note(m,d=.7,dec=7): return add(tone(d,440*2**((m-69)/12),dec,MAR),nz(.012,380,1200,7000)*.10)
def seq(ms,g,**k): L=[np.r_[np.zeros(int(i*g*SR)),note(m,**k)*(1-.12*i)] for i,m in enumerate(ms)]; return add(*L)
put('msgin',seq([74,81],.055),0,-6); put('msgout',seq([69,76],.045),0,-6); put('msgbad',add(tone(.3,196,11,((1,1),(2,.6),(3,.4),(5,.2))),np.r_[np.zeros(int(.09*SR)),tone(.34,146.8,9,((1,1),(2,.6),(3,.4),(5,.2)))]),0,-5); put('ok',seq([69,73,76,81],.06),0,-6); put('eye',add(seq([93,100],.05,dec=5),np.r_[np.zeros(int(.02*SR)),nz(.5,9,5200,14000)*.10]),0,-6); put('tick',add(tone(.05,2600,120),nz(.01,420,3000,12000)*.7),0,-8); put('tock',add(tone(.06,1900,110),nz(.01,420,2200,9000)*.6),0,-8)
for d in (1.,2.,3.):
    t=T(d); u=t/d; x=R.standard_normal(len(t)); y=np.zeros(len(t)); n=48; H=len(t)//n
    f=ss.stft(x,SR,nperseg=1024); Z=f[2]; fr=f[0][:,None]; c=200*(9000/200)**np.linspace(0,1,Z.shape[1])[None]; Z=Z*np.exp(-(np.log(np.maximum(fr,20)/c)**2)/(2*.35**2)); y=ss.istft(Z,SR,nperseg=1024)[1][:len(t)]; y=np.pad(y,(0,len(t)-len(y))); y=y/np.abs(y).max()*u**2.2+.35*np.sin(2*np.pi*np.cumsum(110*2**(u*2.5))/SR)*u**3; put(f'rise{int(d)}',y,d-.01,-4,.05,.012)
t=T(1.6); y=np.sin(2*np.pi*np.cumsum(880*2**(-t*2.2))/SR)*np.exp(-t*1.2)*.6+nz(1.6,2.4,300,3000)*.3; put('collapse',add(y,sweep(1.6,80,28,3,1.4)),0)
t=T(1.); put('hum',lp(sum(np.sin(2*np.pi*50*k*t)/k for k in (1,2,3,4,6)),700),0,-14); t=T(6); put('ring',(np.sin(2*np.pi*3100*t)*.5+np.sin(2*np.pi*3117*t)*.5)*np.minimum(1,t/1.5)*np.minimum(1,(6-t)/2),0,-20)
json.dump(B,open('../film/audio/sfx.json','w'),ensure_ascii=False,indent=0); print(len(B),'个'); print(' '.join(f"{k}:{v['dur']}/{v['peak']}" for k,v in B.items()))
