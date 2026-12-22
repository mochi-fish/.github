"""把配乐画出来看：对数频谱 + 起音强度 + 拍线。python mus_view.py out.jpg 名字:BPM:首拍 …"""
import sys,numpy as np,soundfile as sf,scipy.signal as ss
from PIL import Image,ImageDraw,ImageFont
out,*L=sys.argv[1:]; W=1800; H=190; F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13); im=Image.new('RGB',(W,(H+8)*len(L)),(10,12,18)); d=ImageDraw.Draw(im); PX=W/14.
for r,a in enumerate(L):
    n,bpm,o=(a.split(':')+['0','0'])[:3]; bpm=float(bpm); o=float(o); y,sr=sf.read(n if n.endswith('.wav') else f'music/raw/{n}.mp3',dtype='float32',always_2d=True); y=y.mean(1)[:14*sr]; f,t,Z=ss.stft(y,sr,nperseg=4096,noverlap=4096-480); Mg=20*np.log10(np.abs(Z)+1e-7); fy=np.geomspace(40,15000,H); I=np.stack([np.interp(fy,f,Mg[:,i]) for i in range(Mg.shape[1])],1)[::-1]; I=np.clip((I+95)/65,0,1); xs=np.clip((np.arange(W)/PX/(480/sr)).astype(int),0,I.shape[1]-1); on=np.arange(W)/PX<len(y)/sr; I=I[:,xs]*on; c=np.stack([I**.7*255,I**1.4*230,(.25+.5*np.sin(I*3.1))*I*200],2).astype(np.uint8); y0=r*(H+8); im.paste(Image.fromarray(c),(0,y0))
    if bpm:
        k=0
        while (T:=o+k*60/bpm)<14: d.line([(T*PX,y0),(T*PX,y0+(H if k%4==0 else 10))],fill=(120,220,255) if k%4==0 else (90,140,170)); k+=1
    for s in range(0,14): d.text((s*PX+2,y0+H-15),str(s),font=F,fill=(255,255,255))
    d.text((6,y0+4),a,font=F,fill=(255,255,120))
im.save(out,quality=88)
