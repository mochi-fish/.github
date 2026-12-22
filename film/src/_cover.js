// 封面：1920×1080 排版，左右各留 96（裁成 16:10 也完整）。node tools/one.cjs /src/_cover.js 3 out/cover.png 2
import { scene, setCut, W, H, hash, rng } from './core/film.js'; setCut({ b01: { start: 0, end: 8 } });
const { Puppet } = await import('./core/puppet.js'), { camera, layer } = await import('./core/fx.js'), { gold, goldStars } = await import('./core/gold.js'), { seaStage } = await import('./core/sets.js'), K = await import('./core/kit.js'), { crayon, crayonLine, scribble } = await import('./core/crayon.js');
scene({ id: 'cover', start: 0, end: 6, bg: '#061423', build(ctx) {
  const { tl, el } = ctx; const cam = camera(ctx, { zoom: 1.2 }); const sea = seaStage(ctx, cam); tl.set(cam.p, { cx: 1010, cy: 470, z: 1.22 }, 0); Object.assign(ctx.post, { bloom: .22, vignette: .25, sat: 1.06 });
  el('div.fill', { zIndex: 1, background: 'radial-gradient(900px 760px at 68% 40%,rgba(190,240,255,.55),rgba(120,200,240,0) 72%),linear-gradient(180deg,rgba(0,0,0,0) 58%,rgba(3,14,34,.6))' });
  const gd = layer(ctx, { z: 2 }); gd.ambient({ n: 70, dir: [-40, -14], size: [4, 22], shape: 'soft', colors: ['#FFE9A8', '#FFF8DC', '#BFF1FF'], alpha: [.35, 1], seed: 4, twinkle: .5 }); gd.lines(-1, 9, 1350, 430, { n: 46, inner: 660, alpha: .28 });
  const p = new Puppet(ctx, { pose: 'crossed', hi: true, face: 'annoyed', ...K.closeUp('crossed', 'eyes', 1352, 452, 334, [480, -120, 1980, 1200]), parent: ctx.root, z: 5, seed: 7, talk: false }); p.stare(-1, 9); K.light(p, 'sea'); Object.assign(p.fx, { tr: 1, tg: 1, tb: 1, or: 1, og: .93, ob: .72, oa: 1, ow: 7 });
  // 金名牌，「肥」被蜡笔涂掉
  const G = gold(ctx, '大肥鱼', { x: 150, y: 60, size: 236, ls: -.02, z: 8, glow: 1 }); G.in(0, { style: 'slam', stagger: 0, sfx: null }); goldStars(ctx, { x: 160, y: 332, n: 5, size: 62, gap: (G.w - 20 - 62 * 5) / 4, z: 8, t: 0, step: 0, sfx: false });
  crayonLine(ctx, scribble(402, 92, 208, 214), .2, { d: .3, w: 30, color: '#2A6BD0', z: 10, sfx: null });
  // 撕下来的一条纸 + 蜡笔大字
  const r = rng(5), top = [], bot = []; for (let x = -40; x <= 1110; x += 24) { top.push([x, 30 + r() * 13 + Math.sin(x / 130) * 7]); bot.push([x, 392 + r() * 15 + Math.sin(x / 90 + 2) * 8]); } const d = 'M' + [...top, [1102, 200], ...bot.reverse()].map(q => q.map(v => v.toFixed(1)).join(' ')).join('L') + 'Z';
  ctx.svg(`<svg viewBox="-60 0 1260 440" width="1260" height="440" style="overflow:visible"><defs><filter id="sh" x="-10%" y="-20%" width="120%" height="150%"><feDropShadow dx="10" dy="16" stdDeviation="14" flood-color="#031024" flood-opacity=".55"/></filter></defs><g filter="url(#sh)"><path d="${d}" fill="#DCE6EF" transform="translate(5 7)"/><path d="${d}" fill="#FFFDF7"/></g>${Array.from({ length: 5 }, (_, i) => `<path d="M-40 ${96 + i * 64}H1098" stroke="#BCD6F2" stroke-width="2.5" opacity=".7"/>`).join('')}</svg>`, { left: '-20px', top: '600px', zIndex: 12, transform: 'rotate(-3.2deg)' });
  const c = crayon(ctx, '看我干嘛', .1, { x: 142, y: 624, size: 246, color: '#1C59BC', z: 13, speed: 60, sfx: null, weight: 1.02 }); void c; ctx.root.lastElementChild.style.transform += ' rotate(-3.2deg)';
  el('div.abs.sans', { left: 158, top: 876, zIndex: 13, fontSize: 53, fontWeight: 800, color: '#16345F', whiteSpace: 'nowrap', transform: 'rotate(-3.2deg)', transformOrigin: '0 0' }, ctx.root, '给大肥鱼拍角色 PV，她全程不配合');
  el('div.abs.mono', { left: 130, top: 420, zIndex: 9, fontSize: 45, fontWeight: 800, color: '#fff', background: 'rgba(4,18,42,.78)', padding: '10px 22px 12px', whiteSpace: 'nowrap', borderRadius: 6 }, ctx.root, 'mochi-fish　<span class="sans" style="font-weight:700">养大肥鱼的 DSH 插件</span>');
} });
