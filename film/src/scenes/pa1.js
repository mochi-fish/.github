// pa1 实测纸一：模板要排「强度榜」，她拍下一张作业纸，只数数。末尾橙气泡把纸顶飞，接 b05
import { scene, W, H, gsap, hash, CUT } from '../core/film.js';
import { Puppet } from '../core/puppet.js'; import { layer } from '../core/fx.js'; import { gold, goldLine, goldPanel } from '../core/gold.js'; import { fakeOwner, light } from '../core/kit.js'; import { WHALE } from '../core/hud.js'; import { proof } from './proof.js';
scene({ id: 'pa1', ...CUT.pa1, bg: '#071431', build(ctx) {
  const { tl, el, dur } = ctx, B = ctx.b, SL = B('slap'), LD = SL + .12, X = B('push'), IR = { immediateRender: false };
  const still = (pl, z, fb) => { const e = el('div.fill', { zIndex: z, background: fb }); if (pl) { const i = el('img.abs', { left: 0, top: 0, width: W, height: H }, e); i.src = pl.src; } return e; };
  const bg0 = still(ctx.plate('b04_end', -1 / 60), 1, '#4C9BE0'); // b04 末帧
  // b05 首帧（藏掉它自己的橙气泡：气泡由这边挤进来，最后停在同一个地方）
  const q5 = { get box() { return [...document.querySelectorAll('#s-b05 div.abs')].filter(e => /^主人（真的）\s*我是主人/.test(e.textContent)).at(-1) || document.createElement('i'); } };
  const bg1 = still(ctx.plate('b05_first', dur, [q5]), 2, '#123056'); gsap.set(bg1, { autoAlpha: 0 });

  // ———————————— 模板的强度榜：排场做足
  const A = el('div.fill', { zIndex: 4 }), dim = el('div.fill', { background: 'radial-gradient(1200px 900px at 50% 42%, rgba(20,58,112,.99), rgba(5,14,38,.995) 72%)' }, A); tl.fromTo(dim, { clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0% 0)', duration: .16, ease: 'power3.out', immediateRender: true }, .04);
  const ray = el('div.abs', { left: -340, top: -860, width: 2600, height: 2600, background: 'repeating-conic-gradient(from 0deg, rgba(255,214,120,.17) 0deg 6deg, rgba(255,214,120,0) 6deg 15deg)', maskImage: 'radial-gradient(closest-side, #000 8%, transparent 74%)' }, A); ctx.draw(t => { ray.style.transform = `rotate(${t * 7}deg)`; }); tl.fromTo(ray, { opacity: 0 }, { opacity: 1, duration: .25, immediateRender: true }, .1);
  const T = gold(ctx, '强度榜', { x: 960, y: 88, size: 186, align: 'center', parent: A, z: 6, ls: .1 }); T.in(.16, { style: 'slam', stagger: .07, sfx: null }); ctx.sfx('tpl', .34, { align: 'peak', gain: -3 }); ctx.hit(.34, { shake: 12, zoom: .02 }); const ln = goldLine(ctx, { y: 344, w: 1060, parent: A, z: 5 }); ln.in(.42);
  // 名字打了码：先写在小画布上再放大
  const blur = (txt, w, h, k, c) => { const s = document.createElement('canvas'); s.width = Math.round(w / k); s.height = Math.round(h / k); const g = s.getContext('2d'); g.fillStyle = c; g.font = `900 ${h * .84 / k}px Sans`; g.textBaseline = 'middle'; g.fillText(txt, 1, s.height * .54); Object.assign(s.style, { position: 'absolute', width: w + 'px', height: h + 'px', imageRendering: 'pixelated' }); return s; };
  const bars = [[1, 1240, 170, 386], [2, 1080, 134, 580], [3, 940, 122, 734]].map(([n, w, h, y], i) => {
    const x = 960 - w / 2, pn = goldPanel(ctx, { x, y, w, h, parent: A, z: 5, fill: i ? 'rgba(12,30,62,.94)' : 'rgba(92,56,10,.95)' }), t = .62 + (2 - i) * .24, s = h * .62; tl.fromTo(pn.el, { x: 1700, skewX: -14 }, { x: 0, skewX: 0, duration: .3, ease: 'expo.out', immediateRender: true }, t); ctx.sfx('note_' + [8, 5, 3][i], t + .06, { gain: -8 }); ctx.sfx('swish_3', t + .05, { align: 'peak', gain: -10, pan: .4 });
    gold(ctx, String(n), { x: 58, y: h / 2 - s * .62, size: s, parent: pn.el, font: 'Cinzel', glow: .25 }); const d = h * .8, av = el('div.abs', { left: 150, top: h * .1, width: d, height: d, borderRadius: '50%', overflow: 'hidden', background: i ? 'linear-gradient(#5E7590,#33475F)' : 'linear-gradient(#FFF1C2,#F0BE55)', boxShadow: '0 0 0 4px #E8C56A' }, pn.el);
    if (!i) { const p = new Puppet(ctx, { pose: 'crossed', face: 'deadpan', x: d / 2, y: d * 1.92, h: d * 2.1, parent: av, talk: false, seed: 3 }); light(p, 'gold'); el('div.abs.serif', { left: 336, top: h / 2 - 46, fontSize: 70, lineHeight: '92px', fontWeight: 900, color: '#FFF3CF', whiteSpace: 'nowrap' }, pn.el, '大肥鱼'); } else { const f = el('div.abs', { left: d * .17, top: d * .24 }, av); ctx.svg(WHALE(d * .66, '#B9C8D8'), { left: 0, top: 0 }, f); const c = blur('某某鱼', 220, 66, 11, '#DCE7F4'); Object.assign(c.style, { left: 150 + d + 44 + 'px', top: h / 2 - 33 + 'px' }); pn.el.appendChild(c); }
    gold(ctx, 'T' + i, { x: w - 70, y: h / 2 - h * .4, size: h * .64, align: 'right', parent: pn.el, font: 'Cinzel', glow: i ? .15 : .7 }); return pn; });
  const gl = el('div.abs', { left: 340, top: 386, width: 1240, height: 170, zIndex: 7, overflow: 'hidden' }, A), gs = el('div.abs', { left: -260, top: -40, width: 170, height: 260, background: 'linear-gradient(90deg,transparent,rgba(255,250,220,.6),transparent)', transform: 'skewX(-20deg)' }, gl); tl.fromTo(gs, { left: -260 }, { left: 1400, duration: .7, ease: 'power1.inOut', immediateRender: true }, 1.55); ctx.sfx('shimmer', 1.55, { gain: -13, dur: .8, fo: .3 });
  const au = layer(ctx, { parent: A, z: 8, blend: 'screen' }); au.ambient({ n: 46, t0: .2, dir: [14, -46], size: [4, 15], shape: ['star', 'circle'][0], colors: ['#FFE9A8', '#FFF8DC'], alpha: [.2, .9], twinkle: .8, seed: 12 }); tl.fromTo(ctx.post, { bloom: .34 }, { bloom: .2, duration: .6, immediateRender: false }, .3);
  // 纸一拍下来，榜就没了，边上崩出几片金的
  tl.set(A, { autoAlpha: 0 }, LD); tl.set(ctx.post, { bloom: 0 }, LD); ctx.sfx('unlight', LD, { gain: -9 }); const cr = layer(ctx, { z: 8 }); for (const [x, y, a] of [[60, 540, 180], [1860, 500, 0], [700, 34, -90], [1300, 34, -90], [500, 1046, 90]]) cr.burst(LD, x, y, { n: 20, ang: a, spread: 130, spd: [200, 1000], w: x < 100 || x > 1800 ? 20 : 700, h: x < 100 || x > 1800 ? 800 : 10, colors: ['#FFE9A8', '#F3C65A', '#C98A22'], shape: ['tri', 'shard'], size: [12, 40], grav: 1700, life: [.35, .8], seed: Math.round(x) });

  // ———————————— 作业纸
  const P = proof(ctx, { q: '换个窗口，刚说的话还在吗', sub: '离线测：那句原话，有没有跟到新窗口', heads: ['私聊→桌面', '桌面→私聊', '群→私聊'], groups: [20, 20, 20], enter: { t: SL, style: 'slap' }, cx: 700, cw: 632, gap: 2, gridDy: 50, noteY: 808, srcY: 868, her: { x: 1768, h: 372 },
    rows: [{ label: '只装 QQ 接入', small: '桌面另开会话', who: 'other', total: 60, got: [0, 0, 0], t: B('r1'), te: B('r1e'), face: 'awkward' }, { label: '再加我们这一套', small: ['dsh-fish + fish-sessionless', '配好以后'], smallSize: 34, size: 46, who: 'her', total: 60, got: [20, 20, 20], t: B('r2'), te: B('r2e'), face0: 'focus', face: 'smug' }],
    note: { t: B('note'), text: '直接点开 QQ 那条会话，私聊就接得上；同类有一家改了配置，群里的也行' } });

  // ———————————— 橙气泡挤进来（和 b05 首帧同一条、同一个位置）
  const fk = fakeOwner(ctx, { z: 30 }), HT = X + .035; fk.in(X, { d: .25, from: { x: -900, y: 0, scale: 1, rotation: 0 } }); tl.fromTo(fk.el, { scaleX: 1.10, scaleY: .92 }, { scaleX: 1, scaleY: 1, duration: .16, ease: 'back.out(3)', ...IR }, X + .11);
  P.push(HT); tl.set(bg0, { autoAlpha: 0 }, HT); tl.set(bg1, { autoAlpha: 1 }, HT); tl.set(ctx.post, { bloom: .13, vignette: .26 }, HT); ctx.hit(HT, { shake: 16, zoom: .02, dur: .28 }); ctx.mb(X, X + .28, 12, .6); ctx.sfx('whoosh_3', HT, { align: 'peak', gain: -4, pan: -.5 }); ctx.sfx('thud', HT, { gain: -1, pan: -.2 }); ctx.sfx('crumple', HT, { gain: -7, dur: .35, fo: .15 }); ctx.sfx('page_big', HT + .14, { align: 'peak', gain: -6, pan: .4 });
} });
