"""把字体裁到 GB2312 + 常用符号，页面秒开。成片定稿后可再裁到实际用字。"""
import subprocess,sys,os,concurrent.futures as cf
chars=set(chr(c) for c in range(0x20,0x7f))
for a in range(0xA1,0xF8):
    for b in range(0xA1,0xFF):
        try: chars.add(bytes([a,b]).decode('gb2312'))
        except UnicodeDecodeError: pass
chars|=set('©·•…—–‘’“”「」『』《》〈〉【】（）、。，！？：；～￥＝←→↑↓↔✓✗×÷≈≠≤≥∞★☆♪♡♥°№①②③④⑤⑥⑦⑧⑨⑩┃│─━█▌▍▎▏░▒▓■□▲△▶▷▼▽◀◁●○◆◇◎☁☂☀☾鲸鲲鳍呆萌嗯哼咦欸诶喵嘛呐哒啪咔叮咚嗖唰嘭砰哗噗嘿呃哎哟')
open('fonts/sub/chars.txt','w').write(''.join(sorted(chars)))
F=[f for f in os.listdir('fonts') if f.endswith('.ttf')]
def go(f):
    o=f'fonts/sub/{f[:-4]}.woff2'
    subprocess.run([sys.executable,'-m','fontTools.subset',f'fonts/{f}','--text-file=fonts/sub/chars.txt',f'--output-file={o}','--flavor=woff2','--layout-features=*','--no-hinting','--desubroutinize'],check=True,capture_output=True)
    return f,os.path.getsize(f'fonts/{f}')//1024,os.path.getsize(o)//1024
with cf.ProcessPoolExecutor(4) as ex:
    for r in ex.map(go,sorted(F,key=lambda f:-os.path.getsize(f'fonts/{f}'))): print(*r)
