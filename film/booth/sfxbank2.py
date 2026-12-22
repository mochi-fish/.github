"""第二批音效：片子专用的拟音（生成的挑好的切干净，不行的自己合成）。顺序：sfxbank.py → motif.py → 本文件"""
import json,numpy as np,soundfile as sf,scipy.signal as ss,sys; sys.path.insert(0,'.')
from listen import load
SR=48000; O='../film/audio/sfx'; J='../film/audio/sfx.json'; B=json.load(open(J)); R=np.random.default_rng(11)
def env(y,h=240): return np.sqrt(np.convolve(y**2,np.ones(h)/h,'same')+1e-12)
def put(n,y,lv=-3,peak=None,fi=.002,fo=.03):
    y=np.asarray(y,float); y=y-y.mean(); a=int(fi*SR); b=int(min(fo,len(y)/SR*.4)*SR); y[:a]*=np.linspace(0,1,a); y[-b:]*=np.linspace(1,0,b)**1.5; y*=10**(lv/20)/(np.abs(y).max()+1e-9); sf.write(f'{O}/{n}.wav',y,SR,subtype='PCM_16'); B[n]={'file':f'audio/sfx/{n}.wav','dur':round(len(y)/SR,3),'peak':round(float(env(y).argmax()/SR if peak is None else peak),3)}
def cut(src,pre=.012,thr=.08,tail=.02,t0=0,t1=None):
    y=load(f'sfx/{src}.mp3',SR); y=y[int(t0*SR):None if t1 is None else int(t1*SR)]; e=env(y); m=e.max(); on=np.argmax(e>m*thr); off=len(e)-np.argmax(e[::-1]>m*tail); return y[max(0,on-int(pre*SR)):off]
def f(y,k,a): return ss.sosfiltfilt(ss.butter(2,a,k,fs=SR,output='sos'),y)
T=lambda d: np.arange(int(d*SR))/SR
nz=lambda d: R.standard_normal(int(d*SR))
def add(*L): n=max(len(x) for x in L); o=np.zeros(n); [o.__iadd__(np.pad(x,(0,n-len(x)))) for x in L]; return o
dl=lambda y,t: np.r_[np.zeros(int(t*SR)),y]
for n,L in dict(foil=['foil1','foil3'],crayon=['crayon2','crayon3'],crayonlong=['crayonlong2','crayonlong1'],bowl=['bowl1'],ricefall=['ricefall2','ricefall1'],slot=['slot2','slot1'],typebell=['typebell2'],band=['band2','band3'],duck=['duck2','duck3'],leadsnap=['leadsnap3'],drape=['drape1','drape2'],rings=['rings1','rings2'],wheels=['wheels1'],chain=['chain1'],wave=['wave2','wave1'],stringpull=['stringpull1'],stringcut=['stringcut2'],page_big=['page_big1','page_big2'],tailslap=['tailslap2'],shutter=['shutter1'],roomcold=['roomcold1']).items():
    for i,s in enumerate(L): put(n if i==0 else f'{n}_{i+1}',cut(s),lv={'roomcold':-16,'foil':-5}.get(n,-3))
k=1
for s in ('typer1','typer2'):
    y=load(f'sfx/{s}.mp3',SR); e=env(f(y,'hp',900),96); pk,_=ss.find_peaks(e,height=e.max()*.22,distance=int(.09*SR))
    for p in pk[:6]: put(f'tw_{k}',y[max(0,p-int(.01*SR)):p+int(.1*SR)],lv=-4); k+=1
print('打字机单键',k-1)
# 合成
t=T(.62); put('printer',f((np.sign(np.sin(2*np.pi*92*t))*.5+nz(.62))*(.55+.45*np.sign(np.sin(2*np.pi*31*t))),'bp',[700,5200]),-9)
t=T(.95); w=1+.55*np.exp(-t*4.2)*np.sin(2*np.pi*17*t); ph=2*np.pi*np.cumsum(210*w)/SR; put('twang',add((np.sin(ph)+.45*np.sin(2*ph)+.25*np.sin(3*ph))*np.exp(-t*4.4),f(nz(.02),'hp',1800)*.8),-3,peak=.004)
put('bat',add(sum(a*np.sin(2*np.pi*q*T(.16))*np.exp(-T(.16)*d) for q,a,d in ((820,1,38),(1390,.8,46),(2240,.55,60),(3480,.3,80))),f(nz(.03),'bp',[900,7000])*np.exp(-T(.03)*160)*1.6,np.sin(2*np.pi*np.cumsum(60+90*np.exp(-T(.22)*30))/SR)*np.exp(-T(.22)*18)*.9,dl(f(nz(.5),'bp',[500,2400])*np.exp(-T(.5)*9)*.05,.03)),-1,peak=.004)
t=T(5); lf=.5+.3*np.sin(2*np.pi*.31*t+1)+.2*np.sin(2*np.pi*.83*t); x=nz(5); put('wind',f(x,'bp',[180,900])*lf*1.6+f(x,'bp',[1400,4200])*lf**2*.35,-8,fi=.25,fo=.6)
t=T(.42); put('waterdrop',add(np.sin(2*np.pi*np.cumsum(480+1500*(t/.42)**1.4)/SR)*np.exp(-t*17),dl(np.sin(2*np.pi*np.cumsum(900+900*T(.3)/.3)/SR)*np.exp(-T(.3)*22)*.3,.11)),-5,peak=.01)
t=T(.42); put('waterdrop_2',np.sin(2*np.pi*np.cumsum(360+1150*(t/.42)**1.4)/SR)*np.exp(-t*15),-5,peak=.01)
y=np.zeros(int(8*SR)); 
for q in np.cumsum(R.exponential(.085,120)):
    if q>7.8: break
    d=R.uniform(.035,.09); u=T(d); f0=R.uniform(260,820); b=np.sin(2*np.pi*np.cumsum(f0*(1+u/d*.7))/SR)*np.sin(np.pi*u/d)**1.5*R.uniform(.15,1)**2; i=int(q*SR); y[i:i+len(b)]+=b[:len(y)-i]
put('tank',f(y,'lp',1500)+f(nz(8),'lp',240)*.02,-14,fi=.3,fo=.3)
put('confetti',add(np.sin(2*np.pi*np.cumsum(70+260*np.exp(-T(.12)*45))/SR)*np.exp(-T(.12)*28),f(nz(.05),'bp',[700,9000])*np.exp(-T(.05)*90),dl(sum(np.pad(dl(f(nz(.012),'hp',3500)*np.exp(-T(.012)*300)*R.uniform(.05,.16),R.uniform(0,.75)),(0,int(.82*SR)))[:int(.82*SR)] for _ in range(46)),.05)),-3,peak=.006)
put('pixel',sum(np.pad(dl(np.sign(np.sin(2*np.pi*R.choice([660,880,990,1320])*T(.018)))*np.exp(-T(.018)*120)*R.uniform(.1,.5),R.uniform(0,.8)),(0,int(.9*SR)))[:int(.9*SR)] for _ in range(60)),-16)
put('squish',add(np.sin(2*np.pi*np.cumsum(300-190*(T(.18)/.18))/SR)*np.exp(-T(.18)*14),f(nz(.12),'bp',[300,1600])*np.exp(-T(.12)*30)*.5),-4,peak=.01)
put('puff',f(nz(.28),'bp',[220,1500])*np.sin(np.pi*T(.28)/.28)**2,-9)
put('tk',add(f(nz(.006),'hp',2500)*np.exp(-T(.006)*500),np.sin(2*np.pi*2100*T(.03))*np.exp(-T(.03)*150)*.5),-8,peak=.002)
json.dump(B,open(J,'w'),ensure_ascii=False,indent=0); print(len(B),'个'); print(' '.join(f"{k}:{B[k]['dur']}/{B[k]['peak']}" for k in list(B)[156:]))
