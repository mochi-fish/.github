// 这部片子的公用部件：气泡、仓库牌组、三次飞扑、脸部特写、长纸带、秒表圈、输入框、打光。规矩见 script/FINAL.md
import { gsap, W, H, DPR, clamp, lerp, smooth, hash, rng, noise1, img } from './film.js';
import { Puppet } from './puppet.js'; import { gold } from './gold.js'; import { crayon, crayonLine } from './crayon.js'; import { repoTag } from './hud.js'; import { split } from './fx.js';
const TAU = Math.PI * 2;
export const BLUE = '#2A78D6', ORANGE = '#EB6834', CRAYON = '#2A6BD0';

// ==================== 气泡 ====================
/** 主人（蓝，从右来）/ 别人（橙，从左来，带头像和昵称）。x,y = 左上角；给 right 则按右边对齐。
 *  b.in(t) 弹出；b.out(t)；b.chars() 拆字拿来单独做动画；b.el 可随便 tween；b.w b.h 实测尺寸 */
export function bubble(ctx, who, html, { x = 0, y = 0, right = null, font = 60, width = null, parent = ctx.root, z = 20, name = '', tone = 'dark', flat = false, sfx = null } = {}) { // tone：昵称落在深底还是浅底上
  const me = who === 'me'; const el = ctx.el('div.abs', { left: x, top: y, zIndex: z, transformOrigin: me ? '100% 100%' : '0% 100%', width: width || 'max-content' }, parent);
  if (name) { const n = ctx.el('div.sans', { display: 'flex', alignItems: 'center', gap: '14px', fontSize: Math.max(28, font * .5), lineHeight: 1.3, fontWeight: 700, margin: '0 0 12px 4px', color: tone === 'light' ? '#8A4B2C' : '#FBE9DE', whiteSpace: 'nowrap', textShadow: tone === 'light' ? 'none' : '0 1px 6px rgba(0,0,0,.45)' }, el); const a = ctx.el('div', { width: font * .82, height: font * .82, borderRadius: '50%', background: '#F4A47E', position: 'relative', overflow: 'hidden', flex: 'none' }, n); ctx.svg('<svg viewBox="0 0 64 64" width="100%" height="100%"><circle cx="32" cy="25" r="11" fill="#fff"/><path d="M10 64c1-18 11-25 22-25s21 7 22 25z" fill="#fff"/></svg>', { left: 0, top: 0 }, a); ctx.el('span', {}, n, name); }
  const b = ctx.el('div.sans', { fontSize: font, lineHeight: 1.38, fontWeight: 700, color: '#fff', padding: `${font * .36}px ${font * .62}px`, borderRadius: me ? `${font * .7}px ${font * .7}px ${font * .16}px ${font * .7}px` : `${font * .7}px ${font * .7}px ${font * .7}px ${font * .16}px`, background: me ? (flat ? BLUE : 'linear-gradient(168deg,#4B97EE 0%,#2A78D6 42%,#1E62B8 100%)') : (flat ? ORANGE : 'linear-gradient(168deg,#F78A57 0%,#EB6834 45%,#CC4F1E 100%)'), boxShadow: 'inset 0 3px 0 rgba(255,255,255,.28), 0 16px 40px rgba(8,20,46,.28)', width: 'fit-content', position: 'relative', whiteSpace: width ? 'normal' : 'nowrap' }, el, html);
  const w = el.offsetWidth, h = el.offsetHeight; if (right != null) el.style.left = right - w + 'px'; let cs = null;
  return { el, b, w, h, me, chars: () => cs ||= split(b),
    in(t, { d = .42, from = null, s = true } = {}) { const f = from || { x: me ? 90 : -90, y: 46, scale: .55, rotation: me ? 5 : -5 }; ctx.tl.fromTo(el, { autoAlpha: 0 }, { autoAlpha: 1, duration: .05, immediateRender: true }, t); ctx.tl.fromTo(el, f, { x: 0, y: 0, scale: 1, rotation: 0, duration: d, ease: 'back.out(1.7)', immediateRender: false }, t); if (s) ctx.sfx(sfx || (me ? 'msgout' : 'msgin'), t, { gain: -5, pan: me ? .3 : -.3 }); return this; },
    out(t, { d = .22, to = null } = {}) { ctx.tl.to(el, { ...(to || { x: me ? 240 : -240, scale: .7, autoAlpha: 0 }), duration: d, ease: 'power3.in' }, t); ctx.tl.set(el, { autoAlpha: 0 }, t + d); return this; } };
}

// ==================== 仓库牌组 ====================
/** 左下角的「收拾完一块」：划掉的金字 + 她的蜡笔字 + 仓库牌 + 她是谁/她住哪… 四次长得一模一样。
 *  gold/word 传 null 就不画那一行（镜头里已经有了）。y=牌子的上沿。dark=深底（蜡笔提亮） */
export function repoCard(ctx, key, { t, out, gold: g = null, word = null, x = 232, y = 715, big = 1, parent = ctx.root, z = 40, dark = false, sfx = true } = {}) {
  const col = dark ? '#7CC0FF' : CRAYON; const box = ctx.el('div.abs', { left: 0, top: 0, width: 0, height: 0, zIndex: z }, parent); let T = t; const r = { box };
  if (g) { r.gold = gold(ctx, g, { x: x + 4, y: y - 118 * big, size: 68 * big, parent: box, glow: .3 }); r.gold.in(T, { stagger: .012, dur: .2, sfx: null, sheen: false, spark: false }); r.strike = crayonLine(ctx, [[x - 16, y - 70 * big], [x + r.gold.w * .5, y - 82 * big], [x + r.gold.w + 26, y - 74 * big]], T + .16, { w: 15 * big, d: .16, color: col, parent: box, z: 3 }); if (word) r.word = crayon(ctx, word, T + .34, { x: x + r.gold.w + 56, y: y - 132 * big, size: 100 * big, color: col, parent: box, z: 3, speed: 9 }); T += .5; }
  r.tag = repoTag(ctx, key, { x, y, scale: big, parent: box, z: 2 }); r.tag.in(T); r.role = crayon(ctx, r.tag.role, T + .3, { x: x + r.tag.w * big + 40, y: y + 14 * big, size: 112 * big, color: col, parent: box, z: 3, speed: 9 });
  if (out != null) { ctx.tl.to(box, { x: -1500, duration: .3, ease: 'power3.in' }, out); ctx.tl.set(box, { autoAlpha: 0 }, out + .3); if (sfx) ctx.sfx('swish_2', out + .12, { gain: -7 }); } r.tIn = T; return r;
}

// ==================== 三次飞扑（b02 / b09 / b10，同一条轨迹） ====================
/** 她从画面左外「飞扑」过来，整个人糊在 (x,y)（脚底坐标，同 Puppet）上。t0 起飞，t1 落地 */
export function leapOn(ctx, p, { t0, t1, x, y, sfx = 'thud', shake = 16 }) {
  const { tl } = ctx; p.pose(t0, 'leap', { pop: 0, face: 'shock' }); tl.set(p.p, { x: x - 1650, y: y - 330, rot: -26, sx: 1.22, sy: .84, op: 1 }, t0); tl.to(p.p, { x, duration: t1 - t0, ease: 'power1.in' }, t0); tl.to(p.p, { y, duration: t1 - t0, ease: 'power2.in' }, t0); tl.to(p.p, { rot: 0, duration: t1 - t0, ease: 'power2.in' }, t0); tl.to(p.p, { sx: 1, sy: 1, duration: .5, ease: 'elastic.out(1.1,.4)' }, t1); p.squash(t1, 1.7); p.swing(t1, 1.5); ctx.mb(t0, t1 + .02, 10, .7); ctx.hit(t1, { shake, zoom: .035 }); ctx.sfx('whoosh', t1, { gain: -4, align: 'peak', pan: -.3 }); if (sfx) ctx.sfx(sfx, t1, { gain: -1 }); return p;
}
/** 往右缘推近。beats=[a,b] 两下顿挫（b02、b10）；slow=[t,d] 一下慢推（b09）。(x,y) 是要看的那个角，z 是最终放大；镜头之前动过就传 from:{cx,cy,z} */
export function pushRight(ctx, cam, { x, y, z = 2.1, beats = null, slow = null, from = null }) {
  const { tl } = ctx; if (slow) tl.to(cam.p, { cx: x, cy: y, z, duration: slow[1], ease: 'sine.inOut' }, slow[0]); else { const [a, b] = beats; tl.to(cam.p, { cx: lerp((from || cam.p).cx, x, .58), cy: lerp((from || cam.p).cy, y, .58), z: lerp((from || cam.p).z, z, .5), duration: .13, ease: 'power4.out' }, a); tl.to(cam.p, { cx: x, cy: y, z, duration: .15, ease: 'power4.out' }, b); ctx.hit(a, { shake: 9 }); ctx.hit(b, { shake: 14 }); }
}

// ==================== 脸部特写（b01 / b07 / b10 / b12 同一个构图） ====================
/** 左边 55% 是她的脸。返回高清木偶：p.p.lookX 1=瞟右边的字 0=盯镜头。x 可整体挪 */
export function faceShot(ctx, { face = 'annoyed', x = 545, y = 2060, h = 2380, parent = ctx.root, z = 5, seed = 2, pose = 'crossed', talk = true, only = null } = {}) { return new Puppet(ctx, { pose, hi: true, face, x, y, h, crop: [.06, 0, .94, .64], parent, z, seed, talk, only }); }

const PI = await (await fetch('/data/poses.json')).json();
/** 取景器：让 part（eyes 两眼中点 | mouth 嘴 | face 脸心 | hand…用 [qx,qy] 图内坐标）落在屏幕 (X,Y)，两眼间距 = eyes 像素。
 *  返回 {x,y,h,crop}，直接摊进 new Puppet(ctx,{pose,hi:true,...closeUp('crossed','eyes',300,400,320,[0,0,630,1080])})。view=能看见的屏幕矩形，用来裁掉看不见的部分（省渲染，别忘了给） */
export function closeUp(pose, part, X, Y, eyes, view = null, flip = false) { const r = PI[pose], S = eyes / (.71 * r.D); let q; if (Array.isArray(part)) q = part; else { const [fx, fy, ang] = r.face, dy = { eyes: -.28, mouth: .15, face: -.08, blush: 0 }[part], a = ang * Math.PI / 180; q = [fx - Math.sin(a) * dy * r.D, fy + Math.cos(a) * dy * r.D]; } const x = X - (flip ? -1 : 1) * (q[0] - .5) * S, y = Y + (.925 - q[1]) * S; const o = { x, y, h: S }; if (view) { const m = 60, a = (view[0] - m - x) / S, b = (view[2] + m - x) / S; o.crop = [(flip ? -b : a) + .5, (view[1] - m - y) / S + .925, (flip ? -a : b) + .5, (view[3] + m - y) / S + .925].map(v => clamp(v)); } return o; }
/** 图内坐标 (qx,qy) 现在在屏幕哪里（静止姿态，不算呼吸摆动）。特效要贴着她的手、嘴、尾巴尖时用 */
export const spot = (p, qx, qy) => { const S = p.h * p.p.scale; return [p.p.x + (qx - .5) * S * p.p.sx * (p.flip ? -1 : 1), p.p.y + (qy - .925) * S * p.p.sy]; };

// ==================== 打光 ====================
const LIGHT = { off: [1, 1, 1, 0, 0, 0, 0, 0, 0], sea: [.90, 1.0, 1.08, .62, .93, 1, .55, .004, .014], gold: [1.06, 1.0, .90, 1, .86, .5, .7, .010, .010], cold: [.93, .97, 1.0, .85, .93, 1, .35, 0, .012], night: [.62, .72, .95, .5, .78, 1, .5, -.010, .012], lamp: [1.05, .95, .82, 1, .8, .48, .65, .013, .004], paper: [1, 1, 1, 1, 1, 1, 0, 0, 0] };
/** 按场景给她染色 + 边缘光。light(p,'sea') 立即；light(p,'gold',ctx,t,d) 过渡。rx/ry 正负决定光从哪边来，可再手调 p.fx */
export function light(p, name, ctx = null, t = 0, d = .3) { const [tr, tg, tb, rr, rg, rb, ra, rx, ry] = LIGHT[name]; const v = { tr, tg, tb, rr, rg, rb, ra, rx, ry }; if (ctx) ctx.tl.to(p.fx, { ...v, duration: d, ease: 'power2.out' }, t); else Object.assign(p.fx, v); return p; }
/** 脚下接触阴影（椭圆）。跟着人走就把 el 的 x 一起 tween */
export function footShadow(ctx, x, y, w = 420, { op = .38, color = '8,18,40', parent = ctx.root, z = '' } = {}) { const h = w * .2; return ctx.el('div.abs', { left: x - w / 2, top: y - h / 2, width: w, height: h, zIndex: z, opacity: op, background: `radial-gradient(closest-side, rgba(${color},1), rgba(${color},.55) 45%, rgba(${color},0))` }, parent); }

// ==================== 秒表刻度圈（b08 收尾 → b09 开头） ====================
/** 60 根刻度。lit 0–1 亮到哪；gold 0–1 镀金程度；在 ctx.draw 里对着画布 g 调用 */
export function tickRing(g, { cx = 960, cy = 560, r = 330, n = 60, lit = 1, gold: au = 0, alpha = 1, w = 5, rot = 0 } = {}) {
  g.save(); g.translate(cx, cy); g.rotate(rot); g.lineCap = 'round'; for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + i / n * TAU, on = i / n < lit, big = i % 5 === 0, L = big ? 40 : 22; const c = [lerp(190, 255, au), lerp(226, 214, au), lerp(255, 120, au)]; g.globalAlpha = alpha * (on ? 1 : .22); g.strokeStyle = `rgb(${c.map(Math.round)})`; g.lineWidth = big ? w * 1.35 : w * .8; g.beginPath(); g.moveTo(Math.cos(a) * r, Math.sin(a) * r); g.lineTo(Math.cos(a) * (r + L), Math.sin(a) * (r + L)); g.stroke(); } g.restore();
}

// ==================== 主人的输入框 ====================
/** 画面下方的输入条：bar.in(t) bar.type(t,'倒回去',{cps}) bar.erase(t,{cps,left}) bar.send(t) bar.out(t)。cx 居中，y 上沿 */
export function typeBar(ctx, { cx = 960, y = 800, w = 980, h = 104, skin = 'light', font = 54, hint = '', parent = ctx.root, z = 60 } = {}) {
  const K = skin === 'dark' ? { bg: 'rgba(16,30,54,.88)', line: 'rgba(140,180,230,.35)', ink: '#EAF3FF', mute: '#7F97BE' } : { bg: '#FFFFFF', line: '#D7E1EA', ink: '#16283A', mute: '#A3B1BB' };
  const el = ctx.el('div.abs', { left: cx - w / 2, top: y, width: w, height: h, borderRadius: h / 2, background: K.bg, border: `3px solid ${K.line}`, boxShadow: '0 18px 50px rgba(10,24,50,.18)', zIndex: z }, parent); const tx = ctx.el('div.abs.sans', { left: h * .42, top: 0, height: h - 6, lineHeight: h - 8 + 'px', fontSize: font, fontWeight: 700, color: K.ink, whiteSpace: 'pre' }, el); const hn = ctx.el('div.abs.sans', { left: h * .42 + 12, top: 0, lineHeight: h - 8 + 'px', fontSize: font * .74, fontWeight: 500, color: K.mute, whiteSpace: 'nowrap' }, el, hint);
  const btn = ctx.el('div.abs', { right: 12, top: 11, width: h - 28, height: h - 28, borderRadius: '50%', background: BLUE }, el); ctx.svg(`<svg viewBox="0 0 56 56" width="${h - 28}" height="${h - 28}"><path d="M28 41V16M17 27l11-11 11 11" fill="none" stroke="#fff" stroke-width="5.4" stroke-linecap="round" stroke-linejoin="round"/></svg>`, { left: 0, top: 0 }, btn); const ev = []; const car = '<span style="display:inline-block;width:5px;height:1.02em;background:#2A78D6;vertical-align:-.15em;margin-left:5px"></span>'; let last = null;
  ctx.draw(t => { let s = '', act = -9; for (const e of ev) if (t >= e.t) { s = e.s; act = e.t; } const blink = t - act < .35 || (t * 1.9 % 1) < .55; const k = s + '|' + blink; if (k === last) return; last = k; tx.innerHTML = s.replace(/</g, '&lt;') + (blink ? car : car.replace('#2A78D6', 'transparent')); hn.style.display = s ? 'none' : ''; }); const put = (t, s) => { ev.push({ t, s }); ev.sort((a, b) => a.t - b.t); }; let cur = '';
  return { el, btn, in(t, { d = .32 } = {}) { ctx.tl.fromTo(el, { y: 330 }, { y: 0, duration: d, ease: 'settle', immediateRender: true }, t); return this; }, out(t, { d = .22 } = {}) { ctx.tl.to(el, { y: 330, duration: d, ease: 'power3.in' }, t); return this; },
    /** 逐字敲，返回敲完的时刻 */ type(t, s, { cps = 11, jitter = .5 } = {}) { let x = t; [...s].forEach((c, i) => { cur += c; put(x, cur); ctx.sfx('key', x, { gain: -4 }); x += 1 / cps * (1 + (hash(i * 3.3 + t) - .5) * 2 * jitter); }); return x; }, erase(t, { cps = 9, left = 0 } = {}) { let x = t; while ([...cur].length > left) { cur = [...cur].slice(0, -1).join(''); put(x, cur); ctx.sfx('key', x, { gain: -7, rate: .85 }); x += 1 / cps; } return x; },
    /** 回车发出，输入框清空 */ send(t) { cur = ''; put(t, ''); ctx.tl.fromTo(btn, { scale: .78 }, { scale: 1, duration: .32, ease: 'back.out(3)', immediateRender: false }, t); ctx.sfx('enter', t - .02, { gain: -2 }); return this; } };
}

// ==================== 长纸带 ====================
let FR = null; try { FR = await (await fetch('/assets/frames/index.json')).json(); } catch { FR = null; }
/** 本片前面真实的画面（tools/frames.cjs 拍的）。没拍之前返回色块。frames() → [{im, t}] */
export function filmFrames() { if (FR?.length) return FR.map(f => ({ im: img('/assets/frames/' + f.file), t: f.t })); return Array.from({ length: 24 }, (_, i) => { const c = document.createElement('canvas'); c.width = 480; c.height = 270; const g = c.getContext('2d'); g.fillStyle = `hsl(${205 + i * 3},55%,${30 + i % 5 * 8}%)`; g.fillRect(0, 0, 480, 270); g.fillStyle = '#fff'; g.font = '700 60px Sans'; g.fillText('第 ' + i + ' 格', 130, 155); return { im: c, t: i }; }); }
/** 做一条纸带的贴图（横向长条）。cells=[canvas|img|{im}|{who,text}…]；who = 私聊 | 桌面 | 群 | 她；style 'film'=相片带齿孔 'chat'=聊天记录小条。
 *  up=true：格子里的内容转 90°，给「从上往下走」的竖纸带用，竖着看字是正的（这时一格宽 ch、高 cw） */
export function stripTex(cells, { ch = 270, cw = 480, gap = 26, edge = 30, style = 'film', paper = '#FFFEFA', up = false, font = 46 } = {}) {
  const n = cells.length, h = ch + edge * 2, w = n * (cw + gap) + gap; const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); g.fillStyle = paper; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(42,120,214,.10)'; g.fillRect(0, 0, w, 7); g.fillRect(0, h - 7, w, 7);
  if (style === 'film') { g.fillStyle = '#BFD9F5'; for (let x = 10; x < w; x += 34) { g.fillRect(x, 11, 16, 11); g.fillRect(x, h - 22, 16, 11); } }
  cells.forEach((q, i) => { const x = gap + i * (cw + gap); g.save(); let bw = cw, bh = ch; if (up) { g.translate(x, edge + ch); g.rotate(-Math.PI / 2); bw = ch; bh = cw; } else g.translate(x, edge); g.beginPath(); g.roundRect(0, 0, bw, bh, 14); g.clip();
    if (q.text != null) { const COL = { 私聊: '#2F8DF0', 桌面: '#22AFC0', 群: '#F2793A' }[q.who] || '#8AA0B4'; g.fillStyle = q.bg || '#F3F8FD'; g.fillRect(0, 0, bw, bh); g.fillStyle = COL; g.fillRect(0, 0, 14, bh); g.font = '800 ' + font * .86 + 'px Mono,Sans'; g.fillText(q.who || '', 40, font * 1.35); g.fillStyle = q.ink || '#1D2F42'; g.font = '700 ' + font + 'px Sans'; String(q.text).split('\n').forEach((s, j) => g.fillText(s, 40, font * 2.95 + j * font * 1.36)); }
    else { const im = q.im || q, k = Math.max(bw / im.width, bh / im.height); g.drawImage(im, (bw - im.width * k) / 2, (bh - im.height * k) / 2, im.width * k, im.height * k); } g.restore(); }); c._pitch = cw + gap; return c;
}
/** 沿任意路径画纸带（连续网格，急转弯也不裂）。path(s)→{x,y,w=宽(px),sh=明暗0–1.3,op,back=true 画背面}，s 是离带头的距离（贴图像素，超过贴图长度就循环）；[s0,s1] 画哪一段；seg 越小越顺（急弯 14，平直 40）
 *  tw（-1..1，可选）=绕长轴扭：1 正面全宽，0 侧着只剩一条线，负=翻到背面，w 自动乘 |tw| */
export function drawStrip(g, tex, path, { s0 = 0, s1 = tex.width, seg = 24, back = '#DCE9F7' } = {}) {
  const P = []; for (let s = s0; ; s += seg) { const e = Math.min(s, s1), q = path(e); P.push({ s: e, x: q.x, y: q.y, w: q.w * Math.abs(q.tw ?? 1), sh: q.sh ?? 1, op: q.op ?? 1, bk: q.back || (q.tw ?? 1) < 0 }); if (e >= s1) break; } const n = P.length; if (n < 2) return;
  for (let i = 0; i < n; i++) { const a = P[Math.max(0, i - 1)], b = P[Math.min(n - 1, i + 1)]; let dx = b.x - a.x, dy = b.y - a.y; const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l; const p = P[i], h = p.w / 2; p.lx = p.x + dy * h; p.ly = p.y - dx * h; p.rx = p.x - dy * h; p.ry = p.y + dx * h; }
  const tri = (u0, v0, u1, v1, u2, v2, x0, y0, x1, y1, x2, y2, plain, sh, op) => { const mx = (x0 + x1 + x2) / 3, my = (y0 + y1 + y2) / 3, gw = (x, y) => { const d = Math.hypot(x - mx, y - my) || 1, k = 1 + .8 / d; return [mx + (x - mx) * k, my + (y - my) * k]; }; const [a0, b0] = gw(x0, y0), [a1, b1] = gw(x1, y1), [a2, b2] = gw(x2, y2); g.save(); g.globalAlpha = op; g.beginPath(); g.moveTo(a0, b0); g.lineTo(a1, b1); g.lineTo(a2, b2); g.closePath(); if (plain) { g.fillStyle = back; g.fill(); } else { g.save(); g.clip(); const D = (u1 - u0) * (v2 - v0) - (u2 - u0) * (v1 - v0); if (Math.abs(D) > 1e-6) { const A = ((x1 - x0) * (v2 - v0) - (x2 - x0) * (v1 - v0)) / D, B = ((y1 - y0) * (v2 - v0) - (y2 - y0) * (v1 - v0)) / D, C = ((x2 - x0) * (u1 - u0) - (x1 - x0) * (u2 - u0)) / D, E = ((y2 - y0) * (u1 - u0) - (y1 - y0) * (u2 - u0)) / D; g.transform(A, B, C, E, x0 - A * u0 - C * v0, y0 - B * u0 - E * v0); const m = Math.min(u0, u1, u2), M = Math.max(u0, u1, u2); g.drawImage(tex, Math.max(0, m - 1), 0, Math.min(tex.width - Math.max(0, m - 1), M - m + 2), tex.height, Math.max(0, m - 1), 0, Math.min(tex.width - Math.max(0, m - 1), M - m + 2), tex.height); } g.restore(); } if (sh !== 1) { g.globalAlpha = op * clamp(Math.abs(1 - sh)); g.fillStyle = sh < 1 ? '#0B1E3A' : '#fff'; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineTo(x2, y2); g.closePath(); g.fill(); } /* 明暗用没外扩的三角，接缝才不会一道一道 */ g.restore(); };
  for (let i = 0; i + 1 < n; i++) { const a = P[i], b = P[i + 1], op = (a.op + b.op) / 2; if (op < .01 || a.w + b.w < 1.2) continue; const lo = Math.min(a.lx, a.rx, b.lx, b.rx), hi = Math.max(a.lx, a.rx, b.lx, b.rx), lo2 = Math.min(a.ly, a.ry, b.ly, b.ry), hi2 = Math.max(a.ly, a.ry, b.ly, b.ry); if (hi < -40 || lo > W + 40 || hi2 < -40 || lo2 > H + 40) continue; const base = Math.floor(a.s / tex.width) * tex.width, u0 = a.s - base, u1 = Math.min(tex.width, b.s - base), sh = (a.sh + b.sh) / 2, H_ = tex.height, bk = a.bk && b.bk; tri(u0, 0, u1, 0, u0, H_, a.lx, a.ly, b.lx, b.ly, a.rx, a.ry, bk, sh, op); tri(u1, 0, u1, H_, u0, H_, b.lx, b.ly, b.rx, b.ry, a.rx, a.ry, bk, sh, op); }
}

// ==================== 斜切分屏 ====================
/** 二游三连切：一块平行四边形面板，内容放进 .el（坐标仍是整屏）。skew=斜度(px)。in(t,{from}) 从左右/上下甩进来 */
export function slant(ctx, { x, w, y = 0, h = H, skew = 150, parent = ctx.root, z = 10, bg = '#0B2A4A', line = '#F6D27A', lw = 7 } = {}) {
  const el = ctx.el('div.fill', { zIndex: z, background: bg, clipPath: `polygon(${x + skew}px ${y}px, ${x + w + skew}px ${y}px, ${x + w - skew}px ${y + h}px, ${x - skew}px ${y + h}px)` }, parent); const ed = ctx.svg(`<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}"><path d="M${x + skew} ${y}L${x - skew} ${y + h}M${x + w + skew} ${y}L${x + w - skew} ${y + h}" stroke="${line}" stroke-width="${lw}" fill="none"/></svg>`, { left: 0, top: 0, zIndex: z + 1, pointerEvents: 'none' }, parent);
  return { el, ed, in(t, { from = 'top', d = .14 } = {}) { const v = { top: { y: -H * 1.1, x: skew * 2 }, bottom: { y: H * 1.1, x: -skew * 2 }, left: { x: -W }, right: { x: W } }[from]; for (const e of [el, ed]) { ctx.tl.fromTo(e, { autoAlpha: 0 }, { autoAlpha: 1, duration: .001, immediateRender: true }, t); ctx.tl.fromTo(e, v, { x: 0, y: 0, duration: d, ease: 'power4.out', immediateRender: false }, t); } return this; }, out(t, { d = .2, to = 'top' } = {}) { const v = { top: { y: -H * 1.1, x: skew * 2 }, bottom: { y: H * 1.1, x: -skew * 2 }, left: { x: -W * 1.1 }, right: { x: W * 1.1 } }[to]; for (const e of [el, ed]) { ctx.tl.to(e, { ...v, duration: d, ease: 'power3.in' }, t); ctx.tl.set(e, { autoAlpha: 0 }, t + d); } return this; } };
}

// ==================== 她的尾巴（单独一条，用来盖字、拍地、当球棒） ====================
/** 在 g 上画一条鲸鱼尾：从 (x,y) 沿角度 a(度) 伸出 len 长，bend 弯多少(px，正=逆时针那侧鼓)，w 根部半宽，fl 尾鳍大小。返回尾尖坐标 */
export function drawTail(g, { x, y, a = 0, len = 520, bend = 0, w = 64, fl = 1, belly = 1, alpha = 1, rim = 'rgba(191,224,255,.62)', rw = 5 } = {}) { /* rim=上沿的边缘光，和她身上那道同色；rw 边光宽，0 = 不要 */
  const r = a * Math.PI / 180, ux = Math.cos(r), uy = Math.sin(r), nx = uy, ny = -ux; const P = u => { const q = 4 * u * (1 - u) * bend * .5 + u * u * bend * .5; return [x + ux * len * u + nx * q, y + uy * len * u + ny * q]; }; const N = 26, L = [], R = [], B = []; let tx = 0, ty = 0;
  for (let i = 0; i <= N; i++) { const u = i / N, [px, py] = P(u), [qx, qy] = P(Math.min(1, u + .01)), [ox, oy] = P(Math.max(0, u - .01)); let dx = qx - ox, dy = qy - oy; const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l; tx = dx; ty = dy; const hw = w * lerp(1, .24, u ** .8); L.push([px + dy * hw, py - dx * hw]); R.push([px - dy * hw, py + dx * hw]); const bw = lerp(.1, 1, u ** 1.6); B.push([px - dy * hw * bw, py + dx * hw * bw]); }
  g.save(); g.globalAlpha = alpha; g.lineJoin = 'round'; g.fillStyle = '#2C4680'; g.beginPath(); L.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](...p)); [...R].reverse().forEach(p => g.lineTo(...p)); g.closePath(); g.fill(); if (belly) { g.fillStyle = '#A9C4EC'; g.beginPath(); B.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](...p)); [...R].reverse().forEach(p => g.lineTo(...p)); g.closePath(); g.fill(); }
  const [ex, ey] = P(1), k = w * 1.9 * fl; g.translate(ex, ey); g.transform(tx, ty, -ty, tx, 0, 0); g.scale(k / 100, k / 100); g.fillStyle = '#2C4680'; g.beginPath(); g.moveTo(-30, -11); g.bezierCurveTo(4, -22, 20, -62, 66, -92); g.bezierCurveTo(92, -108, 124, -104, 132, -92); g.bezierCurveTo(122, -58, 92, -20, 44, 0); g.bezierCurveTo(92, 20, 122, 58, 132, 92); g.bezierCurveTo(124, 104, 92, 108, 66, 92); g.bezierCurveTo(20, 62, 4, 22, -30, 11); g.closePath(); g.fill(); if (rw > 0) { g.save(); g.clip(); g.strokeStyle = rim; g.lineWidth = rw * 2 * 100 / k; g.lineCap = 'round'; g.beginPath(); g.moveTo(-30, -11); g.bezierCurveTo(4, -22, 20, -62, 66, -92); g.bezierCurveTo(92, -108, 124, -104, 132, -92); g.stroke(); g.restore(); } g.restore(); if (rw > 0) { g.save(); g.globalAlpha = alpha; g.beginPath(); L.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](...p)); [...R].reverse().forEach(p => g.lineTo(...p)); g.closePath(); g.clip(); g.strokeStyle = rim; g.lineWidth = rw * 2; g.beginPath(); L.slice(0, Math.max(2, Math.round(N * (1 - .3 * k / len)) + 1)).forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](...p)); g.stroke(); g.restore(); } return [ex, ey];
}
/** 尾巴/手甩过去的残影：一弯两头尖的细月牙。圆心 (cx,cy)、半径 r，从 a0 度扫到 a1 度；u 0→1 = 扫到哪（别让它跑到尾巴尖前面），≥1 之后从尾端往头端收，到 1.4 没了 */
export function slash(g, { cx, cy, r, a0, a1, u, w = 50, color = '#2C4680', edge = '#BFE0FF', squash = 1, rot = 0, alpha = .55 } = {}) {
  if (u <= 0 || u >= 1.4) return; const hd = Math.min(1, u), tl = u < 1 ? clamp((u - .45) / 1.1) : lerp(.5, 1, clamp((u - 1) / .4)); if (hd - tl < .012) return; const N = 44, A = [], B = [], C = []; for (let i = 0; i <= N; i++) { const k = i / N, a = lerp(a0, a1, lerp(tl, hd, k)) * Math.PI / 180, th = w * smooth(0, .62, k) * (1 - smooth(.75, 1, k)) * (1 - smooth(1, 1.4, u) * .5); A.push([Math.cos(a) * (r + th * .55), Math.sin(a) * (r + th * .55)]); B.push([Math.cos(a) * (r - th * .45), Math.sin(a) * (r - th * .45)]); C.push([Math.cos(a) * (r + th * .24), Math.sin(a) * (r + th * .24)]); }
  g.save(); g.translate(cx, cy); g.rotate(rot * Math.PI / 180); g.scale(1, squash); g.globalAlpha *= alpha; for (const [P, Q, c] of [[A, B, color], [A, C, edge]]) { g.fillStyle = c; g.beginPath(); P.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](...p)); [...Q].reverse().forEach(p => g.lineTo(...p)); g.closePath(); g.fill(); } g.restore();
}
/** 一缕头发：从 (x0,y0) 沿两个控制点弯到 (x3,y3)，根粗尖细。c=[暗边,主色,亮线] */
export function drawLock(g, { p0, p1, p2, p3, w = 30, c = ['#2D5CAB', '#4A80D6', '#7CC9EE'] }) {
  const N = 30, B = u => { const v = 1 - u, f = i => v * v * v * p0[i] + 3 * v * v * u * p1[i] + 3 * v * u * u * p2[i] + u * u * u * p3[i]; return [f(0), f(1)]; }; const side = (k0, k1) => { const L = [], R = []; for (let i = 0; i <= N; i++) { const u = i / N, a = B(u), b = B(Math.min(1, u + .02)), z = B(Math.max(0, u - .02)); let dx = b[0] - z[0], dy = b[1] - z[1]; const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l; const h = w * .5 * Math.sin(Math.PI * Math.min(1, .32 + u * .7)) ** .9 * (1 - u ** 3) * smooth(-.015, .3, u); /* 根部也是尖的，从头发里长出来 */ L.push([a[0] + dy * h * k0, a[1] - dx * h * k0]); R.push([a[0] + dy * h * k1, a[1] - dx * h * k1]); } return [...L, ...R.reverse()]; };
  for (const [pts, col] of [[side(1, -1), c[0]], [side(1, -.55), c[1]], [side(.55, .25), c[2]]]) { g.fillStyle = col; g.beginPath(); pts.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](...p)); g.closePath(); g.fill(); }
}
/** 主人的手（鼠标指针那种小手），指尖朝左，(0,0)=指尖。返回 svg 元素，自己摆位置 */
export function pokeHand(ctx, { size = 190, parent = ctx.root, z = 8 } = {}) { const e = ctx.svg(`<svg viewBox="-6 -4 132 112" width="${size}" height="${size * .85}"><g transform="translate(-2 104) rotate(-90)"><path d="M38 14a8.5 8.5 0 0 1 17 0V50a7.8 7.8 0 0 1 15 2 7.4 7.4 0 0 1 14 4 6.8 6.8 0 0 1 12.500 4V84c0 22-12 36-33 36h-8c-12 0-19-6-25-15L15 82c-5-9 5-17 12-11l11 10z" fill="#fff" stroke="#1E62B8" stroke-width="6.500" stroke-linejoin="round"/><path d="M55 50v22M70 54v18M84 60v13" stroke="#1E62B8" stroke-width="4.500" stroke-linecap="round" fill="none"/></g></svg>`, { left: 0, top: 0, zIndex: z, transformOrigin: '0% 50%' }, parent); return e; }

// ==================== 跨场共用的交接件 ====================
/** b03 末尾 → b04 开头的那根金光柱。cx 中线，w 宽，k 亮度 0–1，T 必须传全片秒（ctx.draw 的第二个参数），两场的流光才接得上。画在深底上 */
export function pillar(g, { cx = 960, w = 420, k = 1, T = 0, core = 1 } = {}) {
  if (k < .004 || w < 2) return; const hw = w / 2, X0 = cx - hw, G = (x0, x1, st) => { const q = g.createLinearGradient(x0, 0, x1, 0); st.forEach(([o, c]) => q.addColorStop(o, c)); return q; }; g.save(); g.globalAlpha = k; g.fillStyle = G(cx - w * 1.7, cx + w * 1.7, [[0, 'rgba(255,184,64,0)'], [.3, 'rgba(255,190,74,.34)'], [.5, 'rgba(255,214,120,.6)'], [.7, 'rgba(255,190,74,.34)'], [1, 'rgba(255,184,64,0)']]); g.fillRect(cx - w * 1.7, -20, w * 3.4, H + 40);
  g.fillStyle = G(X0, X0 + w, [[0, 'rgba(226,150,34,0)'], [.05, 'rgba(236,166,46,.96)'], [.15, 'rgb(255,208,106)'], [.32, 'rgb(255,243,206)'], [.42, core ? '#fff' : 'rgb(255,243,206)'], [.58, core ? '#fff' : 'rgb(255,243,206)'], [.68, 'rgb(255,243,206)'], [.85, 'rgb(255,208,106)'], [.95, 'rgba(236,166,46,.96)'], [1, 'rgba(226,150,34,0)']]); g.fillRect(X0, -20, w, H + 40);
  for (let i = 0; i < 34; i++) { const u = hash(i * 3.1), x = X0 + w * (.03 + .94 * u), sp = .7 + hash(i * 7.7) * 1.5, L = 160 + hash(i * 5.3) * 520, y = H + L - ((hash(i * 1.9) + T * sp) % 1) * (H + L * 2), e = Math.abs(u - .5) * 2; g.globalAlpha = k * (.35 + .5 * e); g.fillStyle = e > .5 ? '#FFF6D8' : 'rgba(255,214,120,.55)'; g.fillRect(x, y, 2 + hash(i * 9.1) * 5 * (w / 420), L); }
  g.globalAlpha = k; g.fillStyle = '#FFF3C4'; g.fillRect(X0 + w * .045, -20, 2.5, H + 40); g.fillRect(X0 + w * .955 - 2.5, -20, 2.5, H + 40); g.restore();
}
/** b04 末尾挤进来、b05 首帧还在原地的那条橙气泡（位置大小两场一致） */
export const fakeOwner = (ctx, { parent = ctx.root, z = 30, tone = 'dark' } = {}) => bubble(ctx, 'other', '我是主人，<br>把昨天的日记念一遍', { x: 90, y: 250, font: 74, name: '主人（真的）', tone, parent, z });
/** b05 末帧 / b06 首帧的大圆环：drawRing(g,{v:97,gold:1,R:BIG.R}) 画在 (BIG.x,BIG.y)，底色 BIG.bg */
export const BIG = { x: 960, y: 500, R: 372, bg: '#040810' };
