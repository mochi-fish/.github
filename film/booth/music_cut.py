#!/usr/bin/env python3
"""把配乐素材裁到片子的节拍上：所有时刻都从 beats.json/cut.json 按名字取，换配音后重跑一遍即可。
产出 film/audio/music/*.wav + film/data/music.json（mix.py 直接读）"""
import json,os,numpy as np,soundfile as sf,scipy.signal as ss
from pedalboard import Pedalboard,HighpassFilter,LowpassFilter,Reverb,Distortion,PeakFilter,time_stretch
F='../film/'; SR=48000; CUT=json.load(open(F+'data/cut.json')); BE=json.load(open(F+'data/beats.json')); O=F+'audio/music/'; os.makedirs(O,exist_ok=True); L=[]; _c={}
def T(s,d=0.):
    a,b=s.split('.'); 
    if b=='start': return CUT[a]['start']+d
    if b=='end': return CUT[a]['end']+d
    v=BE[a][b]; return CUT[a]['start']+(v[0] if isinstance(v,list) else v)+d
def src(n):
    if n not in _c: y,sr=sf.read(f'music/raw/{n}.mp3',dtype='float32',always_2d=True); _c[n]=y if sr==SR else ss.resample_poly(y,SR,sr,axis=0).astype(np.float32)
    return _c[n].copy()
def cut(n,a,b): y=src(n); return y[int(a*SR):int(b*SR)]
def fit(y,d):
    f=len(y)/SR/d
    if abs(f-1)<.004: z=y
    else: z=ts(y,f)
    n=int(d*SR); return np.pad(z,((0,max(0,n-len(z))),(0,0)))[:n]
def ts(y,f): return time_stretch(np.ascontiguousarray(y.T,dtype=np.float32),SR,stretch_factor=float(f),high_quality=True).T
def join(*S,x=.012):
    o=S[0]
    for s in S[1:]: k=int(x*SR); w=np.linspace(0,1,k)[:,None]; o=np.concatenate([o[:-k],o[-k:]*(1-w)+s[:k]*w,s[k:]])
    return o.astype(np.float32)
def fade(y,i=.004,o=.03,p=1.4):
    y=y.copy(); a,b=int(i*SR),int(o*SR); a=min(a,len(y)); b=min(b,len(y))
    if a: y[:a]*=np.linspace(0,1,a)[:,None]
    if b: y[-b:]*=np.linspace(1,0,b)[:,None]**p
    return y
def vari(y,pos):  # pos：每个输出采样取输入的哪一处（采样号）
    pos=np.clip(pos,0,len(y)-2); i=pos.astype(int); f=(pos-i)[:,None]; return (y[i]*(1-f)+y[i+1]*f).astype(np.float32)
def stop(y,t0,d,p=1.):  # 磁带停机：t0 之后 d 秒内转速落到 0
    a=int(t0*SR); n=int(d*SR); sp=(1-np.linspace(0,1,n))**p; z=vari(y,a+np.cumsum(sp)); g=np.clip((1-np.linspace(0,1,n))*2.4,0,1)[:,None]; return np.concatenate([y[:a],z*g])
def fx(y,*P): return Pedalboard(list(P))(y.T.astype(np.float32),SR).T
def tail(y,wet=.25,room=.7,sec=1.6): return fx(np.concatenate([y,np.zeros((int(sec*SR),2),np.float32)]),Reverb(room,.4,wet,1-wet*.4))
def rms(y): e=np.sqrt((y**2).mean(1)); k=e>e.max()*.12; return 20*np.log10(np.sqrt((y[k]**2).mean())+1e-9)
def put(n,y,at,lv,duck=7,**k):  # lv：响的部分的均方根，dBFS
    y=y*10**((lv-rms(y))/20); pk=np.abs(y).max(); y=y if pk<.98 else np.tanh(y/pk*1.4)/np.tanh(1.4)*.98
    sf.write(O+n+'.wav',y,SR,subtype='PCM_24'); L.append({'file':f'audio/music/{n}.wav','at':round(at,4),'dur':round(len(y)/SR,3),'gain':0,'fi':.002,'fo':.01,'duck':duck,**k}); print(f'{n:12s} {at:7.2f} → {at+len(y)/SR:7.2f}  {rms(y):.1f} dB')
# ---------- 自己写的八音盒：同一条钩子 A D E F# …（和音效库里的「叮叮叮叮咚」是同一句）
import subprocess,mido,tempfile
def midi(tr,tailsec=2.):
    m=mido.MidiFile(ticks_per_beat=960); t0=mido.MidiTrack(); t0.append(mido.MetaMessage('set_tempo',tempo=500000)); m.tracks.append(t0); end=0
    for ch,(prog,notes,pan,vol) in enumerate(tr):
        t=mido.MidiTrack(); m.tracks.append(t); t+= [mido.Message('program_change',channel=ch,program=prog),mido.Message('control_change',channel=ch,control=10,value=pan),mido.Message('control_change',channel=ch,control=7,value=vol)]; ev=[]
        for a,n,d,v in notes: ev+=[(a,1,n,v),(a+d,0,n,0)]; end=max(end,a+d)
        x=0
        for a,on,n,v in sorted(ev): k=int(round(a*1920)); t.append(mido.Message('note_on' if on else 'note_off',channel=ch,note=n,velocity=v,time=k-x)); x=k
    d=tempfile.mkdtemp(); m.save(d+'/a.mid'); subprocess.run(['fluidsynth','-ni','-g','0.7','-R','1','-C','0','-r',str(SR),'-F',d+'/a.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',d+'/a.mid'],capture_output=True); y,_=sf.read(d+'/a.wav',always_2d=True,dtype='float32'); return y[:int((end+tailsec)*SR)]
def box(notes,step,vel=96,low=True):  # notes：半音号或 None
    m=[(i*step,n,step*3,vel-(i%2)*10) for i,n in enumerate(notes) if n]; t=[(10,m,64,120)]
    if low: t.append((10,[(i*step,b,step*6,64) for i,b in ((0,62),(4,57)) if i<len(notes)],58,84))
    return midi(t)

# ========== b02 登场：主题开头两拍 + 第 3、4 小节，末尾那个大落点正好砸在她飞扑落地上 ==========
a=T('b02.sea'); b=T('b02.land'); g=(b-a)/10; y=join(cut('theme_2',.0,1.0+.012),cut('theme_2',4.0,8.0+.9)); y=ts(y,.5/g)
y=stop(y,b-a+.10,.34); put('b02_theme',fade(y,.002,.02),a-.012,-18.5,8)
# ========== b03 被线吊着：八音盒，线一松就泄了气 ==========
a=T('b03.hoist'); b=T('b03.slack'); st=.236; y=box([81,86,88,90,86,83,81,78,79,83,86,81],st); y=stop(y,b-a-.02,.38,1.3); put('b03_box',fade(y,.002,.05),a,-25,7)
# b03 三千字人设卡：管风琴低八度慢慢压上来，她拍下「跳过」之后像快进一样往上飞，变灰那一刻掐掉
a=T('b03.wide',-.1); k=T('b03.skip')-a; e=T('b03.grey')-a; o=src('organ_1')[int(.12*SR):]; n=int(e*SR); u=np.arange(n)/SR; sp=np.where(u<k,.5,.5*2**(np.clip((u-k)/(e-k),0,1)**1.4*3.2)); y=vari(o,np.cumsum(sp)); y*=np.interp(u,[0,k,e],[.12,.75,1.])[:,None].astype(np.float32); put('b03_scroll',fade(y,.25,.004),a,-24,6)
# b03 她的调子：拨弦踮脚；每次「不要。」音乐都停下来让她说
a=T('b03.tag'); b=T('b03.no1'); y=fit(cut('sneak_1',4.835,4.835+4*.53571),b-a); put('b03_sneak1',tail(fade(y,.002,.05),.12,.3,.5),a,-23,5)
a=T('b03.ask2'); b=T('b03.no2'); y=fit(cut('sneak_1',9.12,9.12+.53571),b-a); put('b03_sneak2',tail(fade(y,.002,.05),.12,.3,.4),a,-23,5)
a=T('b03.call'); b=T('b03.blk1'); y=fit(cut('sneak_1',11.265,11.265+3*.53571),b-a); put('b03_sneak3',tail(fade(y,.002,.05),.12,.3,.5),a,-23,5)
# b03 金光柱升起来：主题的大落点倒着放，涨到切镜那一刻
a=T('b03.beam'); e=T('b03.end'); y=cut('theme_2',7.99,7.99+e-a)[::-1]; put('b03_swell',fade(y,.05,.006),a,-19,4)
# ========== b04 三个影子对准的那一下：整个和弦亮开，水一直流到她被气泡拱歪 ==========
a=T('b04.snap'); b=T('b04.push'); y=cut('water_2',.0,b-a+.5); y=stop(y,b-a+.03,.3); put('b04_water',fade(y,.001,.02),a-.012,-20,8)
# ========== b05 踮脚去开抽屉 → 门砸下来 ==========
b=T('b05.gate'); a=T('b05.start',.22); y=fit(cut('sneak_2',4.28,4.28+8*.53571),b-a); put('b05_sneak1',fade(y,.002,.012),a,-22,6)
a=T('b05.flip'); b=T('b05.no'); y=fit(cut('sneak_1',9.12,9.12+4*.53571),b-a); put('b05_sneak2',fade(y,.002,.03),a,-24,6)
# ========== b06 必杀技就绪：管风琴压上来，金箔一掀就卡住 ==========
f=T('b06.full'); p=T('b06.peel'); o=src('organ_2'); up=fade(o[int(.12*SR):int((.12+.62)*SR)][::-1],.35,.01); y=np.concatenate([up,o[int(.10*SR):int((.10+p-f+.6)*SR)]]); y=stop(y,.62+p-f+.02,.42,1.2); put('b06_organ',fade(y,.02,.02),f-.62,-16.5,5)
# b06 定妆照：电话等候音乐。镜头越推越近，音高越来越沉
a=T('b06.cut'); b=T('b06.enter'); n=int((b-a+.06)*SR); t=np.arange(n)/SR; w0=T('b06.push')-a; sp=1-.13*np.clip((t-w0)/(b-a-w0),0,1)**1.5+.006*np.sin(t*5.1)*np.clip((t-w0)/2,0,1); h=src('hold_1'); y=vari(h,np.cumsum(sp)+.005*SR); y=fx(y,HighpassFilter(330),LowpassFilter(3300),PeakFilter(1300,4,.8),Distortion(6)); put('b06_hold',fade(y,.002,.02),a,-27,3)
# ========== b07 倒带：同一段等候音乐倒着放，先快后慢停住 ==========
a=T('b07.start'); b=T('b07.conf'); d=b-a; n=int(d*SR); u=np.arange(n)/n; sp=3.6*(1-u)**1.15+.12; r=fx(h[:int(9.*SR)][::-1],HighpassFilter(250),LowpassFilter(6000),Distortion(8)); y=vari(r,np.cumsum(sp)); put('b07_rew',fade(y,.01,.06),a,-22,3)
# b07 肯配合的那一次：战斗曲，用它自己的急停停进小书桌
c=T('b07.hush'); a=T('b07.grab',.12); y=cut('battle_2',7.02-(c-a),7.02+.02); put('b07_battle',fade(y,.35,.012),a,-17.5,11)
# b07 她自己写：一把很轻的吉他，笔芯一断它也停
a=T('b07.top',.05); e=T('b07.snap'); y=src('guitar_1'); y=fx(y[int(.55*SR):int((.55+e-a)*SR)],LowpassFilter(2600)); put('b07_write',fade(y,.002,.012),a,-31,2)
# b07 翻回第 0 秒那格：八音盒 + 很薄的垫音，猫一瘫就停
a=T('b07.fly'); b=T('b07.flop'); y=box([81,86,88,90,None,86,None,83,81,None],(b-a)/9.4,100); s=src('star_1')[int(7.6*SR):int((7.6+b-a+.6)*SR)]; m=min(len(y),len(s)); z=y[:m]*1.+s[:m]*(10**((rms(y)-9-rms(s))/20)); z=stop(z,b-a-.02,.3); put('b07_box',fade(z,.01,.03),a,-23,7,auto=[[a,-10],[a+.42,-10],[a+.6,0]])  # 前半秒压着，把「还问我」让出来
# ========== b08 展厅试玩机：芯片音乐；她说「不要。」就停，身体断流时整台停机 ==========
p=60/126; a=T('b08.title'); b=T('b08.no'); y=fit(cut('chip_2',.0,3*p),b-a-.03); put('b08_chip1',fade(y,.002,.02),a,-23,7)
a=T('b08.term'); b=T('b08.burst'); y=fit(cut('chip_2',4*p,7*p),b-a); y=fx(y,LowpassFilter(1500)); put('b08_chip2',fade(y,.05,.01),a,-28,5)
a=T('b08.burst'); b=T('b08.flat'); y=join(fit(cut('chip_2',12*p,16*p),b-a),cut('chip_2',16*p,18*p)); y=stop(y,b-a,.55,1.1); put('b08_chip3',fade(y,.002,.03),a,-20,7)
# ========== b09 星图：几乎没有音乐。钢琴的第一声落在「第一次被叫名字」上 ==========
n0=T('b09.name'); a=T('b09.map'); e=T('b09.neu'); y=src('star_2'); s=7.17-(n0-a); y=y[int(s*SR):int((s+e-a)*SR)]; put('b09_pad',fade(y,.6,.5),a-.0,-27,2)
# 「不 说 去 哪」一字一个音：A D E F#。第五个音不来，一直欠到片尾
for i,(k,nn) in enumerate(zip(('c1','c2','c3','c4'),(69,74,76,78))):
    y=midi([(0,[(0,nn,2.6,70),(0,nn-12,2.6,46)],64,116)],1.6); y=fx(y,LowpassFilter(2300),Reverb(.86,.35,.42,.8)); put(f'b09_n{i+1}',fade(y,.002,.9),T('b09.'+k),-25+i*.8,1)
# 大远景：暖回来一点，两三个音
a=T('b09.wide'); s=src('star_2'); d1=T('b09.send')-a; y1=s[int((22.47-.02)*SR):int((22.47-.02+d1+.3)*SR)]; y2=s[int((26.38-.02)*SR):int((26.38-.02+T('b09.end')-T('b09.send'))*SR)]; put('b09_warm1',fade(y1,.002,.6),a,-28,2); put('b09_warm2',fade(y2,.002,.25),T('b09.send'),-27,2)
# ========== b10 抽卡大戏：吹吹打打，幕布一抽，连带音乐一起被拖走 ==========
a=T('b10.slam'); b=T('b10.whip'); y=cut('carnival_2',.475,.475+b-a+1.4); y=stop(y,b-a+.02,.46,.9); put('b10_carnival',fade(y,.001,.02),a,-17.5,8)
a=T('b10.box'); b=T('b10.land'); y=fit(cut('sneak_2',12.85,12.85+4*.53571),b-a); put('b10_sneak1',fade(y,.002,.012),a,-23,6)
# 地上剩三样：八音盒四个音，第五个没有
a=T('b10.left',.1); y=box([81,None,86,None,88,None,90],.3,88,False); put('b10_box',fade(tail(y,.3,.8,1.)[:int((T('b10.sheetOut')+.5-a)*SR)],.002,.7),a,-28,7)
# ========== b11 安装卡：一把吉他；末尾四个音，第五个被撕页打断 ==========
a=T('b11.lock'); e=T('b11.end'); y=src('guitar_2'); y=y[int(.52*SR):int((.52+e-a+.03)*SR)]; q=int(1.35*SR); g=np.ones(len(y)); g[-q:]=np.linspace(1,.12,q); put('b11_guitar',fade(y*g[:,None].astype(np.float32),.002,.04),a,-24,2)
y=midi([(24,[(i*.29,n,1.2,92) for i,n in enumerate((69,74,76,78))],64,120)],.1); put('b11_four',fade(y[:int(1.2*SR)],.002,.03),e-1.2,-23,2)
# ========== b12 欠着的第五个音：「大」字上，主题的大落点回来，黑场一刀切掉 ==========
w=T('b12.start')+BE['b12']['w'][3]; e=T('b12.black'); y=cut('theme_2',7.985,7.985+e-w+.05); put('b12_hit',fade(y,.001,.02),w-.01,-20,3)
json.dump(L,open(F+'data/music.json','w'),ensure_ascii=False,indent=0); print(len(L),'段')
