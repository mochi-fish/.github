// b11 安装卡：b10 那块牌子的背面。0.3 秒翻平，然后锁死给人截图。之后只有呆毛和眼珠会动
import { scene, W, H, gsap, clamp, lerp, smooth, CUT } from '../core/film.js';
import { Puppet } from '../core/puppet.js'; import { camera } from '../core/fx.js'; import { WHALE } from '../core/hud.js'; import { footShadow } from '../core/kit.js'; import { write, paper } from './b11_ink.js';
let room = null; try { ({ whiteRoom: room } = await import('./b10_set.js')); } catch { room = null; } // 翻面那几帧背后还是 b10 的白房间
const INK = '#10233F', GREY = '#566677', BLUE = '#2A78D6', L = 88, R = 1832;
const CMD = [['@ssamurias/dsh-fish', 154], ['@mochi-fish/trillion-context', 262], ['@mochi-fish/fish-ledger', 364], ['@mochi-fish/fish-bridge', 466]];
scene({ id: 'b11', ...CUT.b11, bg: '#F4F8FB', build(ctx) {
  const { tl, el, dur, sfx } = ctx, B = ctx.b, LK = B('lock');
  // ———— 背后：b10 末帧的白房间，翻平后藏掉
  const cam = camera(ctx, { zoom: 1.035, cy: 532 }); if (room) room(ctx, cam.el, { floor: 830, gobo: .7 }); tl.set(cam.el, { autoAlpha: 0 }, LK);
  const card = el('div.fill', { zIndex: 5, overflow: 'hidden', background: '#F7FAFD' });
  // ———— 卡面：纸纹、极淡的蓝格、双线框、行间细线
  { const c = ctx.canvas(0, 0, W, H, card), g = c.g; g.scale(c.k, c.k); paper(g, W, H, { a: '#FCFDFE', b: '#F1F6FB', n: 2600 });
    g.lineWidth = 1; for (let x = 30; x < W; x += 31) { g.strokeStyle = `rgba(42,120,214,${.035 + .035 * Math.abs(x / W - .5) * 2})`; g.beginPath(); g.moveTo(x + .5, 30); g.lineTo(x + .5, H - 30); g.stroke(); } for (let y = 30; y < H; y += 31) { g.strokeStyle = 'rgba(42,120,214,.05)'; g.beginPath(); g.moveTo(30, y + .5); g.lineTo(W - 30, y + .5); g.stroke(); }
    g.strokeStyle = '#BBD3EC'; g.lineWidth = 2.5; g.beginPath(); g.roundRect(20, 20, W - 40, H - 40, 20); g.stroke(); g.lineWidth = 1; g.beginPath(); g.roundRect(28, 28, W - 56, H - 56, 14); g.stroke();
    // 第一行的淡蓝底：左边一道实蓝
    const y = CMD[0][1]; const q = g.createLinearGradient(56, 0, W - 56, 0); q.addColorStop(0, '#CFE4FA'); q.addColorStop(.62, '#E0EEFC'); q.addColorStop(1, '#EDF5FD'); g.fillStyle = q; g.beginPath(); g.roundRect(56, y - 53, W - 112, 106, 14); g.fill(); g.strokeStyle = 'rgba(42,120,214,.28)'; g.lineWidth = 1.5; g.stroke(); g.fillStyle = BLUE; g.beginPath(); g.roundRect(56, y - 53, 11, 106, [14, 0, 0, 14]); g.fill();
    g.strokeStyle = 'rgba(42,120,214,.20)'; g.lineWidth = 1.5; for (const [x0, x1, yy] of [[L, R, 313], [L, 1226, 415], [L, R, 520], [L, 1330, 660]]) { g.beginPath(); g.moveTo(x0, yy); g.lineTo(x1, yy); g.stroke(); }
    // 底边：一条细线，中间让给字幕
    g.strokeStyle = 'rgba(42,120,214,.34)'; for (const [a, b] of [[L, 640], [1280, R]]) { g.beginPath(); g.moveTo(a, 966); g.lineTo(b, 966); g.stroke(); } }
  // ———— 命令
  const mono = (html, x, y, s, st = {}, p = card) => el('div.abs.mono', { left: x, top: y - s * .7, fontSize: s, lineHeight: s * 1.4 + 'px', whiteSpace: 'pre', fontVariantLigatures: 'none', fontWeight: 500, color: GREY, letterSpacing: '-.04em', ...st }, p, html);
  for (const [i, [n, y]] of CMD.entries()) mono(`dsh plugin --profile <span style="color:#2A6BD0;font-weight:700">&lt;名字&gt;</span> add <span style="font-weight:800;color:${i ? INK : '#0B3F86'}">${n}</span>`, L, y, 36.5);
  mono(`<span style="font-weight:800;color:${INK}">vrc-body</span>　<span class="sans" style="font-weight:700;color:#5F7185;letter-spacing:.02em">见仓库</span>`, L, 572, 36.5);
  // ———— 蜡笔批注（全都一次写好）
  const ink = ctx.canvas(1120, 90, 800, 440, card), ik = (s, x, y, size, o = {}) => write(ink, s, { x: x - 1120, y: y - 90, size, grit: .55, ...o }); ink.g.scale(ink.k, ink.k);
  ik('她是谁', 1176, 110, 86, { seed: 3, weight: 1.05 }); ik('←', 1452, 124, 60, { seed: 4, weight: 1.15 }); ik('先装这个', 1530, 118, 72, { seed: 5, weight: 1.05 });
  ik('她怎么记', 1336, 230, 62, { seed: 6 }); ik('开关自己开', 1612, 239, 45, { seed: 7, weight: 1.1 });
  ik('账本', 1222, 337, 50, { seed: 8 }); ik('桥', 1222, 439, 50, { seed: 9, lines: [[[[1342, 328], [1363, 336], [1367, 380], [1369, 402], [1392, 415], [1369, 428], [1366, 452], [1363, 494], [1340, 503]].map(([x, y]) => [x - 1120, y - 90]), 6]] });
  mono('fish-sessionless', 1412, 352, 33, { fontWeight: 800, color: INK, letterSpacing: '-.05em' }); ik('她住哪', 1716, 322, 51, { seed: 10, gap: -.08 });
  ik('两个都要手动配，', 1412, 392, 42, { seed: 11, weight: 1.08 }); ik('QQ 另装', 1412, 447, 42, { seed: 12, weight: 1.08 }); mono('dsh-onebot-qq', 1590, 469, 33, { fontWeight: 800, color: INK, letterSpacing: '-.05em' });
  const ink2 = ctx.canvas(440, 520, 960, 150, card), i2 = (s, x, y, size, o) => write(ink2, s, { x: x - 440, y: y - 520, size, grit: .55, ...o }); ink2.g.scale(ink2.k, ink2.k); i2('她的身体', 500, 538, 62, { seed: 13 }); i2('先读风险说明', 772, 548, 46, { seed: 14, weight: 1.1 }); i2('要 Windows + WSL + N 卡 + 装好骨架的 Avatar', 502, 606, 40, { seed: 15, weight: 1.12 });
  // ———— GitHub：组织名 + 橘猫
  ctx.svg(WHALE(132), { left: L - 4 + 'px', top: '748px' }, card); mono('GitHub:', 238, 716, 42, { fontWeight: 800, color: BLUE, letterSpacing: '0' }); mono('mochi-fish', 232, 806, 124, { fontWeight: 800, color: INK, letterSpacing: '-.055em' }); el('div.abs.sans', { left: 226, top: 880, fontSize: 48, lineHeight: '64px', fontWeight: 700, color: '#44586C', whiteSpace: 'nowrap' }, card, '（麻薯鱼）');
  // 两行装前须知：跟在「GitHub:」右边那块空白里，左边一道细蓝杠隔开
  { el('div.abs', { left: 538, top: 673, width: 5, height: 70, borderRadius: 3, background: 'rgba(42,120,214,.55)' }, card); const nb = s => `<span style="color:#2A6BD0;font-weight:800">${s}</span>`, k = s => `<span style="color:#1F3A57;font-weight:800">${s}</span>`; for (const [i, h] of [`Windows 找不到 ${k('dsh')}，用 README 里带完整路径的那行`, `${nb('&lt;名字&gt;')} 桌面版填 ${k('desktop')}；装完${k('重启 DSH')} → 设置 → 大肥鱼`].entries()) el('div.abs.sans', { left: 560, top: 667 + i * 40, fontSize: 30, lineHeight: '40px', fontWeight: 700, color: '#44586C', whiteSpace: 'nowrap', letterSpacing: '-.01em' }, card, h); }
  const still = p => { Object.assign(p.p, { life: 0, tailAmp: 0, hairAmp: 0, ahoAmp: 0 }); p.stare(-1, dur + 1); return p; };
  footShadow(ctx, 1096, 916, 330, { parent: card, z: 2, op: .26, color: '40,74,120' }); const cat = still(new Puppet(ctx, { pose: 'catflop', x: 1090, y: 950, h: 400, parent: card, z: 3, talk: false, seed: 4 })); Object.assign(cat.fx, { rr: 1, rg: 1, rb: 1, ra: .3, rx: -.006, ry: .008 });
  // ———— 她：抱着抱枕坐在右下，眼睛瞟着命令
  footShadow(ctx, 1640, 940, 520, { parent: card, z: 2, op: .3, color: '40,74,120' }); const SD = 7 * 2.39, amp = { a: 0 }; let p = null; /* 呆毛单独摆：life 压到几乎没有，只把 ahoAmp 反解出来 */ ctx.draw(t => { if (!p) return; const q = Math.sin(t * 6.2832 * .41 + SD) * 4 * p.p.life; p.p.ahoAmp = Math.abs(q) > 1e-4 ? amp.a / q : 0; });
  p = still(new Puppet(ctx, { pose: 'tv', face: 'deadpan', x: 1636, y: 962, h: 526, parent: card, z: 4, seed: 7 })); p.p.life = .01; p.p.hairAmp = p.p.tailAmp = 1; Object.assign(p.fx, { rr: 1, rg: 1, rb: 1, ra: .45, rx: -.006, ry: .009 }); Object.assign(p.p, { lookX: -.72, lookY: -.55, yaw: -.12 });
  for (const [t, k] of [[LK, 8], [1.02, 6], [2.86, 8], [4.86, 7]]) tl.fromTo(amp, { a: 0 }, { keyframes: [{ a: -k * .5, duration: .06, ease: 'power2.out' }, { a: k, duration: .1, ease: 'power2.inOut' }, { a: -k * .62, duration: .13, ease: 'sine.inOut' }, { a: k * .34, duration: .15, ease: 'sine.inOut' }, { a: -k * .14, duration: .16, ease: 'sine.inOut' }, { a: 0, duration: .16, ease: 'sine.inOut' }], immediateRender: false }, t);
  // 「愣着干嘛」偷看你一眼；「抄」眼珠又甩回命令上
  const v = ctx.vo('b11b'); tl.to(p.p, { lookX: .04, lookY: 0, duration: .05, ease: 'none' }, v.words[0].t - .1); tl.to(p.p, { lookX: -.78, lookY: -.62, duration: .05, ease: 'none' }, B('copy') - .02); sfx('eye', B('copy') - .02, { gain: -13, pan: .4 });
  // ———— 底行
  const small = (html, st) => el('div.abs.sans', { top: 975, fontSize: 25, lineHeight: '33px', fontWeight: 700, color: '#51667A', whiteSpace: 'nowrap', ...st }, card, html); small('早期版本；有些开关要你自己开；<br>群聊隔离还没做完', { left: L }); small('角色「大肥鱼」© ZipZipPipe（B 站）· CC BY-NC-SA 4.0<br>有改编；本片同协议', { right: W - R, textAlign: 'right', fontSize: 23 });
  // ———— 翻面：接 b10 那根竖线，绕竖轴转到正，过一点点，咔地压平
  const sheen = el('div.fill', { zIndex: 9, background: 'linear-gradient(100deg, rgba(255,255,255,0) 34%, rgba(255,255,255,.85) 48%, rgba(180,210,240,.35) 53%, rgba(255,255,255,0) 66%)' }, card), shade = el('div.fill', { zIndex: 10, background: '#16304F' }, card), f = { a: -89.6, s: 1.09 };
  tl.to(f, { a: 3.2, duration: LK - .11, ease: 'power2.out' }, 0); tl.to(f, { a: 0, duration: .1, ease: 'power2.inOut' }, LK - .11); tl.to(f, { s: 1.035, duration: LK - .09, ease: 'power2.out' }, 0); tl.to(f, { s: 1, duration: .08, ease: 'power3.in' }, LK - .09); tl.fromTo(sheen, { xPercent: -70 }, { xPercent: 75, duration: LK, ease: 'power1.out' }, 0); tl.set([sheen, shade], { autoAlpha: 0 }, LK);
  ctx.draw(t => { if (t >= LK) { card.style.transform = ''; card.style.boxShadow = ''; return; } card.style.transform = `perspective(2600px) scale(${f.s}) rotateY(${f.a}deg)`; card.style.boxShadow = '0 30px 90px rgba(20,44,80,.35)'; shade.style.opacity = .34 * (1 - Math.cos(f.a * Math.PI / 180)); }); ctx.mb(0, .15, 6, .6);
  ctx.hit(LK, { shake: 5, dur: .16 }); sfx('page_big_2', .12, { align: 'peak', gain: -5 }); sfx('stamp', LK - .01, { gain: -4 }); sfx('shutter', LK + .06, { align: 'peak', gain: -6 }); // 快门一声：该截图了
  ctx.plate('b11_end', dur - 1 / 60, []);
} });
