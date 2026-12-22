"""逐帧后期。标准输入：每帧 = u32 头长 + JSON 头 {f,T,post,n} + n × (u32 长 + PNG)，头里 ui=1 时末尾再跟一张透明底的界面层。标准输出或 ffmpeg：bgr24。
处理顺序：子帧平均(线性光) → 几何(震动/推拉/波纹/故障) → 径向/方向模糊 → 色散 → 泛光 → 调色 → 暗角/闪白/淡出 → 颗粒。全部由帧号与参数决定，重跑结果一致。"""
import sys, json, struct, subprocess, math, os
import numpy as np, cv2
cv2.setNumThreads(1)
LIN = ((np.arange(256, dtype=np.float32) / 255) ** 2.2).astype(np.float32)
F01 = (np.arange(256, dtype=np.float32) / 255).astype(np.float32)
_noise = {}
def hsh(n): s = math.sin(n * 127.1 + 311.7) * 43758.5453123; return s - math.floor(s)
def n1(x, seed): i = math.floor(x); f = x - i; u = f * f * (3 - 2 * f); a, b = hsh(i + seed * 57), hsh(i + 1 + seed * 57); return (a + (b - a) * u) * 2 - 1
def grain_tile(W, H):
    k = (W, H)
    if k not in _noise:
        r = np.random.default_rng(20261221); g = r.normal(0, 1, (H + 256, W + 256)).astype(np.float32)
        s = W / 1920; g = cv2.GaussianBlur(g, (0, 0), 0.55 * s) if s >= 1 else g; g /= g.std(); _noise[k] = g
    return _noise[k]
def warp(x, M, W, H, flags=cv2.INTER_LINEAR): return cv2.warpAffine(x, M, (W, H), flags=flags, borderMode=cv2.BORDER_REFLECT_101)
def scale_about(cx, cy, s): return np.float32([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]])
def hexbgr(h): h = h.lstrip('#'); return np.float32([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)]) / 255
def apply(subs, P, f, T, ui=None):
    H, W = subs[0].shape[:2]; S = W / 1920
    if len(subs) == 1: x = cv2.LUT(subs[0], F01)
    else:
        acc = np.zeros((H, W, 3), np.float32)
        for im in subs: acc += cv2.LUT(im, LIN)
        x = cv2.pow(acc / len(subs), 1 / 2.2)
    g = P.get
    # --- 几何 ---
    dx, dy, rot, zoom = g('dx', 0) * S, g('dy', 0) * S, g('rot', 0), g('zoom', 1); sh = g('shake', 0)
    if sh > .05:
        fr = g('shakeFreq', 18); dx += n1(T * fr, 1) * sh * S; dy += n1(T * fr, 2) * sh * S; rot += n1(T * fr * .8, 3) * sh * .035; zoom *= 1 + sh * .0011
    if abs(dx) > .01 or abs(dy) > .01 or abs(rot) > 1e-4 or abs(zoom - 1) > 1e-5:
        cx, cy = g('zoomCx', .5) * W, g('zoomCy', .5) * H; M = cv2.getRotationMatrix2D((cx, cy), rot, zoom).astype(np.float32); M[0, 2] += dx; M[1, 2] += dy; x = warp(x, M, W, H, cv2.INTER_CUBIC)
    rp = g('ripple', 0)
    if rp > 1e-3:
        q = 4; yy, xx = np.mgrid[0:H // q, 0:W // q].astype(np.float32); cx, cy = g('rippleX', .5) * W / q, g('rippleY', .5) * H / q; ddx, ddy = xx - cx, yy - cy; r = np.sqrt(ddx ** 2 + ddy ** 2) + 1e-4; R = g('rippleT', 0) * H / q * 1.35; w = .085 * H / q * (1 + g('rippleT', 0)); e = (r - R) / w; amp = rp * 34 * S / q * np.exp(-e * e) * np.sin(e * 2.2 + 1.2)
        mx = cv2.resize((xx + ddx / r * amp) * q + (q - 1) / 2, (W, H), interpolation=cv2.INTER_LINEAR); my = cv2.resize((yy + ddy / r * amp) * q + (q - 1) / 2, (W, H), interpolation=cv2.INTER_LINEAR); x = cv2.remap(x, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    gl = g('glitch', 0)
    if gl > 1e-3:
        k = int(T * 24); y = 0; out = x.copy(); i = 0
        while y < H:
            hh = int((8 + hsh(k * 13.7 + i * 3.1) ** 2 * 120) * S); a = hsh(k * 7.9 + i * 5.3)
            if a < gl * .75:
                off = int((hsh(k * 3.3 + i * 9.7) - .5) * 260 * gl * S); out[y:y + hh] = np.roll(x[y:y + hh], off, 1); c = int(14 * gl * S)
                if c: out[y:y + hh, :, 2] = np.roll(out[y:y + hh, :, 2], c, 1); out[y:y + hh, :, 0] = np.roll(out[y:y + hh, :, 0], -c, 1)
            y += hh; i += 1
        x = out
    # --- 模糊 ---
    zb = g('zoomBlur', 0)
    if zb > 1e-3:
        cx, cy = g('zoomCx', .5) * W, g('zoomCy', .5) * H; K = 6
        for k in range(K): d = zb * (2 ** k) / (2 ** K); x = (x + warp(x, scale_about(cx, cy, 1 + d), W, H)) * .5
    db = g('dirBlur', 0)
    if db > .3:
        a = math.radians(g('dirAngle', 0)); L = db * S; K = max(3, min(7, int(math.ceil(math.log2(max(2, L / 2)))))); ux, uy = math.cos(a), math.sin(a); x = warp(x, np.float32([[1, 0, -ux * L / 2], [0, 1, -uy * L / 2]]), W, H)
        for k in range(K): d = L * (2 ** k) / (2 ** K); x = (x + warp(x, np.float32([[1, 0, ux * d], [0, 1, uy * d]]), W, H)) * .5
    # --- 色散 ---
    ca = g('ca', 0)
    if ca > .05:
        k = ca * S / (W / 2); b, gg, r = cv2.split(x); x = cv2.merge([warp(b, scale_about(W / 2, H / 2, 1 - k), W, H), gg, warp(r, scale_about(W / 2, H / 2, 1 + k), W, H)])
    # --- 界面层（字幕、圆环、按钮）：不跟着震、不跟着糊 ---
    if ui is not None and ui.ndim == 3 and ui.shape[2] == 4: al = cv2.LUT(ui[:, :, 3], F01)[..., None]; x = x * (1 - al) + cv2.LUT(ui[:, :, :3], F01) * al
    # --- 泛光 ---
    bl = g('bloom', 0)
    if bl > 1e-3:
        th = g('bloomThresh', .7); q = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA); lum = q.max(2, keepdims=True); q = q * np.clip((lum - th) / max(1e-3, 1 - th), 0, 1); s4 = S / 4 * 4
        g1 = cv2.GaussianBlur(q, (0, 0), 3 * s4); q2 = cv2.resize(q, (W // 16, H // 16), interpolation=cv2.INTER_AREA); g2 = cv2.GaussianBlur(q2, (0, 0), 3.2 * s4); g3 = cv2.GaussianBlur(q2, (0, 0), 9 * s4)
        glow = cv2.resize(g1, (W, H), interpolation=cv2.INTER_LINEAR) * .45 + cv2.resize(g2, (W, H), interpolation=cv2.INTER_CUBIC) * .75 + cv2.resize(g3, (W, H), interpolation=cv2.INTER_CUBIC) * .6; glow = np.clip(glow * bl, 0, 1); x = 1 - (1 - np.clip(x, 0, 1)) * (1 - glow)
    # --- 调色 ---
    ex, ct, st, wm = g('exposure', 1), g('contrast', 1), g('sat', 1), g('warm', 0)
    if ex != 1: x = x * ex
    if ct != 1: x = (x - .5) * ct + .5
    if st != 1: l = x @ np.float32([.114, .587, .299]); x = l[..., None] + (x - l[..., None]) * st
    if abs(wm) > 1e-3: x = x * np.float32([1 - .16 * wm, 1 - .015 * abs(wm), 1 + .09 * wm])
    if g('invert', 0) > 1e-3: iv = g('invert', 0); x = x * (1 - iv) + (1 - x) * iv
    vg = g('vignette', 0)
    if vg > 1e-3:
        yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); r2 = ((xx / (W // 8) - .5) * 1.05) ** 2 + ((yy / (H // 8) - .5) * .95) ** 2; m = 1 - vg * np.clip(r2 * 2.6, 0, 1) ** 1.35; x = x * cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    if g('scan', 0) > 1e-3: row = 1 - g('scan', 0) * .5 * (.5 + .5 * np.cos(np.arange(H, dtype=np.float32) * 2 * math.pi / (3 * S))); x = x * row[:, None, None]
    fl = g('flash', 0)
    if fl > 1e-3: x = x + (1 - x) * min(1, fl)
    fd = g('fade', 0)
    if fd > 1e-3: fd = min(1, fd); x = x * (1 - fd) + hexbgr(g('fadeColor', '#000000')) * fd
    gr = g('grain', .008) * float(os.environ.get('GRAIN_K', 1))
    if gr > 1e-4 and fd < .999:
        t = grain_tile(W, H); oy, ox = int(hsh(f * 1.31) * 255), int(hsh(f * 2.77) * 255); n = t[oy:oy + H, ox:ox + W, None]; l = x.mean(2, keepdims=True); x = x + n * gr * (.35 + .65 * np.clip(4 * l * (1 - l), 0, 1))
    return np.clip(x * 255 + .5, 0, 255).astype(np.uint8)
def rd(f, n):
    b = f.read(n)
    if len(b) < n: raise EOFError
    return b
def main():
    out = sys.argv[1]; fps = sys.argv[2]; crf = sys.argv[3]; preset = sys.argv[4]; w = None; si = sys.stdin.buffer; only = len(sys.argv) > 5 and sys.argv[5] == 'stills'
    while True:
        try: L = struct.unpack('<I', rd(si, 4))[0]
        except EOFError: break
        h = json.loads(rd(si, L)); subs = []
        for _ in range(h['n']): m = struct.unpack('<I', rd(si, 4))[0]; subs.append(cv2.imdecode(np.frombuffer(rd(si, m), np.uint8), cv2.IMREAD_COLOR))
        ui = None
        if h.get('ui'): m = struct.unpack('<I', rd(si, 4))[0]; ui = cv2.imdecode(np.frombuffer(rd(si, m), np.uint8), cv2.IMREAD_UNCHANGED)
        y = apply(subs, h['post'], h['f'], h['T'], ui)
        if only: cv2.imwrite(out.replace('%', h.get('name') or f"{h['f']:06d}"), y, [cv2.IMWRITE_JPEG_QUALITY, 92] if out.endswith('jpg') else []); continue
        if w is None:
            H, W = y.shape[:2]; w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', fps, '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', preset, '-crf', crf, '-x264-params', 'threads=2:keyint=60:open-gop=0', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', out], stdin=subprocess.PIPE)
        w.stdin.write(y.tobytes())
    if w: w.stdin.close(); sys.exit(w.wait())
if __name__ == '__main__': main()
