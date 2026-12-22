"""主题五个音「叮叮叮叮，咚」的各种编配 + 几样要合成的音。产出直接进音效库 film/audio/sfx"""
import json,os,subprocess,sys,numpy as np,soundfile as sf,mido,tempfile
sys.path.insert(0,'.'); SR=48000; SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'; O='../film/audio/sfx'; J='../film/audio/sfx.json'; B=json.load(open(J)); TMP=tempfile.mkdtemp(dir='.')
import scipy.signal as ss
def midi(tracks,tail=2.5):
    """tracks=[(音色号|'drum', [(秒,音高,秒长,力度)], 声像 0-127, 音量)] → 立体声"""
    m=mido.MidiFile(ticks_per_beat=960); t0=mido.MidiTrack(); t0.append(mido.MetaMessage('set_tempo',tempo=500000)); m.tracks.append(t0); ch=0; end=0
    for prog,notes,pan,vol in tracks:
        c=9 if prog=='drum' else ch; ch+= prog!='drum'; ch+= ch==9; tr=mido.MidiTrack(); m.tracks.append(tr); ev=[]
        if prog!='drum': tr.append(mido.Message('program_change',channel=c,program=prog))
        tr.append(mido.Message('control_change',channel=c,control=10,value=pan)); tr.append(mido.Message('control_change',channel=c,control=7,value=vol))
        for t,n,d,v in notes: ev+=[(t,1,n,v),(t+d,0,n,0)]; end=max(end,t+d)
        x=0
        for t,on,n,v in sorted(ev): k=int(round(t*1920)); tr.append(mido.Message('note_on' if on else 'note_off',channel=c,note=n,velocity=v,time=k-x)); x=k
    f=f'{TMP}/a.mid'; m.save(f); subprocess.run(['fluidsynth','-ni','-g','0.7','-R','1','-C','0','-r',str(SR),'-F',f'{TMP}/a.wav',SF,f],capture_output=True); y,_=sf.read(f'{TMP}/a.wav',always_2d=True); return y[:int((end+tail)*SR)]
def T(d): return np.arange(int(d*SR))/SR
def st(y): return np.stack([y,y],1) if y.ndim==1 else y
def mix(*L): n=max(len(a) for a in L); o=np.zeros((n,2)); [o.__iadd__(np.pad(st(a),((0,n-len(a)),(0,0)))) for a in L]; return o
def dl(y,t): return np.pad(st(y),((int(t*SR),0),(0,0)))
def put(n,y,lv=-3,peak=None,fo=.05,cut=None):
    y=st(np.asarray(y,float)); y=y-y.mean(0)
    if cut: y=y[:int(cut*SR)]
    b=int(fo*SR); y[-b:]*=np.linspace(1,0,b)[:,None]**1.5; y[:48]*=np.linspace(0,1,48)[:,None]; y*=10**(lv/20)/(np.abs(y).max()+1e-9); sf.write(f'{O}/{n}.wav',y,SR,subtype='PCM_16'); m=np.abs(y).max(1); e=np.sqrt(np.convolve(m**2,np.ones(480)/480,'same')); B[n]={'file':f'audio/sfx/{n}.wav','dur':round(len(y)/SR,3),'peak':round(float(peak if peak is not None else e.argmax()/SR),3)}
def lp(y,f): return ss.sosfiltfilt(ss.butter(2,f,'lp',fs=SR,output='sos'),y,axis=0)
def hp(y,f): return ss.sosfiltfilt(ss.butter(2,f,'hp',fs=SR,output='sos'),y,axis=0)
def drop(d=1.6,f0=130,f1=38,k=16,dec=3): t=T(d); return np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*k))/SR)*np.exp(-t*dec)
def crush(y,hold=6,bits=5): z=y.copy(); n=len(z)//hold*hold; z=z[:n]; z=np.repeat(z[::hold],hold,0)[:n]; q=2**bits; return np.round(z*q)/q
M=[81,86,88,90]; G=.072 # A5 D6 E6 F#6 —— 咚=D
def four(prog,vol=100,g=G,d=.5,oct=0,vel=112,pan=64): return (prog,[(i*g,m+12*oct,d,vel-(3-i)*6) for i,m in enumerate(M)],pan,vol)
D=4*G+.03
dong=lambda t: [(47,[(t,38,1.6,127),(t,45,1.2,90)],64,127),(48,[(t,50,.9,96),(t,57,.9,90),(t,62,.9,90)],64,84),(61,[(t,50,.5,112),(t,57,.5,104),(t,62,.5,104)],64,92),(14,[(t,62,2,76)],64,60)]
def dsub(t): return dl(drop()*.55,t)
def norm(y): return y/(np.abs(y).max()+1e-9)
four_b=[four(9,112),four(8,100,oct=0,pan=50),four(46,96,oct=-1,pan=78),four(98,44)]
y=midi(four_b+dong(D)); put('tpl',mix(norm(y),dsub(D)),-2,peak=D,cut=2.6,fo=.5)
put('tpl4',midi(four_b),-6,peak=3*G,cut=1.9,fo=.5)
put('dong',mix(norm(midi(dong(0),3)),dsub(0)),-1,peak=.01,cut=3.4,fo=.8)
put('dong_dry',mix(norm(midi([(47,[(0,38,1.6,127)],64,127)],2)),dsub(0)*1.2),-1,peak=.01,cut=2.2,fo=.5)
put('timpani',midi([(47,[(0,41,1.2,120)],64,127)],1.6),-2,peak=.01,cut=1.8,fo=.4); put('timpani_2',midi([(47,[(0,45,1.2,127)],64,127)],1.6),-1,peak=.01,cut=1.8,fo=.4)
# 单音（星图的点、方块、折纸），D 大调：1 2 3 5 6 一路上去
for i,m in enumerate([74,76,78,81,83,86,88,90,93,95]): put(f'note_{i+1}',midi([(0,[(0,m-12,1.6,74)],64,110),(8,[(0,m,1.2,58)],64,80)],1.8),-7,peak=.012,cut=2.6,fo=.8)
for i,m in enumerate([81,83,86,88,93]): put(f'star_{i+1}',midi([(9,[(0,m,.9,118)],64,118),(8,[(0,m+12,.8,96),(.03,m+12,.6,60)],64,92),(14,[(0,m-12,1,60)],64,50)],1.4),-5,peak=.01,cut=1.7,fo=.5)
for i,m in enumerate([62,66,69,74,78,81]): put(f'pluck_{i+1}',midi([(45,[(0,m,.3,112)],64,120)],.7),-6,peak=.012,cut=.9,fo=.3)
# 音乐盒（甜到走调）、电梯音乐、八比特、吉他四个音、钢琴四个音
def wob(y,c=18,f=4.6): n=len(y); t=np.arange(n)/SR; d=(1-np.cos(2*np.pi*f*t))*c*1e-5*SR/ (2*np.pi*f)*4; i=np.clip(np.arange(n)-d,0,n-1); k=i.astype(int); a=(i-k)[:,None]; return y[k]*(1-a)+y[np.minimum(k+1,n-1)]*a
bx=[(i*.26,m,1.1,96) for i,m in enumerate(M+[74])]+[(i*.52,n,.9,60) for i,n in enumerate([62,57,62])]
put('tpl_box',wob(midi([(10,bx,64,120)],2)),-8,peak=.01,cut=3.2,fo=.8)
def bar(t,ch,v=54): return [(t,n,.16,v) for n in ch]+[(t+.42,n,.12,v-8) for n in ch]
prog=[[54,57,61,64],[55,59,62,66],[57,61,64,67],[54,57,62,66]]; lift=[]; bass=[]; mel=[]; hats=[]
for r in range(4):
    for b,ch in enumerate(prog): t=(r*4+b)*1.12; lift+=bar(t,ch)+bar(t+.56,ch,48); bass+=[(t,[38,43,45,38][b],.4,76),(t+.56,[45,38,40,45][b],.35,62)]; hats+=[(t+k*.28,42,.05,30 if k%2 else 44) for k in range(4)]
    for i,m in enumerate(M+[74]): mel+=[(r*4*1.12+i*.42+(.14 if i==4 else 0),m-12 if r%2 else m,.5 if i<4 else 1.2,84)]
put('lift',midi([(4,lift,50,78),(32,bass,64,92),(11,mel,78,104),(73,[(a,b,c,d-24) for a,b,c,d in mel],44,60),('drum',hats,64,50)],1),-12,peak=.01,fo=.6)
sq=lambda f,d,duty=.25: np.where((T(d)*f)%1<duty,1.,-1.)
def chip(ns,duty=.25,dec=5): L=[]; [L.append(dl(sq(440*2**((m-69)/12),d,duty)*np.exp(-T(d)*dec),t)) for t,m,d in ns]; return mix(*L)
put('tpl_8bit',crush(mix(chip([(i*.09,m,.22) for i,m in enumerate(M)]+[(.4,74,.5)]),chip([(.4,50,.5),(.4,38,.5)],.5)*.8),4,6),-12,peak=.4,fo=.15)
mel8=[0,4,7,9,12,9,7,4,2,5,9,12,14,12,9,5]; a=[]; b8=[]; dr=[]
for r in range(8):
    for i in range(8): a.append((r*.96+i*.12,74+mel8[(i+(r%2)*8)%16],.11)); 
    for i in range(4): b8.append((r*.96+i*.24,[38,38,43,45][r%4],.2))
nzz=np.random.default_rng(3).standard_normal(int(9*SR))
hat=np.zeros(int(8*SR)); [hat.__setitem__(slice(int(k*.24*SR),int(k*.24*SR)+2400),nzz[:2400]*np.exp(-np.arange(2400)/500)) for k in range(32)]
put('bgm_8bit',crush(mix(chip(a,.25,6)*.7,chip(b8,.5,3)*.9,hat*.35),5,5),-14,peak=.01,fo=.2)
put('tpl_guitar4',midi([(24,[(i*.34,m-12,2.2,86-i*4) for i,m in enumerate(M)]+[(0,50,3,60),(0,57,3,50)],64,120)],3),-7,peak=.01,cut=4.6,fo=1.4)
put('tpl_piano4',midi([(0,[(i*.62,m-12,2.6,60-i*3) for i,m in enumerate(M)],64,120)],3.5),-9,peak=.01,cut=5.6,fo=1.8)
# 管风琴：就绪和弦（断在半个音上由混音切）；低音铺底
put('organ',midi([(19,[(0,n,3.6,104) for n in (38,45,50,57,62,66,69,74)],64,112),(52,[(0,n,3.6,70) for n in (62,66,69)],64,60)],1.2),-4,peak=.4,fo=.5)
put('organ_cut',midi([(19,[(0,n,.5,104) for n in (38,45,50,57,62,66,69,73)],64,112)],.12),-4,peak=.2,cut=.52,fo=.02)
# 上行琶音（骨架长出来）、心跳、平线
put('arp',midi([(98,[(i*.045,m,.5,92) for i,m in enumerate([50,54,57,62,66,69,74,78,81,86,90,93,98])],64,108),(46,[(i*.045,m,.6,96) for i,m in enumerate([50,54,57,62,66,69,74,78,81,86,90,93,98])],64,96)],1.2),-7,peak=.55,cut=1.9,fo=.6)
hb=mix(drop(.5,74,44,20,13),dl(drop(.45,66,40,20,14)*.7,.24)); put('heart',lp(hb,180),-3,peak=.02,fo=.1)
t=T(3.2); put('flat',np.sin(2*np.pi*988*t)*np.minimum(1,t/.01)*.6+np.sin(2*np.pi*1976*t)*.08,-20,peak=.02,fo=.06)
put('beepdot',np.sin(2*np.pi*988*T(.09))*np.exp(-T(.09)*18),-14,peak=.004,fo=.02)
# 三层观众分不清但身体知道：蓄力（反向镲 + 上滑）
rng=np.random.default_rng(5); n=int(1.6*SR); u=np.arange(n)/n; cy=hp(rng.standard_normal(n),3500)*u**3; sw=np.sin(2*np.pi*np.cumsum(120*2**(u*3.2))/SR)*u**2*.35; put('revcym',mix(cy*.6,sw),-6,peak=1.59,fo=.004)
t=T(1.1); fl=np.sin(2*np.pi*np.cumsum(620*2**(-t*3.4))/SR)*np.exp(-t*2.2); put('unlight',mix(fl*.6,hp(rng.standard_normal(len(t)),2500)*np.exp(-t*14)*.5,drop(1.1,90,34,8,4)*.6),-5,peak=.02,fo=.2)
t=T(1.0); al=sum(np.sin(2*np.pi*f*t+i)*np.exp(-t*(3+i)) for i,f in enumerate((1174.7,1760,2349.3,2960))); put('lightup',mix(al*.5,midi([(9,[(0,93,.6,110),(.05,98,.8,120)],64,110)],1)*2),-7,peak=.05,cut=1.4,fo=.5)
json.dump(B,open(J,'w'),ensure_ascii=False,indent=0); print(len(B),'个'); import shutil; shutil.rmtree(TMP)
