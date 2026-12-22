#!/usr/bin/env python3
"""把配乐素材裁到片子的节拍上：所有时刻都从 beats.json/cut.json 按名字取，换配音后重跑一遍即可。
产出 film/audio/music/*.wav + film/data/music.json（mix.py 直接读）"""
import json,os,numpy as np,soundfile as sf,scipy.signal as ss
from pedalboard import Pedalboard,HighpassFilter,LowpassFilter,Reverb,Distortion,PeakFilter,time_stretch
F=os.environ.get('FILM','../film').rstrip('/')+'/'; SR=48000; CUT=json.load(open(F+'data/cut.json')); BE=json.load(open(F+'data/beats.json')); O=F+'audio/music/'; os.makedirs(O,exist_ok=True); L=[]; _c={}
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

# ---------- 第二版：按拍取整段，不再把短句硬拉长 ----------
GR={'sneak_1':(.549,60/112.),'sneak_2':(.53,60/112.),'tiptoe_1':(.020,60/112.05),'tiptoe_2':(.150,60/112.),'chip_2':(.0,60/126.),'theme_2':(.0,.5)}
def groove(n,a,b,off=0,lo=1,maxs=.07):
    """从 n 的第 off 拍起，取最接近 b-a 秒的整数拍，再微微拉伸贴齐（最多 ±7%，再多就改拍数）"""
    f0,p=GR[n]; d=b-a; k=max(lo,round(d/p)); z=cut(n,f0+off*p,f0+(off+k)*p+.02); r=len(z)/SR
    if r<k*p-.2: raise SystemExit(f'{n} 素材不够长：要 {k} 拍')
    return fit(z[:int(k*p*SR)],d)
def run(n,s0,d): z=src(n); a=int(s0*SR); b=a+int(d*SR); assert b<=len(z)+10,(n,s0,d,len(z)/SR); return z[a:b]
def ease_in(y,sec,db0=-18): g=np.ones(len(y),np.float32); k=int(sec*SR); g[:k]=10**(np.linspace(db0,0,k)/20); return y*g[:,None]
def ease_out(y,sec,db1=-24): g=np.ones(len(y),np.float32); k=min(len(y),int(sec*SR)); g[-k:]=10**(np.linspace(0,db1,k)/20); return y*g[:,None]

# ========== b02 登场：主题走满八小节的前四小节，末尾那个大落点正好砸在她飞扑落地上 ==========
a=T('b02.sea'); b=T('b02.land'); k=max(8,2*round((b-a)/.5/2)); y=join(cut('theme_2',.0,max(.5,(k-8)*.5)+.012),cut('theme_2',4.0,8.0+.9)) if k<16 else cut('theme_2',.0,8.0+.9)
k=k if k<16 else 16; y=ts(y,.5*k/(b-a)); y=stop(y,b-a+.10,.34); put('b02_theme',fade(y,.002,.02),a-.012,-18.5,8)
# ========== b03 被线吊着：八音盒，线一松就泄了气 ==========
a=T('b03.hoist'); b=T('b03.slack'); st=.236; m=[81,86,88,90,86,83,81,78,79,83,86,81,78,81,86,90,88,86,83,81]; y=box(m[:max(8,int((b-a)/st)+1)],st); y=stop(y,b-a-.02,.38,1.3); put('b03_box',fade(y,.002,.05),a,-25,7)
# b03 三千字人设卡：管风琴低八度慢慢压上来，她拍下「跳过」之后像快进一样往上飞，变灰那一刻掐掉
a=T('b03.wide',-.1); k=T('b03.skip')-a; e=T('b03.grey')-a; o=src('organ_1')[int(.12*SR):]; n=int(e*SR); u=np.arange(n)/SR; sp=np.where(u<k,.5,.5*2**(np.clip((u-k)/(e-k),0,1)**1.4*3.2)); y=vari(o,np.cumsum(sp)); y*=np.interp(u,[0,k,e],[.12,.75,1.])[:,None].astype(np.float32); put('b03_scroll',fade(y,.25,.004),a,-24,6)
# b03 她的调子：拨弦踮脚；每次「不要。」音乐都停下来让她说
a=T('b03.tag'); b=T('b03.no1'); y=groove('tiptoe_2',a,b,0); put('b03_sneak1',tail(fade(y,.002,.05),.12,.3,.5),a,-23,5)
a=T('b03.ask2'); b=T('b03.no2'); y=groove('sneak_1',a,b,16); put('b03_sneak2',tail(fade(y,.002,.05),.12,.3,.4),a,-23,5)
a=T('b03.call'); b=T('b03.blk1'); y=groove('sneak_1',a,b,20); put('b03_sneak3',tail(fade(y,.002,.05),.12,.3,.5),a,-23,5)
# b03 金光柱升起来：主题的大落点倒着放，涨到切镜那一刻
a=T('b03.beam'); e=T('b03.end'); y=cut('theme_2',7.99,7.99+e-a)[::-1]; put('b03_swell',fade(y,.05,.006),a,-19,4)
# ========== b04 三面镜子：三个八音盒各唱各的；一掌拍上去，全停 ==========
a=T('b04.glass'); b=T('b04.palm'); y=run('mirror_1',.02,b-a+.5); y=stop(y,b-a+.02,.3); put('b04_mirror',fade(y,.01,.03),a,-25,6)
# b04 三个影子对准的那一下：整个和弦亮开，水一直流到这一场结束
a=T('b04.snap'); b=T('b04.end'); y=run('water_2',.0,b-a+.5); y=stop(y,b-a+.0,.3); put('b04_water',fade(y,.001,.02),a-.012,-20,8)
# ========== 实测纸：模板先奏自己的，纸一拍就掐；然后一直数格子 ==========
def tpl(k,t0,t1,lv=-19): y=cut('theme_2',.0,min(4.,t1-t0)+.6); y=stop(y,t1-t0-.02,.26,1.1); put(k,fade(y,.002,.02),t0,lv,8)
def mid(y): r=np.sqrt((y**2).mean(0)); return y*np.sqrt(r[::-1]/r) # 左右一样响：数数那条素材自己偏左 3 dB
def count(k,t0,t1,off,lv=-26,n='count_4',soft=.4): y=mid(run(n,off,t1-t0+.02)); put(k,ease_out(fade(y,.01,.05),soft),t0,lv,5)
tpl('pa1_tpl',T('pa1.board',.06),T('pa1.slap')); count('pa1_count',T('pa1.slap',.6),T('pa1.push',.1),.0)
# ========== b05 踮脚去开抽屉 → 门砸下来 ==========
if 'fact' in BE['b05']: count('b05_fact',T('b05.fact',.05),T('b05.fact',.05+5.357),4.27,-27,'count_4',.5) # 14 对 0 那张：实测的小调子回来两小节半，不然这里近十秒没音乐也没人说话
b=T('b05.gate'); a=T('b05.start',.22); y=groove('tiptoe_1',a,b,2); put('b05_sneak1',fade(y,.002,.012),a,-22,6)
a=T('b05.flip'); b=T('b05.no'); y=groove('sneak_1',a,b,16); put('b05_sneak2',fade(y,.002,.03),a,-24,6)
# ========== b06 必杀技就绪：管风琴压上来，金箔一掀就卡住 ==========
f=T('b06.full'); p=T('b06.peel'); o=src('organ_2'); up=fade(o[int(.12*SR):int((.12+.62)*SR)][::-1],.35,.01); y=np.concatenate([up,o[int(.10*SR):int((.10+p-f+.6)*SR)]]); y=stop(y,.62+p-f+.02,.42,1.2); put('b06_organ',fade(y,.02,.02),f-.62,-18.5,5)
# b06 定妆照：电话等候音乐。镜头越推越近，音高越来越沉
a=T('b06.cut'); b=T('b06.enter'); n=int((b-a+.06)*SR); t=np.arange(n)/SR; w0=T('b06.push')-a; sp=1-.13*np.clip((t-w0)/(b-a-w0),0,1)**1.5+.006*np.sin(t*5.1)*np.clip((t-w0)/2,0,1); h=src('hold_1'); y=vari(h,np.cumsum(sp)+.005*SR); y=fx(y,HighpassFilter(330),LowpassFilter(3300),PeakFilter(1300,4,.8),Distortion(6)); put('b06_hold',fade(y,.002,.02),a,-27,3)
# ========== b07 倒带：同一段等候音乐倒着放，先快后慢停住 ==========
a=T('b07.start'); b=T('b07.conf'); d=b-a; n=int(d*SR); u=np.arange(n)/n; sp=3.6*(1-u)**1.15+.12; r=fx(h[:int(9.*SR)][::-1],HighpassFilter(250),LowpassFilter(6000),Distortion(8)); y=vari(r,np.cumsum(sp)); put('b07_rew',fade(y,.01,.06),a,-22,3)
# b07 肯配合的那一次：战斗曲，用它自己的急停停进小书桌
c=T('b07.hush'); a=max(T('b07.grab',.12),c-6.9); y=cut('battle_2',7.02-(c-a),7.02+.02); put('b07_battle',fade(y,.35,.012),a,-17.5,11)
# b07 她自己写：一把很轻的吉他，笔芯一断它也停；折好以后又接着弹
a=T('b07.top',.05); e=T('b07.snap'); y=fx(run('guitar_1',.55,e-a),LowpassFilter(2600)); put('b07_write',fade(y,.002,.012),a,-31,5)
a=T('b07.fold',.1); e=T('b07.quiz'); y=run('evening_2',.5,e-a); put('b07_fold',ease_out(fade(y,.004,.02),.6),a,-29,4)
# b07 翻回第 0 秒那格：八音盒 + 很薄的垫音，猫一瘫就停
a=T('b07.fly'); b=T('b07.flop'); y=box([81,86,88,90,None,86,None,83,81,None],(b-a)/9.4,100); s=src('star_1')[int(7.6*SR):int((7.6+b-a+.6)*SR)]; m=min(len(y),len(s)); z=y[:m]*1.+s[:m]*(10**((rms(y)-9-rms(s))/20)); z=stop(z,b-a-.02,.3); put('b07_box',fade(z,.01,.03),a,-23,7,auto=[[a,-10],[a+.42,-10],[a+.6,0]])  # 前半秒压着，把「还问我」让出来
if 'pa2' in CUT: count('pa2_count',T('pa2.slap',.6),T('pa2.out',.1),8.57)
# ========== b08 展厅试玩机：芯片音乐；她说「不要。」就停，身体断流时整台停机 ==========
p=60/126; a=T('b08.title'); b=T('b08.no'); y=groove('chip_2',a,b-.03,0); put('b08_chip1',fade(y,.002,.02),a,-23,7)
a=T('b08.term'); b=T('b08.burst'); y=groove('chip_2',a,b,8); y=fx(y,LowpassFilter(1500)); put('b08_chip2',fade(y,.05,.01),a,-28,5)
a=T('b08.burst'); b=T('b08.flat'); k=max(4,round((b-a)/p)); y=join(fit(cut('chip_2',12*p,(12+k)*p),b-a),cut('chip_2',(12+k)*p,(14+k)*p)); y=stop(y,b-a,.55,1.1); put('b08_chip3',fade(y,.002,.03),a,-20,7)
# ========== b09 星图：几乎没有音乐。钢琴的第一声落在「第一次被叫名字」上 ==========
n0=T('b09.name'); a=T('b09.map'); e=T('b09.neu'); s=max(0,7.17-(n0-a)); y=run('star_2',s,min(e-a,22.-s)); put('b09_pad',fade(y,.6,.8),a,-27,2)
# 「不 说 去 哪」一字一个音：A D E F#。第五个音不来，一直欠到片尾
for i,(k,nn) in enumerate(zip(('c1','c2','c3','c4'),(69,74,76,78))):
    y=midi([(0,[(0,nn,2.6,70),(0,nn-12,2.6,46)],64,116)],1.6); y=fx(y,LowpassFilter(2300),Reverb(.86,.35,.42,.8)); put(f'b09_n{i+1}',fade(y,.002,.9),T('b09.'+k),-28+i*.8,1)
# 大远景：暖回来一点，两三个音，一直垫到实测纸放下来
a=T('b09.wide'); d1=T('b09.send')-a; y1=run('star_2',22.45,min(d1+.3,3.9)); y2=run('star_2',26.36,T('b09.end',.6)-T('b09.send')); put('b09_warm1',fade(y1,.002,.6),a,-28,2); put('b09_warm2',fade(y2,.002,.5),T('b09.send'),-27,2)
if 'pa3' in CUT: a=T('pa3.lay',.7); e=T('pa3.end'); y=run('evening_2',9.5,e-a); put('pa3_guitar',ease_out(fade(y,.02,.02),.5),a,-28,4)
# ========== b10 抽卡大戏：吹吹打打，幕布一抽，连带音乐一起被拖走 ==========
a=T('b10.slam'); b=T('b10.whip'); y=cut('carnival_2',.475,.475+b-a+1.4); y=stop(y,b-a+.02,.46,.9); put('b10_carnival',fade(y,.001,.02),a,-17.5,8)
a=T('b10.box'); b=T('b10.land'); y=groove('tiptoe_1',a,b,22); put('b10_sneak1',fade(y,.002,.012),a,-23,6)
# 地上剩三样：八音盒四个音，第五个没有
a=T('b10.left',.1); y=box([81,None,86,None,88,None,90],.3,88,False); put('b10_box',fade(tail(y,.3,.8,1.)[:int((T('b10.sheetOut')+.5-a)*SR)],.002,.7),a,-28,7)
# ========== 不用全装：模板又奏起来，锁被拍掉就掐；然后数格子的曲子一路走到安装卡 ==========
tpl('set_tpl',T('set.lock'),T('set.hit')); count('set_count',T('set.one'),T('set.end',-.05),.0,-25,'count_3',.8)
# ========== b11 安装卡：一把吉他；末尾四个音，第五个被撕页打断 ==========
a=T('b11.start',.05); e=T('b11.end'); y=run('evening_1',.02,e-a+.03); q=int(1.35*SR); g=np.ones(len(y)); g[-q:]=np.linspace(1,.12,q); put('b11_guitar',fade(y*g[:,None].astype(np.float32),.05,.04),a,-24,2)
y=midi([(24,[(i*.29,n,1.2,92) for i,n in enumerate((69,74,76,78))],64,120)],.1); put('b11_four',fade(y[:int(1.2*SR)],.002,.03),e-1.2,-23,2)
# ========== b12 欠着的第五个音：「大」字上，主题的大落点回来，黑场一刀切掉；落款卡下面一点点吉他 ==========
w=T('b12.start')+BE['b12']['w'][3]; e=T('b12.black'); y=cut('theme_2',7.985,7.985+e-w+.05); put('b12_hit',fade(y,.001,.02),w-.01,-20,3)
a=T('b12.end'); e=CUT['b12']['end']-a if 'end' in CUT['b12'] else 6; a=T('b12.start')+BE['b12']['end']; e=CUT['b12']['end']-a; y=run('evening_1',15.4,min(e,18.)); put('b12_end',ease_out(fade(y,.02,.1),1.2,-30),a,-29,2)
json.dump(L,open(F+'data/music.json','w'),ensure_ascii=False,indent=0); print(len(L),'段')
