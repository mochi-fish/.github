"""第二版节奏：把每句台词挪到新位置、去掉加速，把 beats.js 里写死的秒数换成新的。只跑一次（从 ../v1 读原件，可重复跑）"""
import json,glob,re,os,sys
R=''; V=R+'v1/'; F=R+'film/'
# 场: (长度, [每句的 at])
S={
'b01':(6.5,[.8,3.0,5.85]),
'b02':(14.9,[3.6,6.0,9.3,10.9,13.1]),
'b03':(33.4,[1.0,3.8,6.2,9.5,14.6,16.4,21.5,23.8,29.5]),
'b04':(17.7,[3.15,4.7,6.15,11.2,14.6]),
'b05':(22.0,[5.15,9.35,18.2]),
'b06':(18.0,[3.3,9.5,12.0]),
'b07':(37.4,[6.9,8.4,15.4,17.6,19.6,28.5,31.0,32.9,35.4]),
'b08':(16.4,[2.8,4.7]),
'b09':(32.6,[.8,13.6,16.2,20.6,28.2,31.0]),
'b10':(34.4,[2.0,4.9,6.7,9.1,12.3,18.5,21.2,24.6,27.4,29.0,30.8]),
'b11':(12.0,[1.6,8.6]),
'b12':(18.2,[11.3]),
}
# 写死的节拍（挂在字上的不用动）
B={
'b01':dict(swell=.45,bub2=4.8,puff=5.25),
'b02':dict(name=1.25,stars=1.6,ask=2.0,askOut=5.0,card=5.1,poke2=6.68,weight=8.45,push1=9.97,push2=10.4,tail=10.62,see=12.7),
'b03':dict(slack=3.66,wide=5.75,grey=10.17,fall=10.32,t1=10.75,t2=11.75,t3=12.75,strike=16.45,none=16.9,tag=17.5,tagOut=20.45,ask1=20.4,ask2=22.75,call=25.2,callX=25.6,callW=26.3,blk1=28.2,blk2=28.6,beam=29.0),
'b04':dict(glass=.5,title=.85,L=3.0,R=4.55,C=5.95,palm=7.9,burst=8.75,bump=9.1,snap=9.5,paper=10.4,tag=11.2,tagOut=16.9),
'b05':dict(rice=2.8,eye=4.95,gate=6.8,slip=7.2,pose=9.25,tell=10.9,tellOut=14.5,flip=14.5,drag=15.9,ask=16.3,open=17.4,hug=18.05,lock=18.45,pile=20.1,r1=20.22,r2=20.62,r3=21.0),
'b06':dict(full=.2,ready=.45,peel=2.1,cold=2.6,auto=4.7,hole=5.0,pen=5.9,l1=6.3,l1e=7.2,l2=7.7,l2e=8.9,l3=9.65,dot=11.2,cut=11.4,push=12.6,type=16.7),
'b07':dict(warn=.3,conf=2.5,tru=4.3,off=4.75,stab=6.45,bounce=6.65,form=8.15,c1=11.0,c2=11.3,c3=11.6,hush=11.9,line=12.3,lineOut=15.1,top=15.25,fold=22.1,tag=22.6,ring=23.4,tagOut=25.8,quiz=25.95,fly=30.2,slide=35.0),
'b08':dict(title=.4,ask1=1.0,ask2=3.7,term=6.4,risk=6.4,circle=7.7,burst=8.6,bones=8.8,wave=9.05,bub=9.35,tag=9.2,tagOut=12.1,down=11.2,flat=11.24,k1=12.2,k2=13.2,k3=14.2,quote=14.35),
'b09':dict(map=2.8,clipA=2.7,name=6.0,say=6.4,out=9.0,first=10.2,band=13.0,legend=13.5,open=18.2,old=18.55,strike=19.6,neu=20.1,push=21.6,c1=21.95,c2=22.4,c3=22.85,c4=23.3,let=24.2,wide=26.3,type=26.9,**{'del':27.7},send=29.5,pat=31.5,dot=31.9),
'b10':dict(btn=.6,droop=1.0,free=3.6,face=4.7,glance=10.7,box=12.1,sheet=13.8,spit=14.8,push=19.25,day1=21.9,sheetOut=23.9),
'b11':dict(),
'b12':dict(tag=.9,type=1.5,send=2.5,p1=3.3,name=3.7,p2=5.6,pOut=9.6,push=9.7,aho=10.8),
}
def main():
    for f in sorted(glob.glob(V+'vo/scenes/*.json')):
        J=json.load(open(f,encoding='utf8')); ln,at=S[J['id']]; assert len(at)==len(J['lines']),J['id']; J['len']=ln
        for l,a in zip(J['lines'],at):
            l['at']=a; l.pop('fast',None); l.pop('speed',None); l.pop('slot',None)
        json.dump(J,open(F+'vo/scenes/'+os.path.basename(f),'w',encoding='utf8'),ensure_ascii=False,indent=1)
    v=json.load(open(V+'vo/voice.json')); v['speed']=1.0; json.dump(v,open(F+'vo/voice.json','w'),ensure_ascii=False,indent=1)
    s=open(V+'src/core/beats.js',encoding='utf8').read().split('\n')
    for i,l in enumerate(s):
        m=re.match(r"  (b\d\d): ",l)
        if not m: continue
        for k,x in B[m[1]].items():
            n=re.subn(r'(?<![\w.])'+k+r': -?[\d.]+(?=[,\s}])',f'{k}: {x}',l,count=1); assert n[1]==1,(m[1],k); l=n[0]
        s[i]=l
    open(F+'src/core/beats.js','w',encoding='utf8').write('\n'.join(s)); print('总长',round(sum(v[0] for v in S.values()),2))
main()
