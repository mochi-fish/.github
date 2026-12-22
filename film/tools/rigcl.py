"""片尾那位（橙头发）的绑定：和 rig.py 同一套格式，按她的颜色分头发；脸的位置手填（底图就是照大肥鱼站姿画的，头完全对齐）。
用法: python tools/rigcl.py   产物 assets/poses/cl_{hug,write,hide}.webp/.json、cl_{hug,hide}-hi.webp、cl_book.webp（近景里往上举的那本书，连手）"""
import os, json, numpy as np, cv2
from PIL import Image
H0 = os.path.dirname(os.path.abspath(__file__)); GEN = H0 + '/../../art/gen'; OUT = H0 + '/../assets/poses'; S = 2048; G = 64; q = 512; D = .1752
SRC = {'cl_hug': 'cl_hug_flat', 'cl_write': 'cl_write', 'cl_hide': 'cl_hide'}; FACE = dict(x=.4989, y=.4045, D=.175, ang=0., yaw=0, pitch=0)
def comps(m, mn): n, l, s, c = cv2.connectedComponentsWithStats(m.astype('uint8'), 8); return [i for i in range(1, n) if s[i, 4] >= mn], l
for name, src in SRC.items():
    im = np.array(Image.open(f'{GEN}/{src}.png').convert('RGBA')); ids, l = comps(im[..., 3] > 24, 3000); keep = cv2.dilate(np.isin(l, ids).astype('uint8'), np.ones((5, 5))) > 0; im[~keep] = 0
    if name != 'cl_write': Image.fromarray(im).save(f'{OUT}/{name}-hi.webp', quality=90, method=5, exact=True)
    p = im.astype('float32') / 255; p[..., :3] *= p[..., 3:]; p = cv2.resize(p, (S, S), interpolation=cv2.INTER_AREA); a = p[..., 3]; rgb = np.where(a[..., None] > 1e-3, p[..., :3] / np.maximum(a[..., None], 1e-3), 0); Image.fromarray((np.dstack([rgb, a]).clip(0, 1) * 255 + .5).astype('uint8')).save(f'{OUT}/{name}.webp', quality=93, method=5, exact=True)
    pr = cv2.resize(p, (q, q), interpolation=cv2.INTER_AREA); al = pr[..., 3]; op = al > .5; c = (np.where(al[..., None] > .02, pr[..., :3] / np.maximum(al[..., None], .02), 0) * 255).clip(0, 255).astype('uint8'); h, s, v = [z.astype(int) for z in cv2.split(cv2.cvtColor(c, cv2.COLOR_RGB2HSV))]
    yy, xx = np.mgrid[0:q, 0:q]; P = np.stack([(xx + .5) / q, (yy + .5) / q], -1)
    hair = op & (h >= 5) & (h <= 14) & (s > 150) & (v > 185); hair &= ~((P[..., 1] > .70) & (np.abs(P[..., 0] - .5) < .19)); ids, l = comps(hair, 150); hair = np.isin(l, ids)
    f = FACE; dn = np.array([0., 1.]); mid = np.array([f['x'], f['y']]); neck = mid + dn * D * .42; hc = mid - dn * D * .52; sd = ((P - neck) @ dn) / D; rad = np.hypot(*(P - hc).transpose(2, 0, 1)) / D
    wh = 1 - np.clip((sd + .05) / .42, 0, 1); wh = wh * wh * (3 - 2 * wh); lim = 1 - np.clip((rad - 1.5) / .35, 0, 1); wh = np.where(hair, np.maximum(wh, np.clip(1.15 - .42 * np.maximum(sd, 0), 0, 1)), wh * lim); wh = np.where(op, wh, 0)
    if name == 'cl_hide': wh[(np.abs(P[..., 0] - .5) < .075) & (P[..., 1] > .425)] = 0  # 书和手不跟着头转
    wr = np.where(hair & (sd > -.75), np.clip((rad - 1.) / 1.9, 0, 1) ** 1.15, 0)
    def grid(w, sig):
        w = w.astype('float32'); mem = op.astype('float32'); num = cv2.GaussianBlur(w, (0, 0), sig); den = cv2.GaussianBlur(mem, (0, 0), sig); g = num / np.maximum(den, 1e-3); far = cv2.GaussianBlur(w, (0, 0), 22) / np.maximum(cv2.GaussianBlur(mem, (0, 0), 22), 1e-3); g = np.where(den > .03, g, far); k = np.linspace(0, q - 1, G + 1).round().astype(int); return g[np.ix_(k, k)]
    Z = np.zeros((G + 1, G + 1)); ys, xs = np.nonzero(op); bb = [float(xs.min() / q), float(ys.min() / q), float((xs.max() + 1) / q), float((ys.max() + 1) / q)]; R = lambda m: [round(float(x), 3) for x in m.reshape(-1)]
    o = dict(name=name, face=f, dn=[0, 1], neck=neck.tolist(), hc=hc.tolist(), headD=D, aho=None, tail=None, bbox=bb, G=G, w_head=R(grid(wh, 5)), w_hair=R(grid(wr, 4)), w_tail=R(Z), w_aho=R(Z), w_earL=R(Z), w_earR=R(Z)); json.dump(o, open(f'{OUT}/{name}.json', 'w')); print(name, 'bbox', [round(b, 3) for b in bb], '头发', int(hair.sum()))
    chk = c.copy(); chk[~op] = 40; chk[hair] = (chk[hair] * .4 + np.array([0, 255, 0]) * .6).astype('uint8'); Image.fromarray(chk).save(f'{H0}/../out/rig_{name}.png')
