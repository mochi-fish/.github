# 从真星图录屏里抠出：鲸鱼轮廓点、沿途的亮点、年轮半径（都换算成星图坐标）
import cv2, json, numpy as np
A=json.load(open('data/starA.cam.json'));W=json.load(open('data/starW.cam.json'))
def load(d,i): return cv2.imread(f'assets/clips/{d}/{i:04d}.jpg').astype(np.float32)
def m2s(c,x,y): z=c[2]*475.2*4/3; return 1280+(x-c[0])*z,676.5+(y-c[1])*z
def s2m(c,x,y): z=c[2]*475.2*4/3; return c[0]+(x-1280)/z,c[1]+(y-676.5)/z
# 鲸鱼
im=load('starA',84);c=A[84];mn=im.min(2);bl=cv2.GaussianBlur(mn,(0,0),1.6);bg=cv2.GaussianBlur(mn,(0,0),14);d=bl-bg
mx=cv2.dilate(d,np.ones((9,9)));ys,xs=np.where((d==mx)&(d>16));P=[]
for x,y in zip(xs,ys):
  a,b=s2m(c,x,y)
  if abs(a)<.3 and -.36<b<.36: P.append((round(float(a),4),round(float(b),4),round(float(d[y,x]),0)))
print('whale',len(P));P.sort(key=lambda p:-p[2]);
# 点
D=[]
for i in range(320,560,10):
  im=load('starA',i);c=A[i];b=cv2.GaussianBlur(im[...,0],(0,0),4);g=cv2.GaussianBlur(im[...,1],(0,0),4);m=(g>185).astype(np.uint8);n,l,st,ce=cv2.connectedComponentsWithStats(m)
  for k in range(1,n):
    if st[k][4]>60:
      a,b2=s2m(c,*ce[k]); r=(a*a+b2*b2)**.5
      if not any(abs(a-q[0])<.012 and abs(b2-q[1])<.012 for q in D): D.append((round(float(a),4),round(float(b2),4),int(st[k][4]*(9/c[2])**2),i))
D.sort(key=lambda q:q[0]**2+q[1]**2);print(len(D));[print(q,round((q[0]**2+q[1]**2)**.5,3)) for q in D]
im=load('starW',395).mean(2);c=W[395]
prof=[]
for r in np.arange(.05,1.12,.001):
  v=[]
  for a in np.linspace(195,255,60): 
    x,y=m2s(c,r*np.cos(np.radians(a)),r*np.sin(np.radians(a)));v.append(im[int(round(y)),int(round(x))])
  prof.append(np.median(v))
prof=np.array(prof);pk=[round(.05+i*.001,3) for i in range(2,len(prof)-2) if prof[i]==prof[i-2:i+3].max() and prof[i]>min(prof[max(0,i-8):i+9])+1.5];print('rings',pk)
json.dump(P,open('b09_whale.json','w'))
cv=np.zeros((700,700),np.uint8)
for x,y,v in P: cv2.circle(cv,(int(350+x*900),int(350+y*900)),2,255,-1)
cv2.imwrite('out/_t/b09_whale.png',cv)
# 新点：W 里 305 → 340 的差
d=np.abs(load('starW',345)-load('starW',300)).max(2);y,x=np.unravel_index(d.argmax(),d.shape);print('dot',s2m(W[345],x,y),d.max(),x*.75,y*.75)
