"""把草稿片切成一页一页的审片图：python tools/pages.py 片子.mp4 输出目录 [--step .5] [--s b05]
每页 3×4 格，左上角「场名 场内秒 / 全片秒」，左下角这一刻她正在说的话。"""
import sys, json, argparse, os, cv2, glob
from PIL import Image, ImageDraw, ImageFont
P = argparse.ArgumentParser(); P.add_argument('src'); P.add_argument('out'); P.add_argument('--step', type=float, default=.5); P.add_argument('--s'); P.add_argument('--w', type=int, default=640); A = P.parse_args()
cut = json.load(open('data/cut.json')); vo = json.load(open('data/vo.json'))['lines']; v = cv2.VideoCapture(A.src); fps = v.get(5); N = int(v.get(7)); os.makedirs(A.out, exist_ok=True)
cj = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
F = ImageFont.truetype(cj, 22) if cj else ImageFont.load_default()
for sid, c in cut.items():
    if A.s and sid not in A.s.split(','): continue
    n = int((c['end'] - c['start']) / A.step); ts = [min(i * A.step + .12, c['end'] - c['start'] - 1 / fps) for i in range(n + 1)]; ims = []
    for t in ts:
        T = c['start'] + t; v.set(1, max(0, min(N - 1, int(T * fps)))); ok, f = v.read()
        if not ok: continue
        h = int(A.w * f.shape[0] / f.shape[1]); im = Image.fromarray(cv2.cvtColor(cv2.resize(f, (A.w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
        say = next((l['text'] for l in vo.values() if l['start'] <= T <= l['end']), ''); d.rectangle((0, 0, 260, 28), fill=(0, 0, 0)); d.text((5, 1), f'{sid} {t:.1f}s  全{T:.1f}', font=F, fill=(255, 235, 120))
        if say: d.rectangle((0, h - 28, 14 + 22 * len(say), h), fill=(0, 0, 0)); d.text((5, h - 27), '说：' + say, font=F, fill=(140, 230, 255))
        ims.append(im)
    for p in range(0, len(ims), 12):
        q = ims[p:p + 12]; w, h = q[0].size; S = Image.new('RGB', (w * 3, h * ((len(q) + 2) // 3))); [S.paste(im, (i % 3 * w, i // 3 * h)) for i, im in enumerate(q)]; S.save(f'{A.out}/{sid}_{p // 12 + 1:02d}.jpg', quality=84)
    print(sid, len(ims), '格')
