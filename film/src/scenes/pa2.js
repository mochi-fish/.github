// pa2 实测纸二：只记得两个词，翻得到原话吗。b07 她合上纸带之前拍上来；走的时候纸被抽走，露出 b07 末帧，接 b08 的翻页
// 数：evidence/search/ 的主成绩（带日期时间的语料），种子 101 / 202 / 303，「两个词一起搜」这一类的「第一条就中」。
//   没开 = billion 和 trillion 两臂（逐颗相同）14+10+7=31；打开 = trillion-cjk 臂 21+19+22=62；每份 25 题
//   「数字日期」第一条就中：没开 14+17+16=47，打开 12+11+9=32，共 60。六类合起来看前五条：没开 290，打开 287，共 375（只看第一条是 237 / 269）
import { scene, W, H, CUT } from '../core/film.js'; import { proof } from './proof.js';
const PRE = .4; // 这一场提前这么久登场，叠在 b07 上面（底是透的）；下面的时刻都要加上它
if (CUT.pa2) scene({ id: 'pa2', start: CUT.pa2.start - PRE, end: CUT.pa2.end, build(ctx) {
  const { tl } = ctx, B = n => ctx.b(n) + PRE, pl = ctx.plate('b07_end', PRE - 1 / 60), bg = ctx.el('div.fill', { background: '#CFC8C0', zIndex: 1 }); if (pl) { const i = ctx.el('img.abs', { left: 0, top: 0, width: W, height: H }, bg); i.src = pl.src; } ctx.gsap.set(bg, { autoAlpha: 0 }); tl.set(bg, { autoAlpha: 1 }, PRE - .001);
  const P = proof(ctx, { enter: { t: B('slap'), style: 'slap' }, q: '只记得两个词，翻得到原话吗', sub: '离线测：搜出来第一条就是那句原话才算', heads: ['编的聊天 1', '编的聊天 2', '编的聊天 3'], groups: [25, 25, 25], cx: 668, cw: 664, gridDy: 14, noteY: 774, noteDy: 52, srcY: 886 /* 两行小字和出处都往上提，给字幕让地方 */, her: { x: 1768, h: 372, y: 1026 },
    rows: [{ label: '没开中文检索', small: '和上游 billion-context 一样', smallSize: 34, who: 'other', total: 75, got: [14, 10, 7], t: B('r1'), te: B('r1e'), face: 'deadpan' }, { label: '打开以后', small: 'trillion-context 的开关', smallSize: 34, size: 46, who: 'her', total: 75, got: [21, 19, 22], t: B('r2'), te: B('r2e'), face0: 'focus', face: 'smug' }],
    note: [{ t: B('note'), text: '前五条里有就算，所有题合起来差不多' }, { t: B('note2'), text: '搜日期、号码反而更差：60 题中 32，不开中 47' }] });
  const her = P.her, A = B('ask'), S = B('say');
  // 「你就记得俩词？」：抬眼瞥那行大字，再斜回来看你
  tl.to(her.p, { lookX: -1, lookY: -1, yaw: -.3, duration: .16 }, P.LAND + .6); tl.to(her.p, { lookX: -.1, lookY: 0, yaw: 0, head: 5, duration: .14 }, A - .12); her.face(A - .08, 'annoyed', { lid: .36 }, .08); her.nod(A + .3, .5);
  // 「号码别问我。」：心虚，别过脸去
  her.face(S - .3, 'awkward', {}, .1); tl.to(her.p, { sx: .12, lookX: 0, duration: .07, ease: 'power2.in' }, S - .26); tl.set(her.p, { sx: -.12 }, S - .19); tl.to(her.p, { sx: -1, yaw: -.5, lookX: -1, lookY: -.3, head: -5, duration: .11, ease: 'power2.out' }, S - .19); her.swing(S - .19, 1.1); ctx.sfx('puff', S - .2, { gain: -17 }); tl.to(her.p, { lookX: .7, duration: .1 }, S + 1.9); tl.to(her.p, { lookX: -1, duration: .1 }, S + 2.4); // 整个人转过去，说完偷看一眼，又转回去
  P.pull(B('out'));
} });
