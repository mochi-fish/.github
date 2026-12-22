"""三条总线的响度曲线叠在一起看：人声蓝、音效橙、配乐绿；底下是节拍。python mix_view.py out.jpg [t0 t1]"""
import json,sys,os,subprocess,numpy as np
os.chdir('../film'); src=open('tools/mix.py').read(); src=src[:src.index('mix=fxb+voc+mb')]; sys.argv=[sys.argv[0],'x']+sys.argv[1:]; exec(src)
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11); a=float(sys.argv[3]) if len(sys.argv)>3 else 0; e=float(sys.argv[4]) if len(sys.argv)>4 else END; R=22; W=1900; H=150; rows=int(np.ceil((e-a)/R)); im=Image.new('RGB',(W,H*rows),(14,16,22)); d=ImageDraw.Draw(im); px=W/R
h=int(.03*SR); lv=lambda b: np.array([20*np.log10(np.sqrt((b[i:i+h]**2).mean())+1e-7) for i in range(0,len(b)-h,h)]); C=[(voc,(90,170,255)),(fxb,(255,150,70)),(mb,(110,230,140))]; cut=json.load(open('data/cut.json')); be=json.load(open('data/beats.json')); y=lambda v,y0:y0+12+(np.clip(-v,2,58)-2)/56*(H-40)
for b,c in C:
    v=lv(b)
    for r in range(rows):
        p=[((i*h/SR-a-r*R)*px,y(q,r*H)) for i,q in enumerate(v) if a+r*R-.1<=i*h/SR<=a+(r+1)*R+.1]
        if len(p)>1: d.line(p,fill=c,width=2)
for r in range(rows):
    y0=r*H; d.line([(0,y0),(W,y0)],fill=(60,60,70)); d.text((3,y0+1),f'{a+r*R:.0f}s',font=f,fill=(255,255,120))
    for s,q in be.items():
        for n,v in q.items():
            for x in (v if isinstance(v,list) else [v]):
                x+=cut[s]['start']-a-r*R
                if 0<=x<R: d.line([(x*px,y0+H-26),(x*px,y0+H-20)],fill=(200,200,210)); d.text((x*px,y0+H-(12 if int(x*px/36)%2 else 22)),n,font=f,fill=(170,180,190))
im.save(sys.argv[2],quality=88)
