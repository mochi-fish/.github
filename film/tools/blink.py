"""找一闪而过的坏帧：一块原本静止的地方，颜色先跳过头、六帧之内又往回走（渐变从错的起点开始、图层漏显示一帧，都长这样）。
python tools/blink.py 片子.mp4        或        python tools/blink.py --seg out/_seg/x        （渲到一半也能扫）
每行：场号:场内秒 (1920×1080 坐标) 块数 跳幅 周围在动的比例。硬切和快动作也会报，「周围在动」小、又不是切镜头的才可疑，要自己看图确认。"""
import sys, json, glob, os, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor as P
cv2.setNumThreads(1); A = sys.argv[1:]; cut = json.load(open('data/cut.json'))
def scan(q):
    f, n0 = q; v = cv2.VideoCapture(f); X = []; R = []
    while True:
        ok, im = v.read()
        if not ok: break
        X.append(cv2.resize(cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA), (48, 27), interpolation=cv2.INTER_AREA))
    X = np.array(X, np.float32)
    for t in range(3, len(X) - 7):
        a, m, b = X[t - 1], X[t], X[t + 6]; jump = np.abs(m - a).max(2); back = np.abs(b - m).max(2); net = np.abs(b - a).max(2); calm = np.abs(X[t - 1] - X[t - 3]).max(2) < 5
        over = (jump > 40) & (back > 25) & (np.sign((m - a).mean(2)) != np.sign((b - m).mean(2))) & calm & (jump > net + 12); k = int(over.sum())
        if k >= 4: y, x = np.where(over); R.append((k, (n0 + t) / 60, int(x.mean()), int(y.mean()), float((jump * over).max()), float((~calm).mean())))
    return R
if '--seg' in A: D = A[A.index('--seg') + 1]; F = [(f, int(os.path.basename(f)[:6])) for f in sorted(glob.glob(D + '/*.mp4')) if os.path.exists(f + '.ok')]
else: F = [(A[0], 0)]
R = sorted((r for q in P(4).map(scan, F) for r in q), key=lambda r: r[1]); K = []
for r in R:
    if K and r[1] - K[-1][1] < .1: K[-1] = max(K[-1], r)
    else: K.append(r)
for k, T, x, y, j, mv in K: c = next(q for q, z in cut.items() if z['start'] <= T + 1e-6 < z['end']); print(f"{c}:{T - cut[c]['start']:.3f}  ({x * 40 + 20},{y * 40 + 20})  {k} 块 跳 {j:.0f} 周围在动 {mv:.2f} 分 {k * j:.0f}")
