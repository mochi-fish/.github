import sys
from PIL import Image,ImageDraw
import numpy as np, cv2
def clean(k,size):
    im=np.array(Image.open(f'gen/{k}.png').convert('RGBA')); a=im[...,3]; m=(a>24).astype('uint8')
    n,l,s,_=cv2.connectedComponentsWithStats(m,8); lut=np.zeros(n,'uint8')
    for i in range(1,n):
        if s[i,4]>3000: lut[i]=1
    keep=cv2.dilate(lut[l],np.ones((5,5)))>0; im[~keep]=0
    p=im.astype('float32'); p[...,:3]*=p[...,3:]/255; p=cv2.resize(p,(size,size),interpolation=cv2.INTER_AREA); return p
def sheet(ks,out,cell=560,cols=4,bg=(226,234,243)):
    rows=(len(ks)+cols-1)//cols; W=np.zeros((rows*cell,cols*cell,3),'float32')+np.array(bg,'float32')
    for i,k in enumerate(ks):
        p=clean(k,cell); y,x=(i//cols)*cell,(i%cols)*cell; W[y:y+cell,x:x+cell]=W[y:y+cell,x:x+cell]*(1-p[...,3:]/255)+p[...,:3]
    I=Image.fromarray(W.clip(0,255).astype('uint8')); d=ImageDraw.Draw(I)
    for i,k in enumerate(ks): d.text(((i%cols)*cell+8,(i//cols)*cell+6),k,fill=(200,60,20))
    I.save(out,quality=88)
if __name__=='__main__': sheet(sys.argv[2:],sys.argv[1])
