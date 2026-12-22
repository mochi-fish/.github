#!/usr/bin/env python3
"""每句、每个字的人声比背景高多少：先 STEMS=out/_m/st_ python tools/mix.py out/mix.wav，再 python tools/snr.py out/_m/st_ [场,场]
两个数：整个频段 / 咬字那一段（500–5000 赫兹）。低于 3 的字标出来"""
import sys,json,numpy as np,soundfile as sf,scipy.signal as ss
P=sys.argv[1]; only=sys.argv[2].split(',') if len(sys.argv)>2 else None; v,SR=sf.read(P+'voc.wav',dtype='float32'); b,_=sf.read(P+'bed.wav',dtype='float32'); v=v.mean(1); b=b.mean(1); S=ss.butter(4,[500,5000],'band',fs=SR,output='sos'); vb,bb=ss.sosfilt(S,v),ss.sosfilt(S,b); W=json.load(open('data/vo.json')); C=json.load(open('data/cut.json'))
r=lambda x,a,z:10*np.log10((x[int(a*SR):int(z*SR)]**2).mean()+1e-12)
for k in W['order']:
    L=W['lines'][k]; 
    if only and k[:3] not in only: continue
    a,z=L['start'],L['end']; bad=[]
    for w in L['words']:
        x,y=w['start'],max(w['end'],w['start']+.08); d=r(vb,x,y)-r(bb,x,y); 
        if d<3: bad.append(f"{w['c']}{d:.0f}@{x-C[k[:3]]['start']:.2f}")
    s1,s2=r(v,a,z)-r(b,a,z),r(vb,a,z)-r(bb,a,z); print(f"{k} {L['text'][:16]:<18s} {s1:5.1f} {s2:5.1f} {'  !!' if s2<6 else ''}  {' '.join(bad)}")
