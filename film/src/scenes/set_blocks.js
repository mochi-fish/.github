// 四个仓库 = 四块积木：图标、积木、金色版图标。set（不用全装）和 b11（安装卡）共用，长相只在这里定
import { DPR, clamp, hash } from '../core/film.js'; import { isoCube } from '../core/fx.js'; import { write } from './b11_ink.js';
const TAU = Math.PI * 2, mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.round(w); c.height = Math.round(h); return [c, c.getContext('2d')]; };
const IDLE = new Image(); IDLE.src = '/assets/poses/idle.webp'; await IDLE.decode();
/** 牌面颜色 [正面上, 正面下, 顶面, 侧面]，都是她身上的颜色 */
export const KIT = {
  dsh: { name: 'dsh-fish', role: '她是谁', c: ['#4B8DEB', '#2A6BD0', '#86B7F6', '#1D4F9F'], solo: true },
  home: { name: 'fish-sessionless', role: '她住哪', c: ['#2FBFC2', '#1597A3', '#7DE0DE', '#0F6E7A'], solo: false },
  memo: { name: 'trillion-context', role: '她怎么记', c: ['#4FC3F7', '#2098DC', '#A5E3FD', '#1670AB'], solo: true },
  body: { name: 'vrc-body', role: '她的身体', c: ['#41598F', '#263C70', '#7D92C2', '#182A54'], solo: false } /* 独立程序；实测只到协议这一层，没连真 VRChat，不亮「单独装就能用」 */,
};
export const KEYS = ['dsh', 'home', 'memo', 'body'];
// ———— 图标：500×500，彩色平涂
const S = 500, IC = {};
const draw = {
  // 她的头像：真的她（呆毛、猫耳、鳍耳都在），五官照人偶那套比例点上去
  dsh(g) { const x0 = .185, y0 = .045, w = .63, k = S / w; g.save(); g.beginPath(); g.moveTo(0, 0); g.lineTo(S, 0); g.lineTo(S, S * .80); g.quadraticCurveTo(S * .5, S * 1.0, 0, S * .80); g.fill('nonzero'); g.globalCompositeOperation = 'source-in'; g.drawImage(IDLE, x0 * 2048, y0 * 2048, w * 2048, w * 2048, 0, 0, S, S); g.restore(); const cx = (.4989 - x0) * k, cy = (.407 - y0) * k, D = .175 * k; g.fillStyle = '#1B1B22'; for (const s of [-1, 1]) { const ex = cx + s * .355 * D, ey = cy - .28 * D; g.beginPath(); g.roundRect(ex - .085 * D, ey - .2 * D, .17 * D, .4 * D, .085 * D); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(ex + .02 * D, ey - .1 * D, .036 * D, .046 * D, 0, 0, 7); g.fill(); g.fillStyle = '#1B1B22'; } g.strokeStyle = '#C46A74'; g.lineWidth = .032 * D; g.lineCap = 'round'; g.beginPath(); g.moveTo(cx - .05 * D, cy + .1 * D); g.lineTo(cx + .05 * D, cy + .1 * D); g.stroke(); },
  // 小房子：门开着一条缝，里头亮着灯
  home(g) { g.lineJoin = 'round'; const P = (p, f) => { g.fillStyle = f; g.beginPath(); p.forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](...q)); g.closePath(); g.fill(); }; P([[352, 92], [404, 92], [404, 190], [352, 150]], '#24407C'); g.fillStyle = '#FFFFFF'; g.fillRect(96, 218, 308, 232); g.fillStyle = '#D5E6F8'; g.fillRect(96, 218, 308, 30); P([[250, 48], [462, 236], [462, 262], [430, 262], [250, 104], [70, 262], [38, 262], [38, 236]], '#2B4A8E'); P([[250, 48], [462, 236], [250, 74], [38, 236]], '#4F86DE'); g.fillStyle = '#FFD884'; g.beginPath(); g.moveTo(194, 450); g.lineTo(194, 330); g.arc(250, 330, 56, Math.PI, 0); g.lineTo(306, 450); g.fill(); P([[194, 322], [204, 292], [226, 274], [262, 296], [262, 462], [194, 450]], '#2F74D8'); g.fillStyle = '#FFD884'; g.beginPath(); g.arc(247, 380, 7.5, 0, 7); g.fill(); g.fillStyle = '#BFE3FA'; for (const x of [122, 326]) { g.beginPath(); g.roundRect(x, 300, 52, 56, 8); g.fill(); } g.strokeStyle = '#2B4A8E'; g.lineWidth = 7; for (const x of [122, 326]) { g.beginPath(); g.roundRect(x, 300, 52, 56, 8); g.moveTo(x + 26, 300); g.lineTo(x + 26, 356); g.stroke(); } g.beginPath(); g.moveTo(80, 452); g.lineTo(420, 452); g.stroke(); },
  // 叠好的方块：b07 里她折的那种
  memo(g) { const s = 104, c = Math.cos(Math.PI / 6) * s, o = { edge: 'rgba(255,255,255,.95)' }; isoCube(g, 250 - c, 336, s, o); isoCube(g, 250 + c, 336, s, { ...o, top: '#7BE0F8', left: '#46C8F0', right: '#2AA0DE' }); isoCube(g, 250, 336 - s * 1.5, s, { ...o, top: '#C6F3FF', left: '#5FD2F4', right: '#2E9FE0' }); g.strokeStyle = 'rgba(255,255,255,.9)'; g.lineWidth = 9; g.lineCap = 'round'; for (const [x, y, n] of [[250 - c * 1.5, 336 + s * .28, 2], [250 - c * .5, 336 - s * 1.22, 3]]) for (let i = 0; i < n; i++) { g.beginPath(); g.moveTo(x - 26, y - 13 + i * 24); g.lineTo(x + (i === n - 1 ? 4 : 26), y + (i === n - 1 ? 2 : 13) + i * 24); g.stroke(); } },
  // 站着的人影：只有轮廓，脚下一个圈
  body(g) { const [c, q] = mk(S, S), h = 440, k = h / .87, y0 = 20 - .064 * k, x0 = 250 - .47 * k; q.drawImage(IDLE, x0, y0, k, k); q.globalCompositeOperation = 'source-in'; const G = q.createLinearGradient(0, 20, 0, 460); G.addColorStop(0, '#9FDDFB'); G.addColorStop(1, '#4DA9EE'); q.fillStyle = G; q.fillRect(0, 0, S, S); q.globalAlpha = .42; q.globalCompositeOperation = 'source-atop'; q.drawImage(IDLE, x0, y0, k, k); g.strokeStyle = '#7CC9F5'; g.lineWidth = 12; g.beginPath(); g.ellipse(262, 452, 170, 32, 0, 0, TAU); g.stroke(); g.drawImage(c, 0, 0); g.strokeStyle = '#7CC9F5'; g.lineCap = 'round'; for (const s of [-1, 1]) for (const r of [196, 236]) { g.beginPath(); const a = s > 0 ? 0 : Math.PI; g.arc(258, 240, r, a - .3, a + .3); g.stroke(); } },
};
/** 贴纸：彩色图标 + 一圈白边。gold=1 时整张烫成金色 */
export function icon(key, gold = 0) { const id = key + gold; if (IC[id]) return IC[id]; const [a, ga] = mk(S, S); draw[key](ga); const P = 24, [c, g] = mk(S + P * 2, S + P * 2); const [m, gm] = mk(S, S); gm.drawImage(a, 0, 0); gm.globalCompositeOperation = 'source-in'; gm.fillStyle = gold ? '#FFF0BE' : '#fff'; gm.fillRect(0, 0, S, S); const e = gold ? 8 : 15; for (let i = 0; i < 36; i++) g.drawImage(m, P + Math.cos(i / 36 * TAU) * e, P + Math.sin(i / 36 * TAU) * e); g.drawImage(a, P, P);
  if (gold) { const d = g.getImageData(0, 0, c.width, c.height), q = d.data, R = [[0, 58, 30, 4], [.22, 122, 72, 14], [.45, 214, 150, 46], [.68, 250, 206, 104], [1, 255, 247, 214]]; for (let i = 0; i < q.length; i += 4) { if (!q[i + 3]) continue; const l = clamp((q[i] * .3 + q[i + 1] * .55 + q[i + 2] * .15) / 255); let j = 0; while (j < R.length - 2 && l > R[j + 1][0]) j++; const u = clamp((l - R[j][0]) / (R[j + 1][0] - R[j][0])); for (let n = 0; n < 3; n++) q[i + n] = R[j][n + 1] + (R[j + 1][n + 1] - R[j][n + 1]) * u; } g.putImageData(d, 0, 0); } return IC[id] = c; }
export const drawIcon = (g, key, x, y, s, gold = 0) => { const c = icon(key, gold), k = s / S; g.imageSmoothingQuality = 'high'; g.drawImage(c, x - c.width * k / 2, y - c.height * k / 2, c.width * k, c.height * k); };
/** 一块积木，(x,y)=正面底边中点，s=正面宽。word=底下写不写「她是谁」 */
export const BH = 1.1; // 正面高 / 宽
export function drawBlock(g, key, x, y, s, { word = true } = {}) {
  const K = KIT[key], h = s * (word ? BH : 1), X = x - s / 2, Y = y - h, dx = s * .085, dy = s * .075, r = s * .075; g.save(); g.lineJoin = 'round';
  const poly = (p, f) => { g.fillStyle = g.strokeStyle = f; g.lineWidth = s * .02; g.beginPath(); p.forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](...q)); g.closePath(); g.fill(); g.stroke(); };
  poly([[X + r * .5, Y + s * .02], [X + dx, Y - dy], [X + s + dx - s * .01, Y - dy], [X + s - r * .4, Y + s * .02]], K.c[2]); poly([[X + s - s * .02, Y + r * .5], [X + s + dx, Y - dy], [X + s + dx, y - dy - s * .02], [X + s - s * .02, y - r * .5]], K.c[3]);
  for (const u of [.3, .74]) { const cx = X + s * u + dx * .5, cy = Y - dy * .5, rx = s * .105, ry = s * .034, t = s * .062; g.fillStyle = K.c[1]; g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, Math.PI); g.lineTo(cx - rx, cy - t); g.lineTo(cx + rx, cy - t); g.lineTo(cx + rx, cy); g.fill(); g.fillStyle = K.c[2]; g.beginPath(); g.ellipse(cx, cy - t, rx, ry, 0, 0, TAU); g.fill(); g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = s * .008; g.stroke(); }
  const q = g.createLinearGradient(0, Y, 0, y); q.addColorStop(0, K.c[0]); q.addColorStop(1, K.c[1]); g.fillStyle = q; g.beginPath(); g.roundRect(X, Y, s, h, r); g.fill(); g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = s * .012; g.beginPath(); g.roundRect(X + s * .022, Y + s * .022, s * .956, h - s * .044, r * .8); g.stroke();
  drawIcon(g, key, x, Y + s * (word ? .425 : .5), s * (word ? .7 : .8)); g.restore(); }
/** 做成一张能到处摆的元素：原点 = 底边中点。原图按 s0 画，用 scale 缩放 */
export const S0 = 300;
export function block(ctx, key, { parent, z = 10, word = true, s = S0 } = {}) {
  const box = ctx.el('div.abs', { left: 0, top: 0, width: 0, height: 0, zIndex: z, transformOrigin: '0 0' }, parent), w = s * 1.3, h = s * 1.4, C = ctx.canvas(-w / 2, -h + s * .04, w, h, box), g = C.g; g.scale(C.k, C.k); drawBlock(g, key, w / 2, h - s * .04, s, { word });
  if (word) { const r = KIT[key].role, z0 = s * (r.length > 3 ? .222 : .25); write(C, r, { x: w / 2 - r.length * z0 * .98 / 2, y: h - s * .04 - s * .085 - z0, size: z0, color: '#fff', seed: 3 + r.length, grit: .35, weight: 1.12, wobble: .7 }); }
  return { el: box, key, C };
}
/** 小灯：on 0–1。绿 = 单独装就能用；空心虚圈 = 要配着用 */
export function lamp(g, x, y, r, on = 1) { g.save(); if (on > .01) { g.globalAlpha = on; const q = g.createRadialGradient(x, y, r * .3, x, y, r * 2.3); q.addColorStop(0, 'rgba(34,190,98,.5)'); q.addColorStop(1, 'rgba(34,190,98,0)'); g.fillStyle = q; g.beginPath(); g.arc(x, y, r * 2.3, 0, 7); g.fill(); g.fillStyle = '#18A957'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = r * .22; g.beginPath(); g.arc(x, y, r * 1.08, 0, 7); g.stroke(); g.fillStyle = 'rgba(255,255,255,.75)'; g.beginPath(); g.ellipse(x - r * .3, y - r * .36, r * .3, r * .2, -.6, 0, 7); g.fill(); } g.restore(); }
export function hollow(g, x, y, r) { g.save(); g.strokeStyle = '#7C90A5'; g.lineWidth = r * .3; g.setLineDash([r * .7, r * .5]); g.beginPath(); g.arc(x, y, r * .9, 0, 7); g.stroke(); g.restore(); }
