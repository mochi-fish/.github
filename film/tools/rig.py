"""姿势自动绑定：清透明噪点 → 按颜色分出头发/尾巴/呆毛/鳍耳 → 由腮红定脸的位置与倾角 → 导出 2048 贴图 + 网格权重。
用法: rig.py [姿势名 ...]   （缺省全部）  产物: assets/poses/<名>.webp / .json，另出 out/rig_<名>.jpg 供肉眼检查"""
import sys,os,json,math,concurrent.futures as cf
import numpy as np, cv2
from PIL import Image
GEN=os.path.join(os.path.dirname(__file__),'../../art/gen'); OUT=os.path.join(os.path.dirname(__file__),'../assets/poses'); S=2048; G=64
# 名字: (源文件, 覆盖项)。yaw 是脸朝向(-1 左…1 右)，只影响五官透视
POSES={
 'idle':('idle_blank',{}),'refuse':('refuse_blank',{}),'back':('back_sit',{'noface':1,'belly':[[.585,.855,.76,.91]]}),
 'walk':('walk_lantern',{'yaw':.18}),'write':('write',{'yaw':.12,'pitch':.12}),'fold':('fold',{'pitch':.1,'excl':[[.5,.8,.75,1],[.44,.57,.6,.7]]}),'leap':('leap',{'yaw':.25}),
 'swimdown':('swim_down',{'pitch':.1}),'swim':('swim_side',{'yaw':-.2}),'dance':('dance',{}),'crossed':('arms_crossed',{}),'point':('point',{'yaw':-.08}),
 'sign':('sign',{}),'reach':('reach_up',{'yaw':.3,'pitch':-.15}),'sleep':('sleep',{'yaw':0}),'tailswing':('tail_swing',{'yaw':-.12}),
 'mochi':('hug_mochi',{'excl':[[.7,.5,.9,.78]]}),'tv':('sit_tv',{'yaw':.1,'excl':[[.76,.6,1,.9]]}),'crouch':('crouch',{'yaw':.45,'pitch':.1,'troot':[.24,.66]}),
 'hold':('cat/hold',{}),
 'shout':('shout',{'pitch':.06}),'diary':('diary_lt',{'yaw':-.06,'excl':[[.44,.485,.62,.71]]}),'scrawl':('scrawl',{'yaw':-.10,'excl':[[.15,.33,.30,.505]]}),'tug':('tug',{'yaw':-.10}),
}
def near(rgb,c,d): return (np.abs(rgb.astype(int)-np.array(c)).max(-1)<=d)
def comps(m,mn=40):
    n,l,s,c=cv2.connectedComponentsWithStats(m.astype('uint8'),8); return [(i,s[i],c[i]) for i in range(1,n) if s[i,4]>=mn],l
def rig(name):
    src,ov=POSES[name]; im=np.array(Image.open(f'{GEN}/{src}.png').convert('RGBA'))
    m=(im[...,3]>24); cs,l=comps(m,3000); keep=np.isin(l,[c[0] for c in cs]); keep=cv2.dilate(keep.astype('uint8'),np.ones((5,5)))>0; im[~keep]=0
    p=im.astype('float32')/255; p[...,:3]*=p[...,3:]; p=cv2.resize(p,(S,S),interpolation=cv2.INTER_AREA); a=p[...,3]; rgb=np.where(a[...,None]>1e-3,p[...,:3]/np.maximum(a[...,None],1e-3),0); 
    if '--json' not in sys.argv: Image.fromarray((np.dstack([rgb,a]).clip(0,1)*255+.5).astype('uint8')).save(f'{OUT}/{name}.webp',quality=93,method=5,exact=True)
    # 低分辨率上做分割
    q=512; k=q/S; pr=cv2.resize(p,(q,q),interpolation=cv2.INTER_AREA); al=pr[...,3]; c=(np.where(al[...,None]>.02,pr[...,:3]/np.maximum(al[...,None],.02),0)*255).clip(0,255).astype('uint8'); op=al>.5
    hsv=cv2.cvtColor(c,cv2.COLOR_RGB2HSV).astype(int); Hh,Ss,Vv=hsv[...,0],hsv[...,1],hsv[...,2]
    hair=op&(Hh>=102)&(Hh<=112)&(Ss>120)&(Vv>165); teal=op&(Hh>=88)&(Hh<=99)&(Ss>70)&(Vv>170)&(Ss<185); navy=op&(Hh>=106)&(Hh<=120)&(Ss>110)&(Vv<=150)
    hair|=teal
    for x0,y0,x1,y1 in ov.get('excl',[]): hair[int(y0*q):int(y1*q),int(x0*q):int(x1*q)]=False; teal[int(y0*q):int(y1*q),int(x0*q):int(x1*q)]=False
    blush=op&((Hh>=172)|(Hh<=3))&(Ss>55)&(Ss<125)&(Vv>205)&(Vv<248)
    bs,_=comps(blush,30); bs=[b for b in bs if b[1][2]/max(1,b[1][3])>.7 or b[1][4]>110]
    face=None
    if not ov.get('noface'):
        best=None
        for i in range(len(bs)):
            for j in range(i+1,len(bs)):
                A,B=bs[i],bs[j]
                if A[2][0]>B[2][0]: A,B=B,A
                d=np.hypot(*(B[2]-A[2])); ar=min(A[1][4],B[1][4])/max(A[1][4],B[1][4]); ang=math.degrees(math.atan2(B[2][1]-A[2][1],B[2][0]-A[2][0]))
                if not 30<d<130 or ar<.3 or abs(ang)>50: continue
                sc=A[1][4]+B[1][4]-abs(ang)*.6
                if best is None or sc>best[0]: best=(sc,A[2],B[2],ang)
        if best is None: raise RuntimeError(f'{name}: 没找到一对腮红 {[(b[1].tolist(),b[2].tolist()) for b in bs]}')
        _,A,B,ang=best; mid=(A+B)/2/q; D=float(np.hypot(*(B-A))/q)
        if 'D' in ov: D=ov['D']
        face=dict(x=float(mid[0]),y=float(mid[1]),D=D,ang=ang,yaw=ov.get('yaw',0),pitch=ov.get('pitch',0))
    if face: dn=np.array([-math.sin(math.radians(face['ang'])),math.cos(math.radians(face['ang']))]); D=.1752; mid=np.array([face['x'],face['y']])   # 头的大小各姿势基本一致
    else: dn=np.array([0,1.]); D=.1752; mid=np.array(ov.get('mid',[.49,.52]))
    neck=mid+dn*D*.42; hc=mid-dn*D*.52
    yy,xx=np.mgrid[0:q,0:q]; P=np.stack([(xx+.5)/q,(yy+.5)/q],-1)
    # 呆毛：头顶上方、与头发不相连的蓝色小块
    cs,l=comps(hair&~teal,25); up=[(np.dot(np.array(c[2])/q-hc,-dn),c) for c in cs if c[1][4]<2600]; up=[u for u in up if u[0]>.95*D]
    aho=np.zeros((q,q)); root=None
    if up:
        up=[z for z in up if z[1][1][4]>90] or up; u=min(up,key=lambda z:z[1][1][4]/(z[1][1][2]*z[1][1][3])); mk=l==u[1][0]; ys,xs=np.nonzero(mk); pts=np.stack([(xs+.5)/q,(ys+.5)/q],-1); r=pts[np.argmin(pts@(-dn))]; root=r; dist=np.hypot(*(P-r).transpose(2,0,1)); mx=dist[mk].max(); aho=np.where(mk,(dist/mx).clip(0,1),0)
    # 尾巴：比裙子亮一档的藏青，且离头远
    lum=c.astype(int).sum(-1); tl=op&(Hh>=105)&(Hh<=117)&(Ss>120)&(Vv>112)&(Vv<=150)&(lum<275)&(lum>200); pale=op&(Hh>=103)&(Hh<=118)&(Ss>50)&(Ss<=120)&(Vv>170)&(Vv<232)
    tl=cv2.morphologyEx(tl.astype('uint8'),cv2.MORPH_OPEN,np.ones((3,3)))>0
    cs,l=comps(tl,250); cs=[c for c in cs if np.hypot(*(np.array(c[2])/q-hc))>1.25*D]
    tail=np.zeros((q,q)); troot=None
    if cs:
        big=max(cs,key=lambda z:z[1][4]); mk=l==big[0]; near2=cv2.dilate(mk.astype('uint8'),np.ones((9,9)))>0; mk=mk|(pale&near2); ys,xs=np.nonzero(mk); pts=np.stack([(xs+.5)/q,(ys+.5)/q],-1)
        body=mid+dn*D*1.45; troot=np.array(ov['troot']) if 'troot' in ov else pts[np.argmin(np.hypot(*(pts-body).T))]; dist=np.hypot(*(P-troot).transpose(2,0,1)); mx=dist[mk].max(); tail=np.where(mk,(dist/mx).clip(0,1),0)
    # 头：脖子以上整块跟着转；飘在外面的头发越靠发梢越松
    s=((P-neck)@dn)/D; rad=np.hypot(*(P-hc).transpose(2,0,1))/D
    wh=1-np.clip((s+.05)/.42,0,1); wh=wh*wh*(3-2*wh); lim=1-np.clip((rad-1.5)/.35,0,1); wh=np.where(hair|(aho>0),np.maximum(wh,np.clip(1.15-.42*np.maximum(s,0),0,1)),wh*lim); wh=np.where(op,wh,0)
    qh=np.clip((rad-1.0)/1.9,0,1); wr=np.where(hair&(aho==0)&(s>-.75),qh**1.15,0)
    # 鳍耳：头两侧的藏青/浅蓝小块
    earm=(navy|pale)&(rad>.72)&(rad<1.62)&(np.abs(s+.85)<.55); fx=((P-hc)@np.array([dn[1],-dn[0]]))/D
    eL=np.where(earm&(fx<-.6),np.clip((-fx-.75)/.75,0,1),0); eR=np.where(earm&(fx>.6),np.clip((fx-.75)/.75,0,1),0)
    def grid(w,member,sig=5):
        w=w.astype('float32'); mem=op.astype('float32'); num=cv2.GaussianBlur(w,(0,0),sig); den=cv2.GaussianBlur(mem,(0,0),sig); f=num/np.maximum(den,1e-3)
        far=cv2.GaussianBlur(w,(0,0),22)/np.maximum(cv2.GaussianBlur(mem,(0,0),22),1e-3); f=np.where(den>.03,f,far); g=np.linspace(0,q-1,G+1).round().astype(int); return f[np.ix_(g,g)]
    def own(mask,root,c=3.,far=70.):
        """整片按到根部的距离给权重；离这块近=跟着走，离身体别的地方近=不动"""
        if root is None or not mask.any(): return np.zeros((G+1,G+1))
        m=cv2.dilate(mask.astype('uint8'),np.ones((7,7)))>0; m=mask|(m&op); body=op&~m; dT=cv2.distanceTransform((~m).astype('uint8'),cv2.DIST_L2,5); dB=cv2.distanceTransform((~body).astype('uint8'),cv2.DIST_L2,5)
        d=np.hypot(*(P-root).transpose(2,0,1)); w=(d/d[mask].max()).clip(0,1)*np.clip((dB-dT+c)/(2*c),0,1)*(1-np.clip((dT-far)/30,0,1)); w=cv2.GaussianBlur(w.astype('float32'),(0,0),1.6); g=np.linspace(0,q-1,G+1).round().astype(int); return w[np.ix_(g,g)]
    gs={'head':grid(wh,op),'hair':grid(wr,hair,4),'tail':grid(tail,tail>0,4),'aho':own(aho>0,root),'earL':grid(eL,earm,3),'earR':grid(eR,earm,3)}
    # 尾巴单独一层：画的时候先画尾巴再画身子，大角度也不会扯到头发和裙边；尾巴绕到身前的姿势不拆
    # 归谁图 1024：红=这块是尾巴  绿=尾巴往裙子底下多伸的一截（平时看不见，甩开时补缝）  蓝=那一截是鱼肚的浅色
    tailmx=None
    if troot is not None and name not in ('crouch','fold','sleep','tv'):
        Q=1024; p2=cv2.resize(p,(Q,Q),interpolation=cv2.INTER_AREA); a2=p2[...,3]; c2=np.where(a2[...,None]>.02,p2[...,:3]/np.maximum(a2[...,None],.02),0)*255; op2=a2>.35
        PAL=np.array([[48,73,129],[150,173,210],[32,54,102],[241,241,250],[189,197,225],[72,121,199],[108,204,226],[255,226,214],[25,37,78],[244,180,170]],'float32'); cl=np.stack([((c2-z)**2).sum(-1) for z in PAL]).argmin(0); K=lambda n:np.ones((n,n)); mo=lambda m,op_,n:cv2.morphologyEx(m.astype('uint8'),op_,K(n))>0; dl=lambda m,n:cv2.dilate(m.astype('uint8'),K(n))>0
        seed=cv2.resize((tail>0).astype('uint8'),(Q,Q),interpolation=cv2.INTER_NEAREST)>0; nav=mo(op2&(cl==0),cv2.MORPH_OPEN,5); cs,l=comps(nav,60); nav=np.isin(l,[z[0] for z in cs if (seed&(l==z[0])).sum()>.3*z[1][4]])
        bel=op2&(cl==1); [bel.__setitem__((slice(int(b[1]*Q),int(b[3]*Q)),slice(int(b[0]*Q),int(b[2]*Q))),(op2&(np.isin(cl,(1,4))))[int(b[1]*Q):int(b[3]*Q),int(b[0]*Q):int(b[2]*Q)]) for b in ov.get('belly',[])]; bel=mo(bel,cv2.MORPH_OPEN,3); cs,l=comps(bel,40); near=dl(nav,9); bel=np.isin(l,[z[0] for z in cs if (near&(l==z[0])).any()]); ts=mo(nav|bel,cv2.MORPH_CLOSE,7)&op2; bd=mo(op2&~ts,cv2.MORPH_OPEN,5)
        DT=lambda m:cv2.distanceTransform((~m).astype('uint8'),cv2.DIST_L2,5); dT,dB=DT(ts),DT(bd); M=np.clip((dB-dT)/3.+.5,0,1)
        yy2,xx2=np.mgrid[0:Q,0:Q]; P2=np.stack([(xx2+.5)/Q,(yy2+.5)/Q],-1); dr=np.hypot(*(P2-troot).transpose(2,0,1)); tailmx=float(dr[ts].max()); inn=cv2.distanceTransform(op2.astype('uint8'),cv2.DIST_L2,5); skirt=bd&np.isin(cl,(2,3,4,8)); ext=skirt&(dT<42)&(inn>12)&(dr<tailmx*.42); cs,l=comps(ext,30); touch=dl(ts,9)&(dr<tailmx*.5); ext=np.isin(l,[z[0] for z in cs if (touch&(l==z[0])).sum()>12]); ext|=ts&dl(skirt,7)&(inn>3); ext=np.clip(cv2.GaussianBlur(ext.astype('float32'),(0,0),1.),0,1)
        ispale=DT(bel)<DT(nav); Image.fromarray((np.dstack([M,ext,ispale])*255+.5).astype('uint8')).save(f'{OUT}/{name}.tail.webp',lossless=True)
    ys,xs=np.nonzero(op); bbox=[float(xs.min()/q),float(ys.min()/q),float((xs.max()+1)/q),float((ys.max()+1)/q)]
    J=dict(name=name,face=face,dn=dn.tolist(),neck=neck.tolist(),hc=hc.tolist(),headD=D,aho=None if root is None else root.tolist(),tail=None if troot is None else troot.tolist(),bbox=bbox,G=G,tailmx=tailmx,**{'w_'+k:[round(float(v),3) for v in g.ravel()] for k,g in gs.items()})
    json.dump(J,open(f'{OUT}/{name}.json','w'),separators=(',',':'))
    # 检查图
    v=(pr[...,:3]*255+(1-al[...,None])*np.array([226,234,243])).clip(0,255).astype('uint8').copy()
    for w,col in ((aho,(255,120,0)),(tail,(255,40,60)),(wr,(40,220,120)),(eL,(255,220,0)),(eR,(255,220,0))): v=(v*(1-.6*(w>0)[...,None]*np.maximum(w,.25)[...,None])+np.array(col)*.6*(w>0)[...,None]*np.maximum(w,.25)[...,None]).astype('uint8')
    v=v.copy()
    for pt,col in ((neck,(255,0,0)),(hc,(0,0,0)),(root,(255,0,255)),(troot,(255,0,255))):
        if pt is not None: cv2.circle(v,(int(pt[0]*q),int(pt[1]*q)),4,col,-1)
    if face:
        f=np.array([face['x'],face['y']]); ax=np.array([dn[1],-dn[0]]); 
        for sg in (-1,1): cv2.circle(v,tuple(((f+ax*sg*face['D']/2)*q).astype(int).tolist()),3,(0,0,255),-1)
    cv2.putText(v,name,(6,16),0,.5,(180,40,20),1); return name,face,v
def hi(name):
    src,_=POSES[name]; im=np.array(Image.open(f'{GEN}/{src}.png').convert('RGBA')); m=(im[...,3]>24); cs,l=comps(m,3000); keep=np.isin(l,[c[0] for c in cs]); keep=cv2.dilate(keep.astype('uint8'),np.ones((5,5)))>0; im[~keep]=0
    Image.fromarray(im).save(f'{OUT}/{name}-hi.webp',quality=90,method=5,exact=True); print(name,'-hi',im.shape)
if __name__=='__main__' and '--hi' in sys.argv:
    [hi(n) for n in sys.argv[2:]]; sys.exit()
if __name__=='__main__':
    names=[a for a in sys.argv[1:] if a[0]!='-'] or list(POSES); os.makedirs(OUT,exist_ok=True); tiles=[]
    with cf.ProcessPoolExecutor(4) as ex:
        fs=[ex.submit(rig,n) for n in names]
        for n,f in zip(names,fs):
            try: nm,face,v=f.result(); tiles.append(v); print(nm,'脸',{k:round(x,3) for k,x in face.items()} if face else '无')
            except Exception as e: print('ERR',n,repr(e)[:300])
    cols=5; rows=(len(tiles)+cols-1)//cols; W=np.full((rows*512,cols*512,3),255,'uint8')
    for i,t in enumerate(tiles): W[(i//cols)*512:(i//cols+1)*512,(i%cols)*512:(i%cols+1)*512]=t
    Image.fromarray(W).save('out/rig.jpg',quality=86)
