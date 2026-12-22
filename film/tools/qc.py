"""成片体检：python tools/qc.py 片子.mp4 → 每帧变化量找出「跳一下」的帧、停住不动的段、闪得太快的段、意外的黑帧。约 1 分钟"""
import sys,json,cv2,numpy as np
cut=json.load(open('data/cut.json')); be=json.load(open('data/beats.json')); v=cv2.VideoCapture(sys.argv[1]); fps=v.get(5); N=int(v.get(7)); P=None; D=[]; L=[]; Z=[]; W,H=240,135; G=[]
while True:
    ok,f=v.read()
    if not ok: break
    s=cv2.resize(f,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32); l=cv2.cvtColor(s.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32); L.append(l.mean()); G.append((l/255)**2.2 if len(G)<0 else None); 
    D.append(0 if P is None else float(np.abs(s-P).mean())); Z.append(0 if P is None else float((np.abs(s-P).max(2)>1.2).mean())); 
    if P is None: PL=l; F=[]
    F.append((float((((l/255)**2.2-(PL/255)**2.2)>.1).mean()),float((((PL/255)**2.2-(l/255)**2.2)>.1).mean()))); PL=l; P=s
D=np.array(D); L=np.array(L); Z=np.array(Z); n=len(D); T=lambda i:i/fps
def where(t):
    for k,c in cut.items():
        if c['start']<=t<c['end']:
            u=t-c['start']; b=[(abs(u-x),nm,x) for nm,q in be.get(k,{}).items() for x in (q if isinstance(q,list) else [q])]; m=min(b) if b else (9,'?',0); return f"{k} {u:6.3f}（离节拍 {m[1]}@{m[2]:.2f} 差 {u-m[2]:+.2f}）"
    return '?'
print('帧数',n,'帧率',fps,'时长 %.2f'%(n/fps)); med=np.array([np.median(D[max(0,i-6):i+7]) for i in range(n)])
print('\n== 突然跳变（比前后都大得多；硬切正常，其余要看）'); last=-9
for i in np.where((D>9)&(D>med*5+3))[0]:
    if i-last>2: print(f'  {T(i):7.3f}s 变化 {D[i]:5.1f}（周围 {med[i]:.1f}） {where(T(i))}')
    last=i
print('\n== 停住不动（≥0.35 秒几乎没有像素在动）'); i=0
while i<n:
    j=i
    while j<n and Z[j]<.0015: j+=1
    if j-i>=.35*fps: print(f'  {T(i):7.2f}–{T(j):.2f}s（{(j-i)/fps:.2f} 秒） {where(T(i))}')
    i=max(j,i+1)
print('\n== 闪烁（1 秒内大面积明暗来回 ≥3 次，光敏安全线）'); ev=[]; s0=0
for i,(u,d) in enumerate(F):
    s=1 if u>.25 else -1 if d>.25 else 0
    if s and s!=s0: ev.append((i,s)); s0=s
bad=[]
for a in range(len(ev)):
    c=[e for e in ev[a:] if e[0]-ev[a][0]<fps]
    if len(c)>=7: bad.append((ev[a][0],len(c)))
pr=-99
for i,c in bad:
    if i-pr>fps/2: print(f'  {T(i):7.2f}s 起 1 秒内 {c} 次翻转 {where(T(i))}')
    pr=i
print('\n== 近乎全黑'); i=0
while i<n:
    j=i
    while j<n and L[j]<6: j+=1
    if j-i>=3: print(f'  {T(i):7.2f}–{T(j):.2f}s {where(T(i))}')
    i=max(j,i+1)
np.savez('out/_m/qc.npz',D=D,L=L,Z=Z)
