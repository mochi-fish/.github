"""替我听声音：python listen.py 文件… → 每条的前几个声音类别 + 起音时刻、尾长、响度"""
import sys, subprocess, numpy as np, zipfile, warnings; warnings.filterwarnings('ignore')
from ai_edge_litert.interpreter import Interpreter
M='/tmp/claude-0/s/289075798705/scratchpad/models/yamnet.tflite'
LAB=zipfile.ZipFile(M).read('yamnet_label_list.txt').decode().splitlines(); I=Interpreter(M); I.allocate_tensors(); IN=I.get_input_details()[0]; OUT=I.get_output_details()[0]; n=IN['shape'][-1]
def load(f,sr): r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout; return np.frombuffer(r,np.float32).copy()
def tags(f,k=4,per=False):
    y=load(f,16000); y=y/(np.abs(y).max()+1e-6)*.9
    if len(y)<n: y=np.pad(y,(0,n-len(y)))
    P=[]
    for i in range(0,len(y)-n+1,n//2): I.set_tensor(IN['index'],y[i:i+n].reshape(IN['shape']).astype(np.float32)); I.invoke(); P.append(I.get_tensor(OUT['index'])[0].copy())
    P=np.array(P); m=P.max(0) if not per else P.mean(0); o=np.argsort(-m)[:k]; return [(LAB[j],float(m[j])) for j in o],P
def shape(f):
    y=load(f,44100); h=441; r=np.sqrt(np.convolve(y**2,np.ones(h)/h,'same'))[::h//2]; pk=r.max(); on=np.argmax(r>pk*.15)*h/2/44100; pt=r.argmax()*h/2/44100; e=len(r)-np.argmax(r[::-1]>pk*.03); return len(y)/44100,on,pt,e*h/2/44100,20*np.log10(np.abs(y).max()+1e-9),20*np.log10(pk+1e-9)
if __name__=='__main__':
    for f in sys.argv[1:]:
        t,_=tags(f); d,on,pt,e,pk,rm=shape(f); print(f"{f.split('/')[-1][:-4]:12s} {d:4.1f}s 起{on:4.2f} 峰{pt:4.2f} 收{e:4.2f} 峰值{pk:5.1f}dB | "+'  '.join(f'{a} {b:.2f}' for a,b in t))
