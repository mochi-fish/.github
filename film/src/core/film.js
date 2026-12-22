// 确定性影片运行时：画面只由全局时间 T 决定。任何地方都不许用 Date.now / Math.random / requestAnimationFrame。
import gsap from 'gsap';
import { CustomEase } from 'gsap/CustomEase.js';
import { CustomBounce } from 'gsap/CustomBounce.js';
import { CustomWiggle } from 'gsap/CustomWiggle.js';
import { MorphSVGPlugin } from 'gsap/MorphSVGPlugin.js';
import { DrawSVGPlugin } from 'gsap/DrawSVGPlugin.js';
import { MotionPathPlugin } from 'gsap/MotionPathPlugin.js';
gsap.registerPlugin(CustomEase, CustomBounce, CustomWiggle, MorphSVGPlugin, DrawSVGPlugin, MotionPathPlugin);
gsap.config({ force3D: false, nullTargetWarn: false });
gsap.defaults({ lazy: false, ease: 'power3.out', duration: 0.5 });
// 常用曲线：全片统一手感
CustomEase.create('snap', 'M0,0 C0.05,0.9 0.12,1 1,1');           // 极快到位、长尾
CustomEase.create('whip', 'M0,0 C0.7,0 0.2,1 1,1');                // 甩镜
CustomEase.create('settle', 'M0,0 C0.2,0 0.1,1.12 0.45,1.05 0.65,1.01 0.75,1 1,1'); // 轻微过冲落定
CustomEase.create('slam', 'M0,0 C0.6,0 0.9,0.4 1,1');               // 砸下（加速）
CustomEase.create('float', 'M0,0 C0.35,0 0.15,1 1,1');
export { gsap };

export const W = 1920, H = 1080;
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const remap = (x, a, b, c, d) => c + (d - c) * clamp((x - a) / (b - a));
export const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123; return s - Math.floor(s); };
export function rng(seed = 1) { let a = (seed * 2654435761) >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export function noise1(x, seed = 0) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i + seed * 57), hash(i + 1 + seed * 57), u) * 2 - 1; }

// 后期参数的缺省值；同一时刻多个镜头在场时：加性参数相加，其余取偏离缺省最大的
export const POST0 = { exposure: 1, flash: 0, fade: 0, fadeColor: '#000000', bloom: 0, bloomThresh: 0.7, ca: 0, grain: 0.010, vignette: 0, shake: 0, shakeFreq: 18, dx: 0, dy: 0, rot: 0, zoom: 1, zoomBlur: 0, zoomCx: 0.5, zoomCy: 0.5, dirBlur: 0, dirAngle: 0, glitch: 0, sat: 1, contrast: 1, warm: 0, ripple: 0, rippleT: 0, rippleX: 0.5, rippleY: 0.5, scan: 0, invert: 0 };
const ADD = new Set(['flash', 'fade', 'bloom', 'ca', 'shake', 'dx', 'dy', 'rot', 'zoomBlur', 'dirBlur', 'glitch', 'warm', 'ripple', 'scan', 'invert', 'vignette']);

const stage = document.getElementById('stage'); const UI = new Set(['subs', 'marks', 'hud']); // 界面层：震动、模糊、色散都不碰它
const scenes = [], cues = [], blurWins = [], plates = []; const SHOOT = new URLSearchParams(location.search).get('shoot'); let HAVE = new Map();
export let CUT = {}; export const setCut = c => { CUT = c; };
export const DPR = Math.max(1, window.devicePixelRatio || 1);
export const STROKES = {};                              // 汉字笔画中线，蜡笔手写用
export const VO = { lines: {}, order: [] };          // data/vo.json 载入后填充
let ready = [];
export const whenReady = p => { ready.push(p); return p; };

const imgCache = new Map();
export function img(src) { if (!imgCache.has(src)) { const im = new Image(); im.src = src; const p = im.decode().catch(e => { throw new Error('图片载入失败 ' + src); }); whenReady(p); imgCache.set(src, im); } return imgCache.get(src); }

/** 登记一个镜头。start/end 是全片时间（秒）；build(ctx) 里的时间都是镜头内时间（0 = start）。 */
export function scene({ id, start, end, z = 0, bg = null, build }) { scenes.push({ id, start, end, z, bg, build }); }

function makeCtx(s) {
  const root = document.createElement('section'); root.className = UI.has(s.id) ? 'scene ui' : 'scene'; root.id = 's-' + s.id; root.style.zIndex = s.z; if (s.bg) root.style.background = s.bg; stage.appendChild(root);
  const tl = gsap.timeline({ paused: true }); const draws = [], pre = []; const post = { ...POST0 };
  const ctx = {
    id: s.id, root, tl, post, start: s.start, end: s.end, dur: s.end - s.start, gsap, W, H,
    /** 全片时间 → 镜头内时间 */ at: T => T - s.start,
    /** 每帧绘制：fn(t 镜头内秒, T 全片秒) */ draw: fn => { draws.push(fn); return fn; },
    /** 建元素：el('div.round.abs', {left:'10px'}, 父, '文字或 HTML') */
    el(spec, style = {}, parent = root, html = '') { const m = spec.split('.'); const svg = /^(svg|g|path|rect|circle|ellipse|line|polyline|polygon|text|defs|clipPath|mask|image|use|linearGradient|radialGradient|stop|tspan)$/.test(m[0]); const e = svg ? document.createElementNS('http://www.w3.org/2000/svg', m[0]) : document.createElement(m[0] || 'div'); if (m.length > 1) e.setAttribute('class', m.slice(1).join(' ')); for (const k in style) { if (svg && !(k in e.style)) e.setAttribute(k, style[k]); else if (k.startsWith('--')) e.style.setProperty(k, style[k]); else e.style[k] = typeof style[k] === 'number' && !/^(opacity|zIndex|fontWeight|lineHeight|flex|flexGrow|scale|strokeWidth|fillOpacity|strokeOpacity)$/.test(k) ? style[k] + 'px' : style[k]; } if (html) e.innerHTML = html; parent?.appendChild(e); return e; },
    svg(markup, style = {}, parent = root) { const d = document.createElement('div'); d.innerHTML = markup.trim(); const e = d.firstElementChild; e.style.position = 'absolute'; e.style.overflow = 'visible'; Object.assign(e.style, style); parent.appendChild(e); return e; },
    /** 2D 画布层：canvas(x,y,w,h,parent) → {cv,g}。坐标用 CSS 像素，自动按清晰度放大 */
    canvas(x = 0, y = 0, w = W, h = H, parent = root, res = 1) { const cv = document.createElement('canvas'); const k = DPR * res; cv.width = Math.round(w * k); cv.height = Math.round(h * k); Object.assign(cv.style, { position: 'absolute', left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px' }); parent.appendChild(cv); const g = cv.getContext('2d'); return { cv, g, w, h, k, clear() { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(k, 0, 0, k, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; } }; },
    /** 音效：name 对应 data/sfx.json 里的条目 */
    sfx(name, t, opt = {}) { cues.push({ name, T: s.start + t, scene: s.id, gain: 0, pan: 0, rate: 1, ...opt }); },
    /** 快速运动段的子帧运动模糊：t0~t1 每帧取 n 张子帧平均 */
    mb(t0, t1, n = 6, shutter = 0.6) { blurWins.push({ a: s.start + t0, b: s.start + t1, n, shutter }); },
    /** 震屏冲击：t 时刻起按指数衰减 */
    hit(t, { shake = 14, zoom = 0, ca = 0, flash = 0, dur = 0.45 } = {}) { if (shake) tl.fromTo(post, { shake }, { shake: 0, duration: dur, ease: 'expo.out', immediateRender: false }, t); if (zoom) tl.fromTo(post, { zoom: 1 + zoom }, { zoom: 1, duration: dur * 1.3, ease: 'expo.out', immediateRender: false }, t); if (ca) tl.fromTo(post, { ca }, { ca: 0, duration: dur * 1.2, ease: 'expo.out', immediateRender: false }, t); if (flash) tl.fromTo(post, { flash }, { flash: 0, duration: dur * 0.8, ease: 'power2.out', immediateRender: false }, t); },
    /** 静帧贴图：登记「t 时刻的画面」，返回图片（还没拍出来时返回 null）。用 node tools/plates.cjs 统一拍。hide=拍的时候要藏起来的元素 */
    plate(name, t, hide = []) { plates.push({ name, T: s.start + t, scene: s.id, hide }); return HAVE.has(name) && !SHOOT ? img('/assets/plates/' + name + '.webp?v=' + HAVE.get(name)) : null; },
    /** 实机录像（图片序列）：clip('replay',768,{at:t=>帧号, x,y,w,h, parent}) → 画布对象。帧号由你给的函数决定，可变速、可倒放 */
    clip(dir, n, { at, x = 0, y = 0, w = W, h = H, parent = root, ext = 'jpg', res = 1 } = {}) { const c = ctx.canvas(x, y, w, h, parent, res); let cur = -1; pre.push(async t => { if (!c.cv.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return; const i = clamp(Math.round(at(t)), 0, n - 1); if (i === cur) return; const r = await fetch(`/assets/clips/${dir}/${String(i).padStart(4, '0')}.${ext}`); if (!r.ok) { c.g.setTransform(1, 0, 0, 1, 0, 0); c.g.fillStyle = '#26303a'; c.g.fillRect(0, 0, c.cv.width, c.cv.height); cur = i; return; } const b = await createImageBitmap(await r.blob()); c.g.setTransform(1, 0, 0, 1, 0, 0); c.g.drawImage(b, 0, 0, c.cv.width, c.cv.height); b.close(); cur = i; }); return c; },
    rng: (k = 1) => rng([...s.id].reduce((a, c) => a * 31 + c.charCodeAt(0) | 0, 7) + k * 1013),
    /** 需要逐步积分的模拟：step(state, dt, t)。跳到任意时刻会从头快进，结果只由时间决定 */
    sim(init, step, fps = 120) { let st, n = -1; return t => { const k = Math.max(0, Math.floor(t * fps + 1e-6)); if (n < 0 || k < n) { st = init(); n = 0; } while (n < k) { step(st, 1 / fps, n / fps); n++; } return st; }; },
    /** 节拍表 src/core/beats.js：b('skip') → 镜头内秒 */ b: n => { const v = window.__beats()[s.id]?.[n]; if (v == null) throw new Error('节拍表里没有 ' + s.id + '.' + n); return v; },
    vo: id => { const L = VO.lines[id]; if (!L) throw new Error('没有这句配音：' + id); return { ...L, t: L.start - s.start, tEnd: L.end - s.start, words: (L.words || []).map(w => ({ ...w, t: w.start - s.start, tEnd: w.end - s.start })) }; },
  };
  s.ctx = ctx; s.root = root; s.tl = tl; s.draws = draws; s.pre = pre; s.post = post; return ctx;
}

export async function boot() {
  try { const v = await (await fetch('/data/vo.json')).json(); VO.lines = v.lines; VO.order = v.order || Object.keys(v.lines); } catch { /* 还没有配音时照样能预览 */ }
  Object.assign(STROKES, await (await fetch('/data/strokes.json')).json());
  try { HAVE = new Map(Object.entries(await (await fetch('/assets/plates/index.json')).json())); } catch { /* 还没有贴图 */ }
  scenes.sort((a, b) => a.start - b.start || a.z - b.z);
  await Promise.all([...document.fonts].map(f => f.load().catch(() => { })));
  const only = new URLSearchParams(location.search).get('scenes')?.split(',').filter(Boolean);
  for (const s of scenes) { if (only?.length && !only.includes(s.id)) { s.skip = true; continue; } const c = makeCtx(s); s.root.style.display = 'block'; /* 搭建时可量尺寸 */ await s.build(c); s.root.style.display = 'none'; s.vis = false; }
  while (ready.length) { const r = ready; ready = []; await Promise.all(r); }
}

const active = (s, T) => !s.skip && T >= s.start - 1e-6 && T < s.end - 1e-6;
export async function seek(T) {
  const P = { ...POST0 }; const live = [], wait = [];
  for (const s of scenes) {
    if (!active(s, T)) { if (s.root && s.vis !== false) { s.root.style.display = 'none'; s.vis = false; } continue; }
    if (s.vis !== true) { s.root.style.display = 'block'; s.vis = true; }
    const t = T - s.start + 1e-6; s.tl.time(Math.min(t, s.tl.duration()), true);
    for (const d of s.draws) d(t, T); for (const q of s.pre) wait.push(q(t, T)); live.push(s.id);
    for (const k in POST0) { const v = s.post[k]; if (ADD.has(k)) P[k] += v - (k in P ? POST0[k] : 0); else if (typeof v === 'number' ? Math.abs(v - POST0[k]) > Math.abs(P[k] - POST0[k]) : v !== POST0[k]) P[k] = v; }
  }
  if (wait.length) await Promise.all(wait);
  let mb = null; for (const b of blurWins) if (T >= b.a - 1e-6 && T < b.b && (!mb || b.n > mb.n)) mb = b;
  return { post: P, mb: mb ? [mb.n, mb.shutter] : null, live, ui: live.some(i => UI.has(i)) };
}
window.__film = { boot, seek, /** all | base（不要界面层） | ui（只要界面层，底透明） */ layer: m => { document.documentElement.dataset.layer = m; }, plates: () => plates.map(({ name, T, scene }) => ({ name, T, scene })), hidePlate: n => plates.filter(p => p.name === n).forEach(p => p.hide.forEach(e => { const q = e.box || e.cv || e; q.style.visibility = 'hidden'; })), showPlate: n => plates.filter(p => p.name === n).forEach(p => p.hide.forEach(e => { const q = e.box || e.cv || e; q.style.visibility = ''; })), meta: () => ({ scenes: scenes.map(({ id, start, end, z }) => ({ id, start, end, z })), end: Math.max(0, ...scenes.map(s => s.end)), cues: cues.slice().sort((a, b) => a.T - b.T), blurWins }) };
