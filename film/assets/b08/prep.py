"""b08 私有素材：把 refuse 拆成 手臂/身体 两层，做线框版，抠出 crossed 的鳍耳（用来泛红）。用法 ../venv/bin/python assets/b08/prep.py"""
import json, numpy as np, cv2
from PIL import Image
P='assets/poses/'; O='assets/b08/'; S=2048; K=1320/(.44*S); OX,OY=.18*S,.33*S
c2p=lambda pts:np.array([[OX+x/K,OY+y/K] for x,y in pts])
def load(n): a=np.array(Image.open(P+n+'.webp').convert('RGBA')); return a[...,:3].astype('float32'),a[...,3].astype('float32')/255
def save(n,rgb,a): Image.fromarray(np.dstack([rgb.clip(0,255),(a*255).clip(0,255)]).astype('uint8')).save(O+n+'.webp',quality=93,method=5,exact=True)
def poly(pts): m=np.zeros((S,S),'uint8'); cv2.fillPoly(m,[np.round(c2p(pts)).astype('int32')],255,cv2.LINE_AA); return m.astype('float32')/255
def bez(p0,p1,p2,p3,n=30): t=np.linspace(0,1,n)[:,None]; p0,p1,p2,p3=map(np.array,(p0,p1,p2,p3)); return ((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3).tolist()
rgb,a=load('refuse'); hsv=cv2.cvtColor(rgb.astype('uint8'),cv2.COLOR_RGB2HSV).astype(int); H,s,V=hsv[...,0],hsv[...,1],hsv[...,2]
yy,xx=np.mgrid[0:S,0:S].astype('float32'); cx,cy=(xx-OX)*K,(yy-OY)*K
hairlike=(H>=84)&(H<=113)&(V>150)&(s>70)
reg=(cx>160)&(cx<600)&(cy>255)&(cy<725)&~((cy>672)&(cx<355))
arm=reg&(a>.5)&~hairlike
piv=(650,598); disc=np.hypot(cx-piv[0],cy-piv[1])<90; navy=(V<130)&(s>110); arm|=disc&navy&(a>.5)
arm=cv2.morphologyEx(arm.astype('uint8'),cv2.MORPH_OPEN,np.ones((7,7))); arm=cv2.morphologyEx(arm,cv2.MORPH_CLOSE,np.ones((9,9)))
n,l,st,_=cv2.connectedComponentsWithStats(arm); arm=(l==1+np.argmax(st[1:,4])).astype('uint8')
# 去掉边上混进来的头发色：往里缩 4px，再把干净颜色往外推
core=cv2.erode(arm,np.ones((9,9))); d,lab=cv2.distanceTransformWithLabels(1-core,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(core); lut=np.zeros((lab.max()+1,3),'float32'); lut[lab[ys,xs]]=rgb[ys,xs]; armrgb=np.where(core[...,None]>0,rgb,lut[lab])
arma=cv2.GaussianBlur(arm.astype('float32'),(0,0),1.6); arma=np.clip((arma-.32)/.5,0,1); save('arm',armrgb,arma)
# 身体：手臂后面的头发补出来
hole=cv2.dilate(((arm>0)&(cx<606)).astype('uint8'),np.ones((13,13)))>0; hole&=(cx<606); hole|=(cx>312)&(cx<470)&(cy>640)&(cy<695)
smp=lambda x,y:rgb[int(OY+y/K)-6:int(OY+y/K)+6,int(OX+x/K)-6:int(OX+x/K)+6].reshape(-1,3).mean(0)
blue=smp(230,700); teal=smp(400,800)
L=[(372,235)]+bez((345,290),(312,352),(280,470),(245,555)); bl=poly(L+[(215,620),(400,760),(640,760),(640,235)])
T=bez((452,300),(420,400),(330,560),(310,662)); R=bez((611,320),(600,430),(540,540),(473,716)); te=poly(T+[(312,735),(470,735)]+R[::-1]+[(560,300)])
br=blue[None,None]*(1-te[...,None])+teal[None,None]*te[...,None]; tex=cv2.GaussianBlur(np.random.RandomState(4).randn(S,S).astype('float32'),(0,0),3)*7; br=br+tex[...,None]
hm=cv2.GaussianBlur(hole.astype('float32'),(0,0),1.2)[...,None]; body=rgb*(1-hm)+br*hm; ba=a*(1-hm[...,0])+np.maximum(bl,te)*hm[...,0]; save('body',body,ba)
J=json.load(open(P+'refuse.json')); G=J['G']; z=[0.0]*((G+1)**2); pv=[(OX+piv[0]/K)/S,(OY+piv[1]/K)/S]; keep=J['w_tail']
JA={**J,'name':'arm','face':None,'aho':None,'tail':pv}
for k in 'head hair tail aho earL earR'.split(): JA['w_'+k]=z
JA['w_tail']=[1.0]*len(z); json.dump(JA,open(O+'arm.json','w')); JB={**J}; 
# 被补的那片头发不随旧权重乱跑：沿用原网格即可
json.dump(JB,open(O+'body.json','w')); json.dump({**JA},open(O+'wire_arm.json','w')); json.dump({**JB,'face':None},open(O+'wire_body.json','w'))
def wire(n,rgb,a):
    m=(a>.5).astype('uint8'); q=(rgb/255*7).round(); lab=cv2.pyrMeanShiftFiltering(cv2.resize(rgb.astype('uint8'),(1024,1024)),6,14); e=cv2.Canny(cv2.resize(lab,(S,S)),26,60); e=e*m
    seg=(1-(e>0).astype('uint8'))*m; dt=cv2.distanceTransform(seg,cv2.DIST_L2,5); big=cv2.distanceTransform(m,cv2.DIST_L2,5); h=np.sqrt(np.minimum(dt,120)*120)*.35+np.sqrt(np.minimum(big,300)*300)*.75; h=cv2.GaussianBlur(h,(0,0),7)
    out=np.zeros((S,S),'float32')
    for f,sp in ((yy-h*.62,46),(xx+h*.0+(xx-1022)*(-h/900),46)):
        gy,gx=np.gradient(f); gm=np.maximum(np.hypot(gx,gy),.25); u=np.abs((f/sp)%1-.5); d_=(.5-u)*sp/gm; out=np.maximum(out,np.clip(2.6-d_,0,1)*.72)
    ed=cv2.GaussianBlur(cv2.dilate(e,np.ones((3,3))).astype('float32')/255,(0,0),1.); sil=np.clip(1-np.abs(big-3)/4,0,1); ln=np.maximum(np.maximum(out,np.clip(ed*1.3,0,1)),sil)*m
    al=np.clip(ln*.95+.42*m*(1-ln),0,1); base=np.array([10,38,92],'float32'); hi=np.array([150,226,255],'float32'); C=base+(hi-base)*(ln[...,None]**.8); save(n,C,al)
wire('wire_body',body,ba); wire('wire_arm',armrgb,arma)
rgb,a=load('crossed'); C=json.load(open(P+'crossed.json')); W=lambda k:cv2.resize(np.array(C[k],'float32').reshape(G+1,G+1),(S,S)); w=np.clip(np.maximum(W('w_earL'),W('w_earR'))*5,0,1); hsv=cv2.cvtColor(rgb.astype('uint8'),cv2.COLOR_RGB2HSV).astype(int); H,s,V=hsv[...,0],hsv[...,1],hsv[...,2]
nv=((H>=108)&(H<=124)&(V<150)|(V>170)&(s<90)&(H>100)&(H<122))&(yy>.2*S)&(yy<.45*S)&(np.abs(xx-S/2)>.15*S); nv=cv2.GaussianBlur(cv2.morphologyEx(nv.astype('uint8'),cv2.MORPH_OPEN,np.ones((9,9))).astype('float32'),(0,0),2); fall=np.clip((np.abs(xx/S-.5)-.15)/.07,0,1); save('ears',rgb,a*nv*fall*(yy>.27*S)); json.dump({**C,'face':None},open(O+'ears.json','w'))
def show(n):
    im=Image.open(O+n+'.webp'); bg=Image.new('RGBA',im.size,(70,20,60,255)); bg.alpha_composite(im); return bg.convert('RGB').resize((640,640))
sh=Image.new('RGB',(1920,1280))
for i,n in enumerate(['body','arm','ears','wire_body','wire_arm']): sh.paste(show(n),(i%3*640,i//3*640))
sh.save('out/_t/b08_prep.jpg',quality=92); im=Image.open(O+'body.webp'); bg=Image.new('RGBA',im.size,(70,20,60,255)); bg.alpha_composite(im); bg.crop((368,675,1270,1474)).convert('RGB').resize((640,567)).save('out/_t/b08_prep2.jpg')
