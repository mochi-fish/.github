"""把配乐总线和节拍画在一起：python mus_line.py out.jpg [每行秒数]"""
import json,sys,numpy as np,soundfile as sf,scipy.signal as ss
from PIL import Image,ImageDraw,ImageFont
F='../film/'; SR=48000; mus=json.load(open(F+'data/music.json')); cut=json.load(open(F+'data/cut.json')); be=json.load(open(F+'data/beats.json')); vo=json.load(open(F+'data/vo.json')); END=max(c['end'] for c in cut.values()); b=np.zeros((int((END+1)*SR),2),np.float32)
for m in mus: y,_=sf.read(F+m['file'],dtype='float32'); i=int(m['at']*SR); n=min(len(y),len(b)-i); b[i:i+n]+=y[:n]
R=float(sys.argv[2]) if len(sys.argv)>2 else 22; W=1900; H=118; rows=int(np.ceil(END/R)); im=Image.new('RGB',(W,H*rows),(12,14,20)); d=ImageDraw.Draw(im); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11); fc=ImageFont.truetype(F+'assets/fonts/Sans-Bold.ttf',11) if False else f; px=W/R
fr,t,Z=ss.stft(b.mean(1),SR,nperseg=2048,noverlap=2048-480); M=20*np.log10(np.abs(Z)+1e-7); fy=np.geomspace(50,12000,70)
for r in range(rows):
    y0=r*H; xs=((r*R+np.arange(W)/px)/(480/SR)).astype(int); xs=np.clip(xs,0,M.shape[1]-1); I=np.stack([M[np.searchsorted(fr,q),xs] for q in fy],0)[::-1]; I=np.clip((I+92)/62,0,1); c=np.stack([I**.7*255,I**1.3*210,(.3-I*.2)*I*255],2).astype(np.uint8); im.paste(Image.fromarray(c),(0,y0+14))
    for k,l in vo['lines'].items():
        a,e=l['start'],l['start']+l.get('dur',.5)
        if a<(r+1)*R and e>r*R: d.rectangle([(a-r*R)*px,y0+86,(e-r*R)*px,y0+92],fill=(90,170,255))
    for s,q in be.items():
        for n,v in q.items():
            for j,x in enumerate(v if isinstance(v,list) else [v]):
                x+=cut[s]['start']-r*R
                if 0<=x<R: d.line([(x*px,y0+14),(x*px,y0+94)],fill=(90,235,150) if n not in('land','gate','snap','full','cut','hush','flat','slam') else (255,80,80)); h=hash(n)%2; d.text((x*px+2,y0+(94 if (int(x*px/40)%2) else 105)),n,font=f,fill=(190,230,205))
    d.text((3,y0),f'{r*R:.0f}s',font=f,fill=(255,255,120)); [d.text(((c['start']-r*R)*px+2,y0),k,font=f,fill=(255,170,90)) for k,c in cut.items() if r*R<=c['start']<(r+1)*R]
im.save(sys.argv[1],quality=88)
