import cv2, json, numpy as np
A=json.load(open('data/starA.cam.json'))
P=[]
for i,f in ((84,1),(108,1),(140,1)):
  im=cv2.imread(f'assets/clips/starA/{i:04d}.jpg').astype(np.float32);c=A[i];z=c[2]*475.2*4/3
  mn=im.min(2);b=cv2.GaussianBlur(mn,(0,0),2);bg=cv2.GaussianBlur(mn,(0,0),16);r=cv2.GaussianBlur(im[...,2],(0,0),2);bb=cv2.GaussianBlur(im[...,0],(0,0),2)
  mx=cv2.dilate(b,np.ones((7,7)));ys,xs=np.where((b==mx)&(b>95)&(b-bg>18)&(bb-r>5)&(bb-r<75))
  for x,y in zip(xs,ys):
    a,q=c[0]+(x-1280)/z,c[1]+(y-676.5)/z
    if -.2<a<.25 and -.33<q<.32 and all((a-p[0])**2+(q-p[1])**2>.006**2 for p in P): P.append((round(float(a),4),round(float(q),4),round(float(min(1,(b[y,x]-80)/120)),2)))
# 去掉孤立点只留轮廓（近邻多的）
A2=np.array([p[:2] for p in P]);keep=[]
for p in P:
  d=np.hypot(A2[:,0]-p[0],A2[:,1]-p[1]);n=(d<.03).sum();keep.append(n)
P=[p for p,n in zip(P,keep) if n>=5]
print(len(P));json.dump(P,open('b09_whale.json','w'))
cv=np.zeros((900,700,3),np.uint8)
for x,y,v in P: cv2.circle(cv,(int(330+x*1300),int(450+y*1300)),3,(255,255*v,120),-1)
cv2.imwrite('out/_t/b09_whale.png',cv)
