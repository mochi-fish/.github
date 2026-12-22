import { scene, CUT } from '../core/film.js'; import { Hud } from '../core/hud.js'; import { BT } from '../core/beats.js';
// 全片一层的二游 HUD。时刻都从节拍表来
const t0 = CUT.b02.start + 1.3; // 登记时配音还没载入，开始时刻只能从 CUT 算
scene({ id: 'hud', start: t0 - .05, end: CUT.b12.end, z: 850, build(ctx) {
  const t1 = BT('b12.black') + .01; const h = new Hud(ctx, { t0, t1 }), E = id => CUT[id].end;
  // 圆环：能量一路攒
  for (const [k, v] of [['b02.sea', 0], ['b02.stars', 3], ['b02.land', 6], ['b03.no1', 11], ['b03.no2', 16], ['b03.beam', 24], ['b04.C', 30], ['b04.snap', 41], ['b05.rice', 46], ['b05.gate', 54], ['b05.drag', 60], ['b05.r1', 71], ['b05.r2', 84], ['b05.r3', 97], ['b06.ready', 100]]) h.ring(BT(k), v);
  h.label(BT('b06.peel') + .4, '上下文', 0); h.hide(BT('b05.fly') - .02, BT('b07.fold'), ['ring']); h.hide(BT('b07.quiz') - .12, BT('b07.ans') - .15, ['ring', 'auto', 'skip']); /* 提问那两秒只剩一条气泡 */ h.ring(BT('b07.ring'), 14, .7).noNum(BT('b07.ring') - .1); h.ring(BT('b08.wave'), 19).ring(BT('b09.open'), 26);
  // AUTO / 跳过
  h.setAuto(BT('b06.auto'), 1, '代写中').setAuto(BT('b07.off'), 0); h.press(BT('b03.skip') + .1); h.hide(BT('b03.skip') - .35, BT('b03.grey') + .1, ['auto']); /* 她跳起来去够「跳过」，旁边那颗让开 */ const sk = ['blip_3', { gain: -14 }]; h.press(BT('b09.skip1'), 'press', '', 3, sk).press(BT('b09.skip2'), 'press', '', 3, sk).press(BT('b09.dead'), 'dead', '不可跳过\n历史只增不删', 3.6, ['error', { gain: -13, lp: 2500 }]); h.hide(BT('b06.cut'), E('b06'), ['skip']); h.hide(BT('b05.fly') + .05, BT('b06.cold'), ['auto', 'skip']); /* 圆环占满全屏那段，画面上只留它 */
  // 底边小字
  h.note(BT('b03.beam') + .1, E('b03') + .02, '※ 示意。阶段按天推进，成长期默认 30 天'); h.note(BT('b04.tag'), E('b04') - .1, '※ 说的是同一条会话；fish-bridge 要手动配，QQ 另装 dsh-onebot-qq'); h.note(BT('b05.tell'), BT('b05.tellOut'), '※ 门自己关的。这一轮有别人的话，它就关', { cps: 40, big: 62 }); h.note(BT('b05.note'), BT('b05.fly'), '※ 桥要手动配好才有这道门，账本建议一起装；只挡工具，她眼前的正文归她自己管');
  h.note(BT('b06.push') + .3, BT('b06.type') - .1, '※ 开关没开时，满了可能由后台替她写'); h.note(BT('b07.fly') + .3, CUT.pa2 ? BT('pa2.slap') + .06 : BT('b07.clap'), '※ 只翻得到这条会话里折起来的'); h.note(BT('b10.sheet'), BT('b10.left') - .1, '※ 只能导进还没开始的新局：设置 → 数据 → 粘贴交接单；天数从第 1 天算'); h.note(BT('b10.tiny'), BT('b10.pull') + .12, '※ 早期版本；有些开关要你自己开；群聊隔离还没做完', { plain: true });
  // 金色熄灭 → 只有片尾那扇新窗里又亮起「上下文 3%」
  h.hide(BT('b10.free') - .1, E('b12') + 1, ['auto', 'skip']); h.hide(BT('b10.free') - .1, BT('b12.tag'), ['ring']); h.hide(BT('b12.shout') - .02, E('b12') + 1, ['ring']); h.ring(BT('b12.tear'), 3, .01).noNum(BT('b12.tear'), false);
  // 深浅底
  for (const [k, v] of [['b02.sea', 'dark'], ['b03.fall', 'light'], ['b03.beam', 'dark'], ['b06.cold', 'light'], ['b07.hush', 'dark'], ['b07.top', 'light'], ['b07.fold', 'dark'], ['b10.free', 'light']]) h.tone(BT(k), v); 
  // set：金页是深底，拍碎了回到白纸；b11 接着用白底
  h.tone(BT('set.lock') - .15, 'dark').tone(BT('set.hit') + .12, 'light');
  // 实测纸（pa1–pa3）：纸上只留字和格子，圆环、AUTO、跳过都收起来
  h.hide(BT('pa1.slap') - .02, BT('b05') - .14, ['ring', 'auto', 'skip']); if (CUT.pa2) h.hide(BT('pa2.slap') - .02, BT('pa2.out') + .3, ['ring', 'auto', 'skip']); if (CUT.pa3) h.hide(BT('pa3.lay') + .2, BT('b10') + .18 /* 幕布盖满了才放回来 */, ['ring', 'auto', 'skip']); for (const [k, v] of [['pa1.slap', 'light'], ['b05', 'dark'], ['pa2.slap', 'light'], ['b08', 'dark'], ['pa3.lay', 'light'], ['b10', 'dark']]) if (CUT[k.split('.')[0]]) h.tone(BT(k), v); h.tones.sort((a, b) => a.T - b.T);
} });
