"""从渲好的预览片里抽帧拼图（不用开浏览器，一两秒出图）。
python tools/strip.py 片子.mp4 输出.jpg --s b05 --t0 3 --t1 5 --n 16 [--cols 4] [--w 640]     场内秒，均匀抽 n 帧
python tools/strip.py 片子.mp4 输出.jpg --s b05 --at 1,2.5,3.1                              指定几个时刻
python tools/strip.py 片子.mp4 输出.jpg --s b05 --t0 3 --frames 24                           从 3 秒起连续 24 帧（看跳变）
不写 --s 时按全片秒。左上角标「场内秒」，左下角标当时那句台词。--crop x,y,w,h（按 1920×1080 坐标）只看局部"""
import sys,json,argparse,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
P=argparse.ArgumentParser(); P.add_argument('src'); P.add_argument('out'); [P.add_argument('--'+k) for k in ('s','at','crop')]; [P.add_argument('--'+k,type=float) for k in ('t0','t1')]; [P.add_argument('--'+k,type=int) for k in ('n','cols','w','frames')]; A=P.parse_args()
cut=json.load(open('data/cut.json')); vo=json.load(open('data/vo.json'))['lines']; c=cut[A.s] if A.s else {'start':0,'end':max(v['end'] for v in cut.values())}; v=cv2.VideoCapture(A.src); fps=v.get(5); N=int(v.get(7)); L=c['end']-c['start']
if A.at: ts=[float(x) for x in A.at.split(',')]
elif A.frames: ts=[(A.t0 or 0)+i/fps for i in range(A.frames)]
else: n=A.n or 16; a,b=A.t0 or 0,A.t1 if A.t1 is not None else L; ts=[a+(b-a)*(i+.5)/n for i in range(n)]
cols=A.cols or 4; w=A.w or 640; F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',max(13,w//34)); import glob; cj=(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)+[None])[0]; C=ImageFont.truetype(cj,max(12,w//38)) if cj else F; ims=[]
for t in ts:
    k=max(0,min(N-1,int(round((c['start']+t)*fps)))); v.set(1,k); ok,f=v.read()
    if not ok: continue
    if A.crop: x,y,ww,hh=[int(float(q)*f.shape[1]/1920) for q in A.crop.split(',')]; f=f[y:y+hh,x:x+ww]
    h=int(w*f.shape[0]/f.shape[1]); im=Image.fromarray(cv2.cvtColor(cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(im); d.text((5,3),f'{t:.3f}' if A.frames else f'{t:.2f}',font=F,fill='white',stroke_width=2,stroke_fill='black'); ims.append(im)
W,H=ims[0].size; R=(len(ims)+cols-1)//cols; S=Image.new('RGB',(W*cols,H*R)); [S.paste(im,(i%cols*W,i//cols*H)) for i,im in enumerate(ims)]; S.save(A.out,quality=90); print(A.out,S.size,len(ims),'帧')
