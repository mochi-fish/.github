// b11 安装卡：set 最后一帧已经把它拼好了，这里锁死给人截图、照着抄。只有呆毛、眼珠和轮流亮一下的行底会动
import { scene, CUT, gsap } from '../core/film.js'; import { sheet, card } from './b11_card.js';
scene({ id: 'b11', ...CUT.b11, bg: '#F4F8FB', build(ctx) {
  const { tl, el, dur, sfx } = ctx, B = ctx.b, LK = B('lock'), root = el('div.fill', { zIndex: 5, overflow: 'hidden', background: '#F7FAFD' }); sheet(ctx, root); const c = card(ctx, root, { dur }), p = c.her;
  // 行底从上往下轮一遍，抄到哪行看哪行；轮完停回第一行（末帧 b12 要撕）
  const at = [B('one') - .1, 3.5, 4.75, 5.85, 6.95]; gsap.set(c.hl[0], { opacity: .55 }); c.hl.forEach((e, i) => { const t = at[i], t1 = at[i + 1] ?? 8.1; tl.to(e, { opacity: 1, duration: .22, ease: 'sine.out' }, t); tl.to(e, { opacity: 0, duration: .3, ease: 'sine.in' }, t1 - .08); sfx('tk', t + .04, { gain: -20 }); }); tl.to(c.hl[0], { opacity: 1, duration: .2, ease: 'sine.out' }, B('copy') - .02); tl.to(c.hl[0], { opacity: .55, duration: .5, ease: 'sine.inOut' }, B('copy') + .6);
  // 呆毛单独摆：life 压到几乎没有，只把 ahoAmp 反解出来
  const SD = 7 * 2.39, amp = { a: 0 }; ctx.draw(t => { const q = Math.sin(t * 6.2832 * .41 + SD) * 4 * p.p.life; p.p.ahoAmp = Math.abs(q) > 1e-4 ? amp.a / q : 0; });
  for (const [t, k] of [[1.02, 6], [2.86, 8], [4.86, 7], [6.7, 6], [10.4, 8]]) tl.fromTo(amp, { a: 0 }, { keyframes: [{ a: -k * .5, duration: .06, ease: 'power2.out' }, { a: k, duration: .1, ease: 'power2.inOut' }, { a: -k * .62, duration: .13, ease: 'sine.inOut' }, { a: k * .34, duration: .15, ease: 'sine.inOut' }, { a: -k * .14, duration: .16, ease: 'sine.inOut' }, { a: 0, duration: .16, ease: 'sine.inOut' }], immediateRender: false }, t);
  // 「愣着干嘛」偷看你一眼；「抄」眼珠又甩回命令上
  const v = ctx.vo('b11b'); tl.to(p.p, { lookX: .04, lookY: 0, duration: .05, ease: 'none' }, v.words[0].t - .1); tl.to(p.p, { lookX: -.78, lookY: -.62, duration: .05, ease: 'none' }, B('copy') - .02); sfx('eye', B('copy') - .02, { gain: -13, pan: .4 });
  sfx('shutter', LK, { align: 'peak', gain: -6 }); // 快门一声：该截图了
  ctx.plate('b11_end', dur - 1 / 60, []);
} });
