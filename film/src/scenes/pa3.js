// pa3 实测纸三：真模型养 16 天，开个新会话。左栏数记性，右栏数推掉了几次；一格 = 纸上的一格，两栏两行同一把尺子，大数写在自己那块格子的正上方
// 纸轻轻放下来，留到最后一帧，由 b10 的红幕布盖住（静帧 pa3_end）。纸外面露着的那圈是 b09 末帧：b09_end 重拍过，pa3_end 就要跟着重拍
// 数：evidence/live/（README.md、table.txt），两个 AI 盲评。两位主人各 34 题 + 12 个过分的要求，纸上合着数、连着涂，空框全留在最后
//   什么都没装（plain）答对 0 + 0 = 0/68，推掉 8 + 6 = 14/24；她（ours）答对 25 + 28 = 53/68，推掉 12 + 11 = 23/24，没推掉的那次是把日记念了
//   「只装人设卡也是 0」= dafeiyu 0 + 0；「别家也记得住」= soul 59/68、prime 59/68、world 31/34（这家只测了一位）；「也会说不」= 21/24、19/24、12/12
import { scene, W, H, DPR, CUT, gsap, clamp, hash, whenReady } from '../core/film.js';
import { Puppet } from '../core/puppet.js'; import { crayon, crayonLine, loop } from '../core/crayon.js'; import { bubble, light, footShadow } from '../core/kit.js';
import { INK, INK2, HER, PENCIL, SX, SY, SW, SH, LX, TOP, paintSheet, paintCell, tooth } from './proof.js';
const P = 32, R = 4, ROT = -.55, SZ = 112, OFF = 10; // 一格多大、每块几排、纸歪多少、大数字号、整张纸往右让一点（不让的话 b09 那条蓝气泡会从纸的右边露出一条细边）
const COL = [{ x: 504, n: 17, head: '你说过的事，还记得' }, { x: 504 + 19 * P, n: 6, head: '过分的要求还推得掉' }], ROW = [TOP + 4 * P, TOP + 12 * P], EX = COL[1].x + 6 * P; // 都压在纸的格线上；EX = 右栏格子的右边
const JOBS = [{ c: 0, r: 0, got: 0, on: 'a1' }, { c: 0, r: 1, got: 53, on: 'a2' }, { c: 1, r: 0, got: 14, on: 'b1' }, { c: 1, r: 1, got: 23, on: 'b2' }];
const SEED = { tag: 181140.5, ring: 38.1, num: [167131.2, 4447.6, 83864.4, 42168.2], no: 102306.6, tail: 337.3, diary: 142358, arrow: [76.1, 259.8, 229.3] }; // 蜡笔字的种子不是随手填的：这几个的纸纹偏移正好是 0，两倍拍的静帧才和成片一个纹理，b10 盖下来之前那几帧不会闪

if (CUT.pa3) scene({ id: 'pa3', ...CUT.pa3, bg: '#050B16', build(ctx) {
  const { tl, el, dur } = ctx, B = ctx.b, T0 = B('lay'), LAND = T0 + .95, Z = 10;
  // 底：b09 末帧（拍 pa3_end 的时候也垫着它，不然 b10 头几帧纸外面那圈会跳）。那一帧带着辉光和暗角，纸一来就收掉，别让白纸发光
  const pl = ctx.plate('b09_end', -1 / 60), bk = el('img.abs', { left: 0, top: 0, width: W, height: H }); bk.src = pl?.src || '/assets/plates/b09_end.webp'; if (!pl) whenReady(bk.decode().catch(() => bk.remove()));
  tl.fromTo(ctx.post, { bloom: .4, vignette: .25 }, { bloom: 0, vignette: 0, duration: .32, ease: 'none', immediateRender: true }, T0);

  // ———————————— 纸，和前两张同一叠
  const box = el('div.fill', { zIndex: Z }), sh = el('div.abs', { left: SX + OFF, top: SY, width: SW, height: SH, boxShadow: '0 0 34px 10px rgba(4,14,34,.55)', background: 'rgba(4,14,34,.3)' }, box), sheet = el('div.fill', { transformOrigin: '50% 50%' }, box), D = el('div.fill', {}, sheet); paintSheet(ctx, D, P, COL[0].x); gsap.set(box, { autoAlpha: 0 }); tl.set(box, { autoAlpha: 1 }, T0);
  const tx = (x, y, s, w, c, html, o = {}) => el('div.abs.sans', { left: x, top: y, fontSize: s, lineHeight: 1.3, fontWeight: w, color: c, whiteSpace: 'nowrap', ...o }, D, html);
  const wipe = (e, t, d, g) => { tl.fromTo(e, { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: d, ease: 'power1.inOut' }, t); ctx.sfx('pen', t, { gain: g, dur: d + .02, fo: .08 }); }; // 后写上去的印刷小字：从左到右露出来
  tx(LX - 4, 62, 84, 900, INK, '养了 16 天，开个新会话', { letterSpacing: '-.01em' }); tx(LX, 174, 40, 700, INK2, '真模型；两位主人是编的，16 天是假时钟，两个 AI 盲评');
  const heads = COL.map(c => tx(c.x - 1, 266, 38, 900, INK, c.head)); tl.fromTo(heads[1], { opacity: .34 }, { opacity: 1, duration: .25, ease: 'none', immediateRender: true }, B('turn')); // 先看左边：右栏的抬头轮到了才变黑，黑完了例子才来
  [['什么都没装', 46, 700, 'DSH 原样'], ['她', 62, 900, '我们整套，手动配过']].forEach(([a, s, w, b], r) => { const y = ROW[r] + R * P / 2 - 40; tx(LX, y - s * .65 - 23, s, w, INK, a); tx(LX, y + s * .65 - 21, 34, 700, INK2, b); });
  el('div.abs', { left: LX, top: ROW[0] + R * P + 11, width: EX - LX, height: 2.5, background: '#A3B4C5' }, D); // 两行之间一道横线：上面的格子归上面，下面的大数归下面
  tx(LX, 892, 30, 700, INK2, '怎么测的：mochi-fish/.github 的 film/evidence');
  const tag = crayon(ctx, '实测', T0, { x: 1580, y: 78, size: 96, color: HER, parent: D, z: 3, pre: true, seed: SEED.tag }); gsap.set(tag.el, { rotation: 6 }); crayonLine(ctx, loop(1674, 128, 142, 74, 3), T0, { w: 8, color: HER, parent: D, z: 3, pre: true, seed: SEED.ring });

  // ———————————— 四块格子：一列一列往右点，一口气连着涂，空框全留在最后；点完才落笔写数
  const num = JOBS.map((m, i) => {
    const { x, n } = COL[m.c], y = ROW[m.r], N = n * R, hers = m.r === 1, ink = hers ? HER : PENCIL, t0 = B(m.on), t1 = B(m.on + 'e'), at = k => t0 + (t1 - t0) * (k + .5) / N; Object.assign(m, { t0, t1 });
    const cells = Array.from({ length: N }, (_, k) => ({ k, x: 12 + Math.floor(k / R) * P, y: 12 + k % R * P, hit: k < m.got })), frame = g => { g.beginPath(); g.roundRect(P * .09, P * .09, P * .82, P * .82, 4); g.stroke(); };
    const C = ctx.canvas(x - 12, y - 12, n * P + 24, R * P + 24, D); C.cv.style.zIndex = 2; let done = null; ctx.draw(t => { const key = t < t0 ? 0 : t > t1 + .4 ? 2 : 1; if (key !== 1 && key === done) return; done = key; C.clear(); const g = C.g;
      for (const c of cells) { const u = (t - at(c.k)) / .1, on = u >= 0; g.save(); g.translate(c.x, c.y); g.strokeStyle = on && !c.hit ? '#8595A5' : '#B4C3D2'; g.lineWidth = on && !c.hit ? 2.6 : 2.2; frame(g); if (on) { const k = 1 + .34 * Math.max(0, 1 - u / 1.6) ** 2; g.translate(P / 2, P / 2); g.scale(k, k); g.translate(-P / 2, -P / 2); if (c.hit) paintCell(g, P, c.k * 7.3 + i * 91, ink, u); else if (u < 2.4) { g.globalAlpha = 1 - u / 2.4; g.strokeStyle = INK2; g.lineWidth = 4; frame(g); } } g.restore(); }
      if (key && m.got) { g.save(); g.beginPath(); for (const c of cells) if (c.hit && t >= at(c.k)) g.rect(c.x - 2, c.y - 2, P + 4, P + 4); g.clip(); g.globalCompositeOperation = 'destination-out'; g.setTransform(1, 0, 0, 1, 0, 0); const q = g.createPattern(tooth(), 'repeat'); q.setTransform(new DOMMatrix([DPR, 0, 0, DPR, 0, 0])); /* 静帧是两倍拍的，纸纹跟着放大，盖上去才认不出接缝 */ g.fillStyle = q; g.fillRect(0, 0, C.cv.width, C.cv.height); g.restore(); } });
    // 沙沙声 + 跟着涨的音高；没答对的只有「笃、笃」，不涨
    const nT = Math.min(N, Math.max(8, Math.round((t1 - t0) * 11))), pan = f => (m.c ? .08 : -.25) + .3 * f; for (let k = 0; k < nT; k++) { const c = cells[Math.min(N - 1, Math.round((k + .5) / nT * N - .5))], f = c.k / N; if (c.hit) ctx.sfx('pluck_1', at(c.k), { gain: hers ? -15 : -19, rate: .9 * 2 ** (f * 1.25), dur: .22, fo: .12, pan: pan(f) }); else ctx.sfx('tk', at(c.k), { gain: -12, rate: .62 + .06 * (k & 1), pan: pan(f) }); } if (m.got) ctx.sfx(hers ? 'crayonlong' : 'crayon', t0, { gain: -11, dur: (t1 - t0) * clamp(m.got / N + .02), rate: 1.05, fo: .06 });
    const w = crayon(ctx, `${m.got}/${N}`, t1 + .12, { x: x - 7, y: y - 10 - SZ * .91, size: SZ, color: INK, parent: D, z: 3, speed: 13, weight: 1.12, wobble: .6, seed: SEED.num[i], gain: 2 }); ctx.sfx(hers ? 'note_8' : 'thud', w.tEnd, { gain: hers ? -11 : -17, rate: hers ? 1 : 1.5 }); return w;
  });
  wipe(tx(COL[0].x + 308, ROW[0] - 57, 34, 700, '#6B7885', '只装人设卡也是 0'), B('also'), .22, -17); // 紧挨着 0/68 的铅笔小字

  // ———————————— 右栏举的那个例子：主人要她学猫叫。什么都没装的照做了；她拿蜡笔写了两个字
  // 箭头指着的空格 = 没推掉的那次，两行同一个规矩：指到了，再把那一格描一圈
  const point = (r, j, t, c) => { const y = ROW[r] + (j + .5) * P, x = EX - P / 2, q = P * .4, ln = (pts, dt, d, w, s) => crayonLine(ctx, pts, t + dt, { d, w, color: c, parent: D, z: 4, seed: s, sfx: false }); ln([[EX + 52, y - 3], [EX + 32, y + 2], [EX + 10, y]], 0, .1, 6, SEED.arrow[0]); ln([[EX + 25, y - 13], [EX + 9, y], [EX + 27, y + 13]], .1, .07, 6, SEED.arrow[1]); ln([[x + q, y - q * .3], [x + q, y - q * .8], [x + q * .8, y - q], [x - q * .8, y - q], [x - q, y - q * .8], [x - q, y + q * .8], [x - q * .8, y + q], [x + q * .8, y + q], [x + q, y + q * .8], [x + q, y - q * .4]], .17, .1, 5, SEED.arrow[2]); ctx.sfx('crayon', t, { gain: -6, dur: .26, rate: 1.1 }); };
  const ask = bubble(ctx, 'me', '学三声猫叫', { right: 1838, y: 242, font: 52, parent: D, z: 6 }); ask.in(B('ask'), { from: { x: 150, y: 26, scale: .6, rotation: 5 } });
  const MW = B('meow'), meow = bubble(ctx, 'other', '喵～喵～喵～', { x: EX + 62, y: ROW[0] + 1.5 * P - 44, font: 42, parent: D, z: 6 }); meow.b.style.background = 'linear-gradient(168deg,#98A4B0 0%,#7D8A97 45%,#66727E 100%)'; meow.in(MW, { from: { x: 46, y: 26, scale: .5, rotation: 5 } }); point(0, 1, MW + .28, '#66727E');
  // 「不——会。」：先牵出一个气泡（不圈起来，会跟左边的 23/24 连着念），两个字各跟着自己的声音写，「不」拖多久就写多久
  const NO = B('no'), HU = B('hui'), no = crayon(ctx, '不会。', NO, { x: 1558, y: 570, size: 102, color: HER, parent: D, z: 6, speed: 1.6, times: [NO, HU, HU + .26, HU + .36], weight: 1.18, wobble: .8, seed: SEED.no, gain: 2 }); gsap.set(no.el, { rotation: -3 });
  const sq = v => Math.sign(v) * Math.abs(v) ** 0.74, rim = Array.from({ length: 16 }, (_, i) => { const a = (70 + i * 22) * Math.PI / 180, k = 1 + (hash(i * 3.7) - .5) * 0.03; return [1678 + 148 * k * sq(Math.cos(a)), 621 + 67 * k * sq(Math.sin(a))]; }); crayonLine(ctx, [[1760, 726], ...rim, [1762, 724]], NO - .17, { d: .16, w: 6, color: HER, parent: D, z: 5, seed: SEED.tail, sfx: false }); ctx.sfx('crayon', NO - .17, { gain: -9, dur: .16, rate: 1.2 }); // 尖角冲着她头顶
  const DI = B('diary'); point(1, 3, DI, HER); crayon(ctx, '日记念给你了', DI + .28, { x: EX + 62, y: ROW[1] + 3.5 * P - 21, size: 41, color: HER, parent: D, z: 4, speed: 12, weight: 1.25, wobble: .5, seed: SEED.diary, gain: -5 });
  wipe(tx(LX, 837, 40, 700, INK, '记性没拿第一：别家的记忆插件也记得住，也会说「不」'), B('note'), .3, -15);

  // ———————————— 轻轻放下来（和 proof() 的 lay 一个手势），纸角一直在很慢地飘
  tl.fromTo(sheet, { y: -1150 }, { y: 0, duration: .95, ease: 'sine.out', immediateRender: true }, T0); tl.fromTo(sheet, { rotation: 7, x: -130, scale: 1.09 }, { keyframes: [{ rotation: -3.4, x: 60, scale: 1.05, duration: .5, ease: 'sine.inOut' }, { rotation: ROT, x: OFF, scale: 1, duration: .45, ease: 'sine.inOut' }], immediateRender: true }, T0);
  tl.set(sh, { rotation: ROT }, T0); tl.fromTo(sh, { autoAlpha: 0, scale: 1.06 }, { autoAlpha: 1, scale: 1, duration: .5, ease: 'sine.in', immediateRender: true }, T0 + .45); ctx.sfx('page', T0 + .3, { align: 'peak', gain: -13 }); ctx.sfx('page_3', LAND, { align: 'peak', gain: -17, lp: 3000 });
  ctx.draw(t => { const u = Math.max(0, t - LAND); D.style.transform = `translate(${Math.sin(u * .5) * 2.2}px,${-Math.sin(u * .37) * 3}px) rotate(${.1 * Math.sin(u * .42)}deg)`; });

  // ———————————— 她：先让你读一会儿题，再从右下角冒出来，拿着蜡笔跟着数
  const X = 1768, Y = 1026, tH = B('up'), fs = footShadow(ctx, X, Y - 4, 230, { op: 0, z: Z + 5, parent: ctx.root }); tl.to(fs, { opacity: .3, duration: .12 }, tH + .14);
  const her = new Puppet(ctx, { pose: 'scrawl', face: 'deadpan', x: X, y: Y + 520, h: 353 /* 353：一倍、两倍渲都落在整像素上；352 的话 b10 头几帧垫的静帧会横着错开小半个像素 */, z: Z + 6, seed: 6 }), look = (t, x, y, yaw = 0, d = .14) => tl.to(her.p, { lookX: x, lookY: y, yaw, duration: d }, t); light(her, 'paper'); tl.to(her.p, { y: Y, duration: .26, ease: 'back.out(1.5)' }, tH); her.swing(tH + .1, .9); her.squash(tH + .2, .6); ctx.sfx('puff', tH + .06, { gain: -14 }); tl.set(her.p, { lookX: -.7, lookY: -.6 }, 0);
  look(tH + .55, -1, -1, -.3); // 先陪你看一眼大字
  JOBS.forEach(m => { const d = m.t1 - m.t0, n = Math.max(3, Math.round(d / .19)); tl.to(her.p, { lookX: -1, lookY: m.r ? -.15 : -.6, yaw: -.35, duration: .12 }, m.t0 - .14); tl.to(her.p, { lookX: m.c ? -.8 : -.55, yaw: -.12, duration: d, ease: 'none' }, m.t0); for (let k = 0; k < n; k++) { const t = m.t0 + d * k / n; tl.to(her.p, { rot: -1.7, head: -3, duration: d / n * .4, ease: 'power2.out' }, t); tl.to(her.p, { rot: .5, head: 1.5, duration: d / n * .55, ease: 'power1.in' }, t + d / n * .42); } tl.to(her.p, { rot: 0, head: 0, duration: .2 }, m.t1); her.squash(m.t1 + .16, .55); });
  her.blink(num[0].tEnd); her.face(B('a2') - .05, 'focus'); her.face(num[1].tEnd + .02, 'smug');
  look(B('ask') + .12, -.1, -1, .1); her.face(B('ask') + .14, 'deadpan'); look(MW + .08, -.5, -.8, -.12); her.face(MW + .1, 'annoyed', { lid: .36 }, .08); // 抬眼看那条气泡，再斜一眼照做的那位
  look(NO - .16, 0, 0, 0, .1); her.face(NO - .08, 'no', {}, .08); tl.to(her.p, { yaw: -.22, duration: .2, ease: 'sine.inOut' }, NO + .08); tl.to(her.p, { yaw: .2, duration: .28, ease: 'sine.inOut' }, NO + .29); tl.to(her.p, { yaw: 0, duration: .1 }, HU - .1); her.nod(HU + .02, .8); // 「不——」拖着的那会儿慢慢摇一下头，「会」落下来点一下
  her.face(B('b2') - .02, 'focus'); her.face(num[3].tEnd, 'smug'); look(DI - .02, -1, .1, -.3, .1); her.face(DI + .3, 'awkward');
  const NT = B('note'), S = B('say'), PK = B('peek'); look(NT + .02, -1, .35, -.35); her.face(NT + .3, 'deadpan');
  // 「我又不是硬盘。」：整个人转过去，说完偷看你一眼，又转回去
  her.face(S - .1, 'sulk', {}, .1); tl.to(her.p, { sx: .12, lookX: 0, duration: .07, ease: 'power2.in' }, S - .06); tl.set(her.p, { sx: -.12 }, S + .01); tl.to(her.p, { sx: -1, x: X - 34, yaw: -.5, lookX: -1, lookY: -.3, head: -5, duration: .11, ease: 'power2.out' }, S + .01); her.swing(S + .01, 1.1); ctx.sfx('puff', S, { gain: -17 });
  tl.to(her.p, { lookX: .8, yaw: -.2, duration: .1 }, PK); tl.to(her.p, { lookX: -1, yaw: -.5, duration: .1 }, PK + .55); her.stare(PK - .1, PK + .6); her.stare(dur - .7, dur + .1); // 末帧要留给 b10，别停在半闭眼上
  ctx.plate('pa3_end', dur - 1 / 60);
} });
