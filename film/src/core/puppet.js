// 她：姿势贴图 + 网格形变（呼吸/头/头发/尾巴/呆毛/鳍耳）+ 矢量五官（表情/眨眼/口型）。一切由时间决定。
import { W, H, DPR, VO, clamp, lerp, smooth, noise1, hash, img, whenReady } from './film.js';

const poseCache = new Map();
export function loadPose(name) {
  if (!poseCache.has(name)) { const o = { name, im: img(`/assets/poses/${name}.webp`), rig: null }; poseCache.set(name, o); whenReady(fetch(`/assets/poses/${name.replace('-hi', '')}.json`).then(r => { if (!r.ok) throw new Error('没有这个姿势：' + name); return r.json(); }).then(j => { o.rig = j; if (!j.tailmx) return; const m = new Image(); o.mask = { name: name.replace('-hi', '') + '#tail', im: m }; return new Promise((ok, no) => { m.onload = ok; m.onerror = () => no(new Error('缺尾巴图：' + name)); m.src = `/assets/poses/${name.replace('-hi', '')}.tail.webp`; }); })); }
  return poseCache.get(name);
}

// ---------- 共用一个 WebGL 画布，画完拷到各自的 2D 画布 ----------
let GLX = null;
function glInit() {
  const cv = document.createElement('canvas'); const gl = cv.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, preserveDrawingBuffer: false, desynchronized: false, powerPreference: 'high-performance' });
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
  const pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, `attribute vec2 p;attribute vec2 u;varying vec2 v;void main(){v=u;gl_Position=vec4(p.x*2.-1.,1.-p.y*2.,0.,1.);}`));
  gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, `precision highp float;varying vec2 v;uniform sampler2D s;uniform vec4 tint;uniform vec4 fillc;uniform vec4 rim;uniform vec2 rimd;uniform vec4 outl;uniform float outw;uniform float sat;uniform float diss;uniform float drain;uniform sampler2D mk;uniform float part;uniform float rim2;
  float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  void main(){vec4 c=texture2D(s,v); float own=1.; if(part>.5){vec4 m=texture2D(mk,v); if(part<1.5){float g=smoothstep(.2,.7,m.g); own=smoothstep(.08,.45,m.r); c=mix(c*own,vec4(mix(vec3(.188,.286,.506),vec3(.588,.678,.824),step(.5,m.b)),1.),g); own=max(own,g);} else {own=1.-smoothstep(.55,.92,m.r); c*=own;}} vec3 rgb=c.a>.001?c.rgb/c.a:vec3(0.);
    float l=dot(rgb,vec3(.299,.587,.114)); float dk=drain>0.?1.-smoothstep(drain-.05,drain+.012,v.y+n(v*22.)*.05):0.; rgb=mix(vec3(l),rgb,sat*(1.-dk)); if(drain>0.) rgb=mix(rgb,vec3(l*.82+.12),dk*.65)+vec3(.55,.62,.68)*smoothstep(.03,0.,abs(v.y+n(v*22.)*.05-drain))*step(.001,c.a)*step(drain,.985)*.5; rgb*=tint.rgb; rgb=mix(rgb,fillc.rgb,fillc.a);
    if(rim.a>0.){float e0=texture2D(s,v).a; float e=e0-texture2D(s,v+rimd).a; float e2=e0-texture2D(s,v+rimd*.45).a; rgb=mix(rgb,rim.rgb,clamp(e*(1.25-rim2)+e2*rim2,0.,1.)*rim.a);}
    float a=c.a; vec4 o=vec4(rgb*a,a)*tint.a; float ta=part>.5?texture2D(s,v).a:a;
    if(outw>0.){float m=0.;for(int i=0;i<24;i++){float t=float(i)*.2617994;m=max(m,texture2D(s,v+vec2(cos(t),sin(t))*outw).a);m=max(m,texture2D(s,v+vec2(cos(t),sin(t))*outw*.55).a);} o=o+vec4(outl.rgb,1.)*outl.a*m*(1.-ta)*own;}
    if(diss>0.){float k=n(v*26.)*.6+n(v*70.)*.3+v.y*.25; float d=smoothstep(diss*1.25-.08,diss*1.25,k); vec3 ed=vec3(.49,.83,.99); float eg=smoothstep(diss*1.25+.07,diss*1.25,k)*step(.001,a); o=mix(o,vec4(ed*o.a,o.a),eg)*d;}
    gl_FragColor=o;}`)); gl.linkProgram(pr); gl.useProgram(pr);
  const loc = {}; for (const k of ['s', 'tint', 'fillc', 'rim', 'rimd', 'outl', 'outw', 'sat', 'diss', 'drain', 'mk', 'part', 'rim2']) loc[k] = gl.getUniformLocation(pr, k);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  return { cv, gl, pr, loc, tex: new Map(), geo: new Map(), ap: gl.getAttribLocation(pr, 'p'), au: gl.getAttribLocation(pr, 'u') };
}
function texOf(P) { const { gl, tex } = GLX; if (!tex.has(P.name)) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, P.im); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); tex.set(P.name, t); } return tex.get(P.name); }
function geoOf(G) { const { gl, geo } = GLX; if (!geo.has(G)) { const n = (G + 1) * (G + 1), uv = new Float32Array(n * 2), ix = new Uint16Array(G * G * 6); let o = 0; for (let y = 0; y <= G; y++) for (let x = 0; x <= G; x++) { uv[o++] = x / G; uv[o++] = y / G; } o = 0; for (let y = 0; y < G; y++) for (let x = 0; x < G; x++) { const a = y * (G + 1) + x, b = a + 1, c = a + G + 1, d = c + 1; ix[o++] = a; ix[o++] = c; ix[o++] = b; ix[o++] = b; ix[o++] = c; ix[o++] = d; } const ub = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, ub); gl.bufferData(gl.ARRAY_BUFFER, uv, gl.STATIC_DRAW); const ib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW); geo.set(G, { uv, ub, ib, n: ix.length, pb: gl.createBuffer(), pos: new Float32Array(n * 2) }); } return geo.get(G); }

// ---------- 表情 ----------
// 眼：h 高度倍率(1=常态竖条) w 宽度倍率 lid 上眼皮压下比例 lidA 眼皮倾角(度，正=内侧低,生气) arc 弯眼(1=笑眯 ∩，-1=闭眼 ∪，非 0 时忽略 h) glint 眼里的光 dot 变成小圆点
// 眉：b 抬高(脸宽比) ba 倾角(度，正=内侧低，生气) bo 不透明度   嘴：m 形状名   blush 腮红强度   sweat/tear/anger/shine 漫画符号
const F0 = { h: 1, w: 1, lid: 0, lidA: 0, arc: 0, glint: 1, dot: 0, lx: 0, ly: 0, b: 0, ba: 0, bo: 0, m: 'flat', blush: 0, sweat: 0, tear: 0, anger: 0, shine: 0, gloom: 0 };
export const FACES = {
  neutral: { m: 'flat' }, soft: { m: 'smile', glint: 1 }, smile: { m: 'smile', arc: 1, blush: .4 }, happy: { m: 'grin', arc: 1, blush: .6 }, cat: { m: 'cat', blush: .2 }, smug: { m: 'smirk', lid: .38, lidA: -4, bo: 1, b: .03, ba: -8 },
  no: { m: 'frown', bo: 1, ba: 24 }, annoyed: { m: 'pout', lid: .42, bo: 1, ba: 6, b: -.02 }, angry: { m: 'shout', bo: 1, ba: 28, anger: 1, blush: .5 }, sulk: { m: 'pout', lx: -.05, bo: 1, ba: 14, blush: .7 },
  surprise: { m: 'o', h: 1.12, bo: 1, b: .09 }, shock: { m: 'o', dot: 1, bo: 1, b: .12, sweat: 1 }, sad: { m: 'frown', h: .9, bo: 1, ba: -20, b: .02, glint: 1.3 }, cry: { m: 'wavy', h: .92, bo: 1, ba: -22, tear: 1, glint: 1.4 },
  empty: { m: 'flat', glint: 0, h: 1 }, polite: { m: 'smile', glint: 0 }, sleepy: { m: 'flat', lid: .55 }, sleep: { m: 'o_small', arc: -1 }, focus: { m: 'flat', ly: .05, lid: .2, bo: 1, ba: 8 }, shy: { m: 'wavy', lx: .06, ly: .03, blush: 1, bo: 1, ba: -10 },
  sparkle: { m: 'open', h: 1.14, w: 1.12, glint: 2, bo: 1, b: .08, shine: 1 }, deadpan: { m: 'flat', lid: .3, bo: 0 }, awkward: { m: 'wavy', dot: 0, h: .95, sweat: 1, bo: 1, ba: -8, b: .04 },
};
const MOUTH = { flat: [.085, 0, 0], smile: [.11, .035, 0], frown: [.10, -.035, 0], smirk: [.10, .022, 0], pout: [.07, -.05, 0], wavy: [.13, 0, 0], cat: [.15, .035, 0], grin: [.17, .05, .6], open: [.15, .05, .8], shout: [.17, -.02, .9], o: [.085, 0, .9], o_small: [.045, 0, .7] };
// 口型：元音 → [宽, 高, 圆度]（脸宽比）
const VIS = { a: [.15, .135, .55], o: [.095, .115, 1], e: [.13, .085, .7], i: [.15, .05, .5], u: [.062, .07, 1], v: [.06, .055, 1], m: [.09, .004, 0], n: [.11, .035, .5], x: [.09, .004, 0] };

export class Puppet {
  /** @param ctx 镜头 ctx  @param o {pose,face,x,y,h,flip,parent,talk,seed,z}  x,y = 脚底中点；h = 整张图的边长（人物约占 87%） */
  constructor(ctx, o = {}) {
    Object.assign(this, { x: W / 2, y: H * .95, h: 900, flip: false, talk: true, seed: 1, breath: 1, speaker: 'her', life: 1 }, { ...o, pose: undefined, face: undefined }); delete this.pose; delete this.face; // 名字和方法重名，别盖掉方法
    this.ctx = ctx; this.hi = !!o.hi; const P0 = (o.pose || 'idle') + (o.hi ? '-hi' : ''); this.track = [{ t: -1e9, pose: P0 }]; this.faces = [{ t: -1e9, f: { ...F0, ...(typeof o.face === 'object' ? o.face : FACES[o.face || 'neutral']) }, name: o.face || 'neutral' }]; this.imp = []; this.blinks = []; this.noBlink = [];
    this.box = ctx.el('div.abs', { left: 0, top: 0, width: 0, height: 0 }, o.parent || ctx.root); this.box.style.zIndex = o.z ?? ''; this.crop = o.crop || null; this.pad = 1.28; // 画布比姿势图大一圈，甩头发不会被切
    // 可直接用 ctx.tl 补间的量：位置/旋转/缩放在 this.p 上，画面特效在 this.fx 上
    this.p = { yaw: 0, pitch: 0, lookX: 0, lookY: 0, x: this.x, y: this.y, rot: 0, sx: 1, sy: 1, op: 1, lean: 0, head: 0, headX: 0, headY: 0, tail: 0, tailAmp: 1, hairAmp: 1, ahoAmp: 1, ear: 0, scale: 1, life: 1, tailOp: 1 }; /* tailOp 0 = 藏起她自己的尾巴（画了大尾巴的镜头用） */
    this.fx = { tr: 1, tg: 1, tb: 1, ta: 1, fr: 1, fg: 1, fb: 1, fa: 0, rr: .49, rg: .83, rb: .99, ra: 0, rx: -.012, ry: -.012, or: 1, og: 1, ob: 1, oa: 0, ow: 0, sat: 1, diss: 0, drain: 0, rimFree: 0 }; /* rimFree 1 = 边光不设上限（故意做错位重影时用） */
    loadPose(this.track[0].pose); this.c = null; ctx.draw((t, T) => this.draw(t, T));
  }
  /** t 时刻换姿势。pop=弹性强度（0 = 硬切）。会自动压扁→拉伸→落定，头发尾巴跟着甩 */
  pose(t, name, { pop = 1, face } = {}) { if (this.hi && !name.endsWith('-hi')) name += '-hi'; loadPose(name); this.track.push({ t, pose: name, pop }); this.track.sort((a, b) => a.t - b.t); if (pop) { this.swing(t, .8 * pop); this.sq = (this.sq || []); this.sq.push({ t, a: pop }); } if (face) this.face(t, face); return this; }
  /** 换表情：名字或 {…覆盖}。d = 过渡秒数；眼形突变时自动夹一个极快的眨眼 */
  face(t, f, over = {}, d = .12) { const base = typeof f === 'string' ? FACES[f] : f; if (!base) throw new Error('没有这个表情：' + f); this.faces.push({ t, f: { ...F0, ...base, ...over }, d, name: f }); this.faces.sort((a, b) => a.t - b.t); return this; }
  /** 给头发/尾巴/呆毛一个冲量 */ swing(t, a = 1) { this.imp.push({ t, a }); return this; }
  /** 压扁弹一下（落地、被拍、点头） */ squash(t, a = 1) { (this.sq ||= []).push({ t, a }); return this; }
  blink(t) { this.blinks.push(t); return this; }
  /** 这段时间不许眨眼（瞪人） */ stare(t0, t1) { this.noBlink.push([t0, t1]); return this; }
  nod(t, a = 1) { this.nods ||= []; this.nods.push({ t, a }); return this; }

  _spring(list, t, w, k) { let v = 0; for (const i of list || []) { const s = t - i.t; if (s > 0 && s < 6) v += i.a * Math.exp(-k * s) * Math.sin(w * s); } return v; }
  _blink(t) { let c = 1; const at = b => { const s = t - b; if (s > -.001 && s < .2) c = Math.min(c, s < .05 ? 1 - s / .05 : s < .085 ? 0 : (s - .085) / .115); }; for (const b of this.blinks) at(b); if (!this.noBlink.some(([a, b]) => t >= a - .2 && t <= b)) { const n = Math.floor(t / 2.7); for (const i of [n - 1, n]) { const b = i * 2.7 + .5 + hash(i * 7.3 + this.seed * 31) * 1.9; at(b); if (hash(i * 3.1 + this.seed) > .78) at(b + .26); } } return clamp(c); }
  _face(t) { let i = 0; while (i + 1 < this.faces.length && this.faces[i + 1].t <= t) i++; const cur = this.faces[i], prv = this.faces[i - 1]; if (!prv || t - cur.t >= (cur.d || .0001)) return { f: cur.f, wink: 1 }; const u = clamp((t - cur.t) / cur.d), e = u * u * (3 - 2 * u), a = prv.f, b = cur.f, f = {}; for (const k in F0) f[k] = typeof b[k] === 'number' ? lerp(a[k], b[k], e) : (u < .5 ? a[k] : b[k]); const jump = (a.arc !== b.arc) || (a.dot !== b.dot) || Math.abs(a.lid - b.lid) > .3; if (jump) { f.arc = u < .5 ? a.arc : b.arc; f.dot = u < .5 ? a.dot : b.dot; f.lid = u < .5 ? a.lid : b.lid; f.lidA = u < .5 ? a.lidA : b.lidA; } return { f, wink: jump ? Math.abs(1 - 2 * u) : 1 }; }
  _mouth(T) { if (!this.talk) return null; for (const id of VO.order) { const L = VO.lines[id]; if (this.only && !this.only.includes(id) || L.speaker !== this.speaker || !L.vis || T < L.start - .05 || T > L.end + .12) continue; const s = Math.floor((T - L.start) * 30) / 30; let a = L.vis[0], b = null; for (const v of L.vis) { if (v[0] <= s) a = v; else { b = v; break; } } if (!a || s < L.vis[0][0]) return null; const u = b ? clamp((s - a[0]) / Math.max(.04, b[0] - a[0])) : 1; const A = VIS[a[1]] || VIS.x, k = (a[2] ?? 1) * (1 - .35 * smooth(.55, 1, u)); if (a[1] === 'x') return null; return [A[0], A[1] * k, A[2]]; } return null; }

  draw(t, T) {
    GLX ||= glInit(); let i = 0; while (i + 1 < this.track.length && this.track[i + 1].t <= t) i++; const P = loadPose(this.track[i].pose), R = P.rig; if (!R) return; this.cur = P.name;
    const S = this.h * this.p.scale, pad = this.pad, px = Math.round(S * pad * DPR), p = this.p; if (p.op <= 0.001 || S < 2) { this.box.style.display = 'none'; return; } this.box.style.display = ''; if (!this.box.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return; /* 整层看不见就别画 */
    if (!this.c) { this.c = document.createElement('canvas'); this.c.style.position = 'absolute'; this.box.appendChild(this.c); this.g = this.c.getContext('2d'); }
    const Q = this.crop, q01 = v => (v + (pad - 1) / 2) / pad; const cx0 = Q ? Math.max(0, Math.floor(q01(Q[0]) * px)) : 0, cy0 = Q ? Math.max(0, Math.floor(q01(Q[1]) * px)) : 0, cw = Q ? Math.min(px, Math.ceil(q01(Q[2]) * px)) - cx0 : px, chh = Q ? Math.min(px, Math.ceil(q01(Q[3]) * px)) - cy0 : px;
    if (this.c.width !== cw || this.c.height !== chh) { this.c.width = cw; this.c.height = chh; } const css = px / DPR; Object.assign(this.c.style, { width: cw / DPR + 'px', height: chh / DPR + 'px', left: -css / 2 + cx0 / DPR + 'px', top: -css * ((pad - 1) / 2 + (this.foot ?? .925)) / pad + cy0 / DPR + 'px' });
    this.box.style.opacity = p.op; this.box.style.transform = `translate(${p.x}px,${p.y}px) rotate(${p.rot}deg) scale(${(this.flip ? -1 : 1) * p.sx},${p.sy})`;
    // --- 动力学 ---
    const L = this.life * p.life, sd = this.seed * 2.39, w = 6.2832; const br = Math.sin(t * w * .27 + sd) * L * this.breath; const sq = this._spring(this.sq, t, 26, 9) * .085; const sw = this._spring(this.imp, t, 10.5, 2.6), sw2 = this._spring(this.imp, t, 15, 3.4); const nod = this._spring(this.nods, t, 13, 5);
    const lvl = this._level(T); // 说话音量带动头部轻点
    const headA = (p.head + Math.sin(t * w * .13 + sd) * 1.1 * L + noise1(t * .45, this.seed) * .9 * L + sw * 1.3) * Math.PI / 180, headDx = p.headX * R.headD, headDy = (p.headY + nod * .09 + lvl * -.022) * R.headD;
    const tailA = t_ => (Math.sin(t * w * .34 * 1 + sd - t_ * 1.5) * 6.5 * p.tailAmp * L + p.tail + sw2 * 16) * Math.PI / 180; const hairA = q => (Math.sin(t * w * .23 + sd - q * 1.9) * 2.3 * p.hairAmp * L + sw * 7.5) * Math.PI / 180; const ahoA = (Math.sin(t * w * .41 + sd) * 4 * p.ahoAmp * L + sw2 * 26 + nod * 9) * Math.PI / 180; const earA = (p.ear + sw * 11 + nod * 6) * Math.PI / 180;
    const [nx, ny] = R.neck, [hx, hy] = R.hc, fy = R.bbox[3], cx = (R.bbox[0] + R.bbox[2]) / 2, dn = R.dn, D = R.headD; const eLx = hx - dn[1] * D * .74 - dn[0] * D * .0, eLy = hy + dn[0] * D * .74 + dn[1] * D * .12, eRx = hx + dn[1] * D * .74, eRy = hy - dn[0] * D * .74 + dn[1] * D * .12;
    const rot = (o, X, Y, a) => { const c = Math.cos(a), s = Math.sin(a), dx = o[0] - X, dy = o[1] - Y; o[0] = X + dx * c - dy * s; o[1] = Y + dx * s + dy * c; }; const syB = 1 + br * .0045 - sq, sxB = 1 - br * .002 + sq * .8;
    const body = o => { const up = clamp((fy - o[1]) / (fy - R.bbox[1])); o[0] = cx + (o[0] - cx) * sxB + p.lean * up * up * .12; o[1] = fy + (o[1] - fy) * syB; };
    const { gl, loc, ap, au, cv } = GLX, G = R.G, geo = geoOf(G), pos = geo.pos; const o = [0, 0]; const off = (pad - 1) / 2, two = !!(P.mask && R.tailmx);
    if (cv.width < cw || cv.height < chh) { cv.width = Math.max(cv.width, cw); cv.height = Math.max(cv.height, chh); } gl.viewport(0, cv.height - chh, cw, chh); gl.enable(gl.SCISSOR_TEST); gl.scissor(0, cv.height - chh, cw, chh); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    if (two) { gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, texOf(P.mask)); gl.uniform1i(loc.mk, 1); gl.activeTexture(gl.TEXTURE0); } gl.bindTexture(gl.TEXTURE_2D, texOf(P)); const f = this.fx;
    gl.uniform4f(loc.fillc, f.fr, f.fg, f.fb, f.fa); gl.uniform4f(loc.rim, f.rr, f.rg, f.rb, f.ra); const rl = Math.hypot(f.rx, f.ry) * S, rk = f.rimFree ? 1 : Math.min(1, 7 / Math.max(.01, rl)); /* 边光最宽 7 像素；个子大时不描第二道，免得一圈一圈的 */ gl.uniform2f(loc.rimd, f.rx * rk * (this.flip ? -1 : 1), f.ry * rk); gl.uniform1f(loc.rim2, f.rimFree ? .5 : .5 * (1 - smooth(900, 1300, S))); gl.uniform4f(loc.outl, f.or, f.og, f.ob, f.oa); gl.uniform1f(loc.outw, f.ow / S); gl.uniform1f(loc.sat, f.sat); gl.uniform1f(loc.diss, f.diss); gl.uniform1f(loc.drain, f.drain);
    const wq = this.warp && (!this.warp.pose || this.warp.pose === P.name) ? this.warp : null, wv = wq && wq.fn(t); const pass = part => { let k = 0, v = 0; const tw = part !== 2 && R.tail, bw = part !== 1; for (let y = 0; y <= G; y++) for (let x = 0; x <= G; x++, v++) { o[0] = x / G; o[1] = y / G; if (tw) { const wt = part === 1 ? Math.min(1.25, Math.hypot(o[0] - R.tail[0], o[1] - R.tail[1]) / R.tailmx) : R.w_tail[v]; if (wt > .002) rot(o, R.tail[0], R.tail[1], tailA(wt) * wt); }
      if (bw) { const wa = R.w_aho[v], wr = R.w_hair[v], wh = R.w_head[v], l = R.w_earL[v], r = R.w_earR[v]; if (wa > .002 && R.aho) rot(o, R.aho[0], R.aho[1], ahoA * wa); if (wr > .002) rot(o, hx, hy, hairA(wr) * wr); if (l > .002) rot(o, eLx, eLy, -earA * l); if (r > .002) rot(o, eRx, eRy, earA * r); if (wh > .002) { rot(o, nx, ny, headA * wh); o[0] += headDx * wh; o[1] += headDy * wh; } } if (wq) { const kk = 1 - smooth(wq.r0, wq.r1, Math.hypot(x / G - wq.x, y / G - wq.y)); if (kk > .002) { o[0] += wv[0] * kk; o[1] += wv[1] * kk; } } body(o); pos[k++] = ((o[0] + off) / pad * px - cx0) / cw; pos[k++] = ((o[1] + off) / pad * px - cy0) / chh; }
      gl.uniform1f(loc.part, part); gl.uniform4f(loc.tint, f.tr, f.tg, f.tb, f.ta * (part === 1 ? p.tailOp : 1)); gl.bindBuffer(gl.ARRAY_BUFFER, geo.pb); gl.bufferData(gl.ARRAY_BUFFER, pos, gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(ap); gl.vertexAttribPointer(ap, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, geo.ub); gl.enableVertexAttribArray(au); gl.vertexAttribPointer(au, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, geo.ib); gl.drawElements(gl.TRIANGLES, geo.n, gl.UNSIGNED_SHORT, 0); };
    if (two) { if (p.tailOp > .01) pass(1); pass(2); } else pass(0);
    const g = this.g; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cw, chh); g.drawImage(cv, 0, 0, cw, chh, 0, 0, cw, chh);
    // --- 猫的眨眼（贴一块皮色 + 一条弧线） ---
    if (R.eyes && f.fa < .98 && f.diss < .35) { const bl = this._blink(t + 1.3); if (bl < .55 || this.shut) for (const [ex, ey, ew, eh] of R.eyes) { const at = (x, y) => { const q = [x, y]; rot(q, nx, ny, headA * (R.eyeW ?? 1)); body(q); return [(q[0] + off) * S * DPR, (q[1] + off) * S * DPR]; }; const A = at(ex, ey), B = at(ex + ew, ey), C = at(ex, ey + ew); g.setTransform(B[0] - A[0], B[1] - A[1], C[0] - A[0], C[1] - A[1], A[0] - cx0, A[1] - cy0); g.globalAlpha = f.ta; g.fillStyle = R.eyeSkin; g.beginPath(); g.ellipse(0, .02, .62, eh / ew * .78, 0, 0, 7); g.fill(); g.strokeStyle = '#5B3A24'; g.lineWidth = .13; g.lineCap = 'round'; g.beginPath(); g.moveTo(-.42, .02); g.quadraticCurveTo(0, .26, .42, .02); g.stroke(); g.globalAlpha = 1; } }
    // --- 五官 ---
    if (R.face && f.fa < .98 && f.diss < .35) { const F = R.face; const at = (dx, dy) => { const c = Math.cos(F.ang * Math.PI / 180), s = Math.sin(F.ang * Math.PI / 180); const q = [F.x + (dx * c - dy * s) * D, F.y + (dx * s + dy * c) * D]; rot(q, nx, ny, headA); q[0] += headDx; q[1] += headDy; body(q); return [(q[0] + off) * S * DPR, (q[1] + off) * S * DPR]; }; const A = at(0, 0), B = at(1, 0), C = at(0, 1); g.setTransform(B[0] - A[0], B[1] - A[1], C[0] - A[0], C[1] - A[1], A[0] - cx0, A[1] - cy0); this._drawFace(g, F, t, T); }
  }
  _level(T) { if (!this.talk) return 0; for (const id of VO.order) { const l = VO.lines[id]; if (this.only && !this.only.includes(id) || l.speaker !== this.speaker || !l.env || T < l.start || T > l.end) continue; const x = (T - l.start) * 60, i = Math.floor(x); return lerp(l.env[i] || 0, l.env[i + 1] || 0, x - i); } return 0; }
  /** 坐标系：原点 = 两腮红中点，单位 = 腮红间距，x 沿脸横轴，y 向下（取自横幅：眼距 .71、眼心 -.28、眼高 .394、眼宽 .149、嘴 +.104） */
  _drawFace(g, F, t, T) {
    const { f, wink } = this._face(t); const bl = Math.min(this._blink(t), wink); const col = c => { const q = this.fx; if (q.tr === 1 && q.tg === 1 && q.tb === 1 && q.sat === 1 && q.fa === 0 && !q.drain) return c; const n = parseInt(c.slice(1), 16); let r = n >> 16 & 255, gg = n >> 8 & 255, b = n & 255; const l = r * .299 + gg * .587 + b * .114; const qs = q.drain > .5 ? 0 : q.sat; r = lerp(l, r, qs) * q.tr; gg = lerp(l, gg, qs) * q.tg; b = lerp(l, b, qs) * q.tb; const m = (a, c2) => Math.round(clamp(lerp(a / 255, c2, q.fa)) * 255); return `rgb(${m(r, q.fr)},${m(gg, q.fg)},${m(b, q.fb)})`; };
    const yaw = F.yaw + (this.p.yaw || 0), pit = F.pitch + (this.p.pitch || 0); g.lineCap = 'round'; g.lineJoin = 'round'; const mv = noise1(t * .8, this.seed + 9) * .008, lx = f.lx + mv + (this.p.lookX || 0) * .17, ly = f.ly + (this.p.lookY || 0) * .07;
    if (f.blush > .01) for (const s of [-1, 1]) { g.save(); g.globalAlpha = .55 * f.blush; g.fillStyle = col('#E4707F'); g.beginPath(); g.ellipse(s * .5, 0, .125, .068, 0, 0, 7); g.fill(); g.strokeStyle = col('#C9475A'); g.lineWidth = .012; for (const k of [-1, 0, 1]) { g.beginPath(); g.moveTo(s * .5 + k * .05 + .014, -.032); g.lineTo(s * .5 + k * .05 - .014, .032); g.stroke(); } g.restore(); }
    if (f.gloom > .01) { g.save(); g.globalAlpha = f.gloom * .5; g.strokeStyle = col('#3B4E8C'); g.lineWidth = .014; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(.18 + i * .06, -.62); g.lineTo(.18 + i * .06, -.62 + .16 + .05 * Math.sin(i * 2.3)); g.stroke(); } g.restore(); }
    for (const s of [-1, 1]) {
      const far = clamp(yaw * s, 0, 1); let ex = s * .355 * (1 - .10 * Math.abs(yaw)) + yaw * .12 + lx; if (ex * s > .425) ex = s * (.425 + (ex * s - .425) * .15); /* 外侧那只眼不许跑出脸 */ const ey = -.28 + pit * .16 + ly, w = .149 * f.w * (1 - .3 * far), h = .394 * f.h; g.save(); g.translate(ex, ey); g.fillStyle = g.strokeStyle = col(this.ink || '#1B1B22'); const iris = (y0, y1) => { if (!this.iris) return; g.save(); g.clip(); g.fillStyle = col(this.iris); const Hh = y1 - y0, m = .019, R = w / 2 - m, a0 = y0 + Hh * .46; g.beginPath(); g.moveTo(-R, a0); g.quadraticCurveTo(0, a0 - Hh * .10, R, a0); g.lineTo(R, y1 - m - R); g.arc(0, y1 - m - R, R, 0, Math.PI); g.closePath(); g.fill(); g.restore(); };
      if (f.arc) { const a = f.arc > 0 ? 1 : -1, k = Math.max(.0, wink); g.lineWidth = .052; g.beginPath(); g.moveTo(-.115 * (1 - .3 * far), a * .05 * k); g.quadraticCurveTo(0, -a * .105 * k, .115 * (1 - .3 * far), a * .05 * k); g.stroke(); }
      else if (f.dot > .5) { g.beginPath(); g.ellipse(0, 0, .042, .05 * Math.max(.15, bl), 0, 0, 7); g.fill(); if (f.glint > .02 && bl > .5) { g.fillStyle = col('#FFFFFF'); g.globalAlpha = clamp(f.glint) * .92; g.beginPath(); g.arc(.014, -.018, .0145, 0, 7); g.fill(); g.globalAlpha = 1; } }
      else {
        const lid = clamp(f.lid), hh = h * bl; if (hh < .055) { g.lineWidth = .045; g.beginPath(); g.moveTo(-w * .62, .02); g.quadraticCurveTo(0, .05, w * .62, .02); g.stroke(); }
        else { const top = -h / 2 + (h - hh) * .62, r = Math.min(w / 2, hh / 2); g.beginPath(); if (lid > .01) { const ya = Math.tan(f.lidA * Math.PI / 180) * w * s * -1, y0 = top + hh * lid; g.moveTo(-w / 2, y0 - ya / 2); g.lineTo(w / 2, y0 + ya / 2); g.lineTo(w / 2, top + hh - r); g.arc(0, top + hh - r, w / 2, 0, Math.PI); g.closePath(); g.fill(); iris(y0, top + hh); g.lineWidth = .03; g.beginPath(); g.moveTo(-w * .74, y0 - ya * .74); g.lineTo(w * .74, y0 + ya * .74); g.stroke(); } else { g.roundRect(-w / 2, top, w, hh, r); g.fill(); iris(top, top + hh); }
          if (f.glint > .02 && bl > .5 && lid < .66) { g.fillStyle = col('#FFFFFF'); g.globalAlpha = clamp(f.glint) * .92; const gr = .030 * (f.glint > 1 ? 1 + (f.glint - 1) * .55 : 1) * (1 - .3 * smooth(.35, .66, lid)), gy = top + hh * lid + Math.max(gr * 1.25 + .018, hh * .2 * (1 - lid * .5)); g.beginPath(); g.ellipse(w * .12, gy, gr, gr * 1.25, 0, 0, 7); g.fill(); if (f.glint > 1.2) { g.beginPath(); g.ellipse(-w * .15, top + hh * .74, gr * .55, gr * .6, 0, 0, 7); g.fill(); } g.globalAlpha = 1; } }
      }
      if (f.bo > .01) { g.globalAlpha = f.bo; g.strokeStyle = col(this.brow || '#2F5FA8'); g.lineWidth = .026; const by = -.262 - f.b, a = f.ba * Math.PI / 180 * s, bw = .092 * (1 - .3 * far); g.beginPath(); g.moveTo(-Math.cos(a) * bw, by + Math.sin(a) * bw); g.lineTo(Math.cos(a) * bw, by - Math.sin(a) * bw); g.stroke(); g.globalAlpha = 1; }
      if (f.tear > .02) { g.fillStyle = col('#8FDCFF'); const k = (t * .7 + (s > 0 ? .35 : 0)) % 1; g.globalAlpha = f.tear * (1 - k * k); g.beginPath(); const ty = .16 + k * .3; g.moveTo(0, ty - .06); g.bezierCurveTo(.05, ty, .045, ty + .06, 0, ty + .06); g.bezierCurveTo(-.045, ty + .06, -.05, ty, 0, ty - .06); g.fill(); g.globalAlpha = 1; }
      g.restore();
    }
    if (this.mole) { g.fillStyle = col(this.ink || '#1B1B22'); g.beginPath(); g.arc(this.mole[0] + yaw * .15, this.mole[1], .0135, 0, 7); g.fill(); }
    if (this.noMouth) return;
    // 嘴
    const vis = this._mouth(T), mx = yaw * .15 + lx * .5, my = .104 + pit * .13; g.save(); g.translate(mx, my); const M = MOUTH[f.m] || MOUTH.flat; g.strokeStyle = col(this.lip || '#C46A74'); g.lineWidth = .026;
    const open = (w, h, rnd, curve) => { g.fillStyle = col('#A8404F'); g.beginPath(); if (rnd > .85) g.ellipse(0, h * .5 - .01, w / 2, Math.max(.012, h / 2), 0, 0, 7); else { g.moveTo(-w / 2, 0); g.quadraticCurveTo(0, curve, w / 2, 0); g.bezierCurveTo(w / 2, h * .85, w * .22, h, 0, h); g.bezierCurveTo(-w * .22, h, -w / 2, h * .85, -w / 2, 0); g.closePath(); } g.fill(); if (h > .055) { g.save(); g.clip(); g.fillStyle = col('#F08F98'); g.beginPath(); g.ellipse(0, h * 1.02, w * .34, h * .42, 0, 0, 7); g.fill(); g.restore(); } };
    if (vis && vis[1] > .012) open(vis[0], vis[1], vis[2], (M[1] || 0) * -.5); else if (vis) { g.beginPath(); g.moveTo(-.04, 0); g.quadraticCurveTo(0, M[1] * .6, .04, 0); g.stroke(); }
    else if (M[2] > 0) open(M[0], f.m === 'grin' ? .1 : f.m === 'open' ? .12 : f.m === 'shout' ? .13 : f.m === 'o' ? .12 : .055, f.m.startsWith('o') && f.m !== 'open' ? 1 : .5, f.m === 'grin' ? .02 : f.m === 'shout' ? -.03 : .01);
    else if (f.m === 'cat') { g.beginPath(); g.moveTo(-.085, -.012); g.quadraticCurveTo(-.045, .045, 0, 0); g.quadraticCurveTo(.045, .045, .085, -.012); g.stroke(); }
    else if (f.m === 'wavy') { g.beginPath(); g.moveTo(-.075, .008); g.quadraticCurveTo(-.045, -.028, -.018, .004); g.quadraticCurveTo(.01, .032, .035, .0); g.quadraticCurveTo(.055, -.022, .078, .004); g.stroke(); }
    else if (f.m === 'smirk') { g.beginPath(); g.moveTo(-.05, .006); g.quadraticCurveTo(.02, .035, .07, -.024); g.stroke(); }
    else { const w2 = M[0] / 2; g.beginPath(); g.moveTo(-w2, -M[1] * .4); g.quadraticCurveTo(0, M[1] * 1.2, w2, -M[1] * .4); g.stroke(); }
    g.restore();
    if (f.sweat > .02) { g.save(); g.globalAlpha = clamp(f.sweat); g.fillStyle = col('#8FDCFF'); const k = (t * .55) % 1; g.translate(.66, -.52 + k * .16); g.beginPath(); g.moveTo(0, -.09); g.bezierCurveTo(.075, 0, .06, .085, 0, .085); g.bezierCurveTo(-.06, .085, -.075, 0, 0, -.09); g.fill(); g.restore(); }
    if (f.anger > .02) { g.save(); g.globalAlpha = clamp(f.anger); g.translate(.62, -.95); const k = 1 + Math.sin(t * 17) * .06; g.scale(k, k); g.strokeStyle = col('#E5484D'); g.lineWidth = .036; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { g.beginPath(); g.moveTo(a * .025, b * .105); g.quadraticCurveTo(a * .03, b * .03, a * .105, b * .025); g.stroke(); } g.restore(); }
  }
}
