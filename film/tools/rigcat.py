"""猫的绑定：没有五官动画，只要头、尾巴、耳朵能动。区域用 [x0,y0,x1,y1]（方图里的比例）手工给。"""
import json, numpy as np, cv2, os
from PIL import Image
R=os.path.join(os.path.dirname(__file__),'..'); S=2048; G=64; q=512
C={ # 名: (头颈线 y, 过渡, 头中心, 尾巴框, 尾根, 左耳框, 右耳框, 头框)
'catsit':('sit_a',.60,.12,[.5,.42],[.735,.68,.90,.86],[.755,.80],[.26,.16,.41,.30],[.60,.16,.75,.30],None),
'catwalk':('walk',None,.10,[.71,.55],[.05,.37,.225,.66],[.2,.62],[.51,.36,.62,.52],[.76,.36,.87,.52],[.47,.36,.94,.76]),
'catflop':('flop',None,.10,[.22,.70],[.76,.74,.93,.87],[.78,.77],[.09,.58,.19,.68],[.09,.76,.19,.86],[.08,.55,.36,.90]),
}
for n,(src,ny,nf,hc,tb,tr,el,er,hb) in C.items():
    im=Image.open(f'{R}/../art/gen/cat/{src}.png').convert('RGBA'); w,h=im.size; sq=Image.new('RGBA',(w,w),(0,0,0,0)); sq.paste(im,(0,w-h)); a=np.array(sq); m=a[...,3]>24; k,l,st,_=cv2.connectedComponentsWithStats(m.astype('uint8'),8); keep=np.isin(l,[i for i in range(1,k) if st[i,4]>2500]); a[~cv2.dilate(keep.astype('uint8'),np.ones((5,5))).astype(bool)]=0
    p=a.astype('float32')/255; p[...,:3]*=p[...,3:]; p=cv2.resize(p,(S,S),interpolation=cv2.INTER_AREA); al=p[...,3]; rgb=np.where(al[...,None]>1e-3,p[...,:3]/np.maximum(al[...,None],1e-3),0); Image.fromarray((np.dstack([rgb,al]).clip(0,1)*255+.5).astype('uint8')).save(f'{R}/assets/poses/{n}.webp',quality=93,method=5,exact=True)
    op=cv2.resize(al,(q,q),interpolation=cv2.INTER_AREA)>.5; yy,xx=np.mgrid[0:q,0:q]; X,Y=(xx+.5)/q,(yy+.5)/q
    def box(b,f=.03): x0,y0,x1,y1=b; r=lambda v,a,c: np.clip((v-a)/f+.5,0,1)*np.clip((c-v)/f+.5,0,1); return r(X,x0,x1)*r(Y,y0,y1)
    if hb: head=box(hb,nf)
    else: s=np.clip((ny+nf/2-Y)/nf,0,1); head=s*s*(3-2*s)
    d=np.hypot(X-tr[0],Y-tr[1]); tm=box(tb,.02)*op; tail=tm*np.clip(d/(d[tm>.5].max()),0,1)
    def ear(b,left): x0,y0,x1,y1=b; return box(b,.02)*op*np.clip((y1-Y)/(y1-y0),0,1) if n!='catflop' else box(b,.02)*op*np.clip((x1-X)/(x1-x0),0,1)
    def grid(w,sig=4): mem=op.astype('float32'); num=cv2.GaussianBlur((w*op).astype('float32'),(0,0),sig); den=cv2.GaussianBlur(mem,(0,0),sig); f=num/np.maximum(den,1e-3); far=cv2.GaussianBlur((w*op).astype('float32'),(0,0),22)/np.maximum(cv2.GaussianBlur(mem,(0,0),22),1e-3); f=np.where(den>.03,f,far); g=np.linspace(0,q-1,G+1).round().astype(int); return [round(float(v),3) for v in f[np.ix_(g,g)].ravel()]
    ys,xs=np.nonzero(op); Z=[0]*((G+1)**2); J=dict(name=n,face=None,dn=[0,1],neck=[hc[0],hc[1]+.12],hc=hc,headD=.2,aho=None,tail=tr,bbox=[float(xs.min()/q),float(ys.min()/q),float((xs.max()+1)/q),float((ys.max()+1)/q)],G=G,w_head=grid(head),w_hair=Z,w_tail=grid(tail,3),w_aho=Z,w_earL=grid(ear(el,1),3),w_earR=grid(ear(er,0),3)); json.dump(J,open(f'{R}/assets/poses/{n}.json','w'),separators=(',',':')); print(n,J['bbox'])
    v=(p[...,:3]*255+(1-al[...,None])*np.array([120,170,220])).clip(0,255).astype('uint8'); v=cv2.resize(v,(q,q),interpolation=cv2.INTER_AREA); 
    for w,c in ((head*op,(60,200,120)),(tail,(255,30,60)),(ear(el,1),(255,230,0)),(ear(er,0),(255,0,255))): v=(v*(1-.55*w[...,None])+np.array(c)*.55*w[...,None]).astype('uint8')
    Image.fromarray(v).save(f'{R}/out/_t/{n}.jpg')

# 眨眼用的眼睛位置 [x,y,宽,高]，皮色取自眼睛正上方
E={'catsit':[[.396,.409,.088,.052],[.604,.409,.088,.052]],'catwalk':[[.6585,.607,.062,.04],[.7985,.607,.062,.04]],'hold':[[.4575,.5335,.034,.022],[.5435,.5335,.034,.022]]}
for n,e in E.items():
    f=f'{R}/assets/poses/{n}.json'; J=json.load(open(f)); im=np.array(Image.open(f'{R}/assets/poses/{n}.webp').convert('RGB')); x,y,w,h=e[0]; c=np.median(im[int((y-h*1.05)*S)-6:int((y-h*1.05)*S)+6,int(x*S)-10:int(x*S)+10].reshape(-1,3),0).astype(int); J['eyes']=e; J['eyeSkin']='#%02x%02x%02x'%tuple(c); 
    if n=='hold': J['eyeW']=0
    json.dump(J,open(f,'w'),separators=(',',':')); print(n,J['eyeSkin'])
