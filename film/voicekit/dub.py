#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《看我干嘛》配音。在跑 Fish Audio Drama 3（fish-speech 的 api_server）的那台机器上用；Python 3.8 以上，不用装别的包。

  python3 dub.py 清单.json [--url http://127.0.0.1:8088] [--out out]

照清单一条条请求 /v1/tts，音色只用服务里存好的 reference_id，不传参考音频。清单每条：
  id 名字，text 整句话（语气写在方括号里），n 录几遍，sec 大概几秒，gap 句中最多静几秒，其余字段原样带进请求（temperature、top_p、single_chunk……）。
录坏的（没声、说一半静音、停不下来、爆音）自动换种子再录，最多三次。断了重跑同一条命令，录过的跳过。
录完把所有录音接成几段放在 out/：part_01.flac……，每段不到 4 MB，takes.json 记着每条在哪一段、第几秒。
只写 out/，别的都不动；只请求 --url 那一个地址。
"""
import argparse, array, glob, io, json, math, os, shutil, subprocess, sys, time, urllib.error, urllib.request, wave

NET = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # 本机服务，不走代理
FPS = 21.5  # Drama 3 每秒声音约 21.5 帧


def die(msg): print('\n停下了：' + msg, flush=True); sys.exit(1)


def ask(url, body=None, timeout=20):
    h = {'Accept': 'application/json'} if body is None else {'Content-Type': 'application/json'}
    if os.environ.get('DUB_KEY'): h['Authorization'] = 'Bearer ' + os.environ['DUB_KEY']
    try:
        with NET.open(urllib.request.Request(url, None if body is None else json.dumps(body).encode(), h), timeout=timeout) as r: return r.read()
    except urllib.error.HTTPError as e: raise RuntimeError('%d %s' % (e.code, e.read()[:300].decode('utf8', 'replace')))


def pcm(b):
    """wav → (采样率, 16 位单声道样本)"""
    with wave.open(io.BytesIO(b)) as w:
        if w.getsampwidth() != 2: raise RuntimeError('不是 16 位的 wav')
        sr, ch = w.getframerate(), w.getnchannels(); x = array.array('h', w.readframes(w.getnframes())[:w.getnframes() * 2 * ch])
    if sys.byteorder == 'big': x.byteswap()
    return sr, x[::ch]


def save(f, sr, x):
    y = array.array('h', x)
    if sys.byteorder == 'big': y.byteswap()
    with wave.open(f, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())


def judge(sr, x, job, cap):
    """听不懂内容，只挑机器毛病；顺手把两头的静音剪到 0.25 秒"""
    h = sr // 100; e = [math.sqrt(sum(v * v for v in x[i:i + h]) / h) for i in range(0, len(x) - h, h)]; top = max(e, default=0)
    if top < 200: return ['没有声音'], x
    on = [i for i, v in enumerate(e) if v > max(top * .03, 60)]; bad = []; a, b = on[0], on[-1]; hole = max((q - p for p, q in zip(on, on[1:])), default=0) / 100
    if (b - a) / 100 < job['sec'] * .3: bad.append('太短')
    if len(x) / sr > cap / FPS - .15: bad.append('停不下来')
    if hole > job.get('gap', 1.0): bad.append('中间静了 %.1f 秒' % hole)
    if sum(1 for v in x if abs(v) > 32700) > 40: bad.append('爆音')
    return bad, x[max(0, (a - 25) * h):(b + 26) * h]


def pack(out, D, want, T):
    """把录音首尾相接成几段（每段一分钟出头，不到 4 MB），takes.json 记每条在哪一段、第几秒。有 ffmpeg 就压成 flac"""
    for q in glob.glob(os.path.join(out, 'part_*')): os.remove(q)
    parts, rows, buf, sr = [], [], array.array('h'), 44100
    def flush():
        if not buf: return
        f = os.path.join(out, 'part_%02d.wav' % (len(parts) + 1)); save(f, sr, buf); g = f[:-4] + '.flac'
        if shutil.which('ffmpeg') and not subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-compression_level', '12', g]).returncode: os.remove(f); f = g
        parts.append(os.path.basename(f)); [r.update(part=parts[-1]) for r in rows if 'part' not in r]; del buf[:]
    for key in want:
        sr, x = pcm(open(os.path.join(D, key + '.wav'), 'rb').read())
        if len(buf) + len(x) > 66 * sr: flush()
        rows.append(dict(key=key, at=round(len(buf) / sr, 4), **{q: T[key][q] for q in ('text', 'sec', 'bad', 'seed')})); buf.extend(x); buf.extend([0] * (sr // 5))
    flush(); json.dump(rows, open(os.path.join(out, 'takes.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    return parts, rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('plan'); p.add_argument('--url', default='http://127.0.0.1:8088'); p.add_argument('--out', default='out'); a = p.parse_args(); url = a.url.rstrip('/')
    P = json.load(open(a.plan, encoding='utf8')); voice = P['voice']
    try: names = json.loads(ask(url + '/v1/references/list'))['reference_ids']
    except Exception as e: die('%s 没有应答（%s）。服务开着的话，用 --url 写对地址。' % (url, e))
    if voice not in names: die('服务里没有 %s 这个音色，只有：%s' % (voice, '、'.join(names)))
    D = os.path.join(a.out, 'takes'); os.makedirs(D, exist_ok=True); F = os.path.join(D, 'state.json'); T = json.load(open(F, encoding='utf8')) if os.path.exists(F) else {}
    todo = [(j, k) for k in range(1, max(j['n'] for j in P['jobs']) + 1) for j in P['jobs'] if k <= j['n']]; t0 = time.time(); done = 0; spent = 0
    for i, (j, k) in enumerate(todo, 1):
        key = '%s.%d' % (j['id'], k); f = os.path.join(D, key + '.wav')
        if key in T and T[key]['text'] == j['text'] and os.path.exists(f): continue
        cap = math.ceil((j['sec'] * 2.2 + 2) * FPS); extra = {q: v for q, v in j.items() if q not in ('id', 'text', 'n', 'sec', 'gap')}; best = None
        for t in range(3):
            seed = k + 100 * t; t1 = time.time()
            body = dict(text=j['text'], reference_id=voice, format='wav', streaming=False, use_memory_cache='on', max_new_tokens=cap, seed=seed, **extra)
            for w in (3, 10, 0):
                try: sr, x = pcm(ask(url + '/v1/tts', body, 300)); break
                except Exception as e:
                    if not w or str(e)[:2] == '40' or str(e)[:3] == '422': die('%s 没录成：%s' % (key, e))
                    time.sleep(w)
            bad, x = judge(sr, x, j, cap); spent += time.time() - t1
            if best is None or len(bad) < len(best[0]): best = (bad, x, seed, t + 1)
            if not bad: break
        bad, x, seed, tries = best
        save(f, sr, x)
        T[key] = dict(text=j['text'], seed=seed, tries=tries, sec=round(len(x) / sr, 2), bad=bad); done += 1
        json.dump(T, open(F + '.tmp', 'w', encoding='utf8'), ensure_ascii=False, indent=0); os.replace(F + '.tmp', F)
        print('%4d/%d  %-14s %5.2f 秒  %s' % (i, len(todo), key, len(x) / sr, '、'.join(bad) or '好' + ('' if tries == 1 else '（第 %d 次）' % tries)), flush=True)
    want = ['%s.%d' % (j['id'], k) for j in P['jobs'] for k in range(1, j['n'] + 1)]
    parts, rows = pack(a.out, D, want, T); size = sum(os.path.getsize(os.path.join(a.out, q)) for q in parts) / 1e6
    print('\n这次录了 %d 条，清单一共 %d 条，用了 %.0f 秒。有毛病的：%s' % (done, len(want), time.time() - t0, '  '.join('%s（%s）' % (q, '、'.join(T[q]['bad'])) for q in want if T[q]['bad']) or '没有'))
    print('放在 %s：takes.json 和 %s，共 %.1f MB' % (a.out, '、'.join(parts), size))


if __name__ == '__main__':
    try: main()
    except KeyboardInterrupt: die('你按了停。再跑一次同样的命令，会接着录。')
