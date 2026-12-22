// b07 = 前后两半，各写各的文件：b07a.js（0 → hush 之后那段舞台，到 b07.top 为止）、b07b.js（b07.top → 结尾）。
// 每半拿到的 ctx 已经换成自己的底板（root），到点自动显示/收起；时间仍是 b07 的镜头内秒。
import { scene, CUT } from '../core/film.js';
const load = async f => { try { return (await import(f)).default; } catch (e) { if (!/Failed to fetch|Importing a module/.test(String(e))) console.error(f + ' 出错：' + (e.stack || e)); return null; } };
const A = await load('./b07a.js'), Z = await load('./b07b.js');
scene({ id: 'b07', ...CUT.b07, bg: '#0A1322', build(ctx) {
  const half = (fn, t0, t1) => { const R = ctx.el('div.fill', { overflow: 'hidden' }); if (t0 > 0) ctx.tl.set(R, { autoAlpha: 0 }, 0); ctx.tl.set(R, { autoAlpha: 1 }, t0); if (t1) ctx.tl.set(R, { autoAlpha: 0 }, t1); if (!fn) { ctx.el('div.abs.round', { left: 0, top: 460, width: 1920, textAlign: 'center', fontSize: 80, color: '#fff' }, R, '（这一半还没做）'); return; }
    const c = Object.create(ctx); c.root = R; c.el = (s, st = {}, p = R, h = '') => ctx.el(s, st, p, h); c.svg = (m, st = {}, p = R) => ctx.svg(m, st, p); c.canvas = (x, y, w, h, p = R, r) => ctx.canvas(x, y, w, h, p, r); c.clip = (d, n, o = {}) => ctx.clip(d, n, { parent: R, ...o }); fn(c); };
  half(A, 0, ctx.b('top')); half(Z, ctx.b('top'), null);
} });
