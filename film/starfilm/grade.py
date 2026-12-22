"""星图素材调色：提亮、点加光晕、抹掉页面左下角的小字。python grade.py b09a starA"""
import cv2,sys,glob,os,numpy as np
from concurrent.futures import ProcessPoolExecutor
src,dst=sys.argv[1:3]; O=f'../film/assets/clips/{dst}'; os.makedirs(O,exist_ok=True); F=sorted(glob.glob(f'clips/{src}-seq/*.jpg'))
def go(a):
    i,f=a; im=cv2.imread(f).astype(np.float32)/255; h,w=im.shape[:2]; k=w/1920
    x0,x1,y0,y1=int(20*k),int(300*k),int(1040*k),int(1072*k); im[y0:y1,x0:x1]=cv2.GaussianBlur(im[max(0,y0-int(40*k)):y0-int(40*k)+(y1-y0),x0:x1],(0,0),6)
    lum=im.max(2,keepdims=True); hi=np.clip((lum-.16)/.5,0,1)*im; small=cv2.resize(hi,(w//4,h//4),interpolation=cv2.INTER_AREA); g1=cv2.GaussianBlur(small,(0,0),3*k); g2=cv2.GaussianBlur(small,(0,0),14*k); gl=cv2.resize(g1*1.5+g2*1.9,(w,h),interpolation=cv2.INTER_LINEAR)
    y=np.clip(im,0,1)**.72*1.16; y=1-(1-np.clip(y,0,1))*(1-np.clip(gl,0,1)); y=y*np.array([1.05,1.0,.95],np.float32); cv2.imwrite(f'{O}/{i:04d}.jpg',(np.clip(y,0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,90]); return i
with ProcessPoolExecutor(2) as ex: n=len(list(ex.map(go,enumerate(F),chunksize=16)))
print(dst,n)
