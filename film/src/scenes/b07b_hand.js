// b07 后半私有：她的小手（和立绘同一套平涂配色）。先画到离屏画布当贴图，镜头里只挪位置，省渲染
import { hash, noise1 } from '../core/film.js';
const SK = '#FEE0D6', SKD = '#F6C4B8', LN = '#E9A99C', NV = '#22376B', NVD = '#182850', NVL = '#34508F', CF = '#F7F8FE', CFD = '#D5DBEE';
/** 一根胖手指：沿折线 P 的胶囊 */
const finger = (g, P, r, col = SK, edge = true) => { g.lineCap = g.lineJoin = 'round'; const path = () => { g.beginPath(); g.moveTo(...P[0]); if (P.length === 3) g.quadraticCurveTo(...P[1], ...P[2]); else g.lineTo(...P[1]); }; if (edge) { g.strokeStyle = LN; g.lineWidth = r * 2 + 5; path(); g.stroke(); } g.strokeStyle = col; g.lineWidth = r * 2; path(); g.stroke(); };
const nail = (g, x, y, a) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = 'rgba(255,246,242,.75)'; g.beginPath(); g.ellipse(0, 0, 12, 8.500, 0, 0, 7); g.fill(); g.restore(); };
/** 袖子 + 白边：从 (x,y) 沿角度 a 伸出去 L 长，w 袖口半宽 */
function arm(g, x, y, a, L, w) {
  g.save(); g.translate(x, y); g.rotate(a); const G = g.createLinearGradient(0, -w * 1.6, 0, w * 1.6); G.addColorStop(0, NVL); G.addColorStop(.35, NV); G.addColorStop(1, NVD); g.fillStyle = G; g.beginPath(); g.moveTo(40, -w * 1.02); g.bezierCurveTo(L * .3, -w * 1.5, L * .6, -w * 1.75, L, -w * 1.9); g.lineTo(L, w * 1.9); g.bezierCurveTo(L * .6, w * 1.7, L * .3, w * 1.45, 40, w * 1.02); g.closePath(); g.fill();
  g.strokeStyle = 'rgba(12,22,52,.55)'; g.lineWidth = 6; g.lineCap = 'round'; for (const [p, q, r, s, u, v] of [[120, -.72, 200, -.35, 250, .1], [130, .8, 190, .62, 270, .56], [330, -1.1, 380, -.6, 390, -.1], [470, 1.05, 520, .5, 610, .3]]) { g.beginPath(); g.moveTo(p, q * w); g.quadraticCurveTo(r, s * w, u, v * w); g.stroke(); }
  g.fillStyle = CFD; const cuff = (o, k) => { g.beginPath(); g.moveTo(-34 + o, -w * .98 * k); const n = 5; for (let i = 0; i < n; i++) { const y0 = -w * .98 * k + i * w * 1.96 * k / n, y1 = y0 + w * 1.96 * k / n; g.bezierCurveTo(-64 + o, y0 + 4, -64 + o, y1 - 4, -34 + o, y1); } g.lineTo(62 + o, w * 1.14 * k); g.quadraticCurveTo(76 + o, 0, 62 + o, -w * 1.14 * k); g.closePath(); g.fill(); }; cuff(10, 1.03); g.fillStyle = CF; cuff(0, 1); g.strokeStyle = CFD; g.lineWidth = 5; for (const k of [-.5, -.1, .32, .68]) { g.beginPath(); g.moveTo(-16, k * w); g.quadraticCurveTo(18, k * w * 1.04, 48, k * w * 1.12); g.stroke(); } g.restore();
}
/** 蜡笔：笔尖在原点，笔身朝 +x。broken=笔芯断了 */
function crayonBody(g, broken) {
  const G = g.createLinearGradient(0, -30, 0, 30); G.addColorStop(0, '#6FA6F4'); G.addColorStop(.3, '#3D7FE2'); G.addColorStop(.75, '#2A62C2'); G.addColorStop(1, '#1D4796');
  g.fillStyle = G; g.beginPath(); if (broken) { g.moveTo(30, -15); g.lineTo(37, -7); g.lineTo(28, -1); g.lineTo(38, 6); g.lineTo(31, 15); } else { g.moveTo(3, -4); g.quadraticCurveTo(-5, 0, 3, 5); } g.lineTo(62, 28); g.lineTo(520, 28); g.quadraticCurveTo(532, 0, 520, -28); g.lineTo(62, -28); g.closePath(); g.fill(); if (broken) { g.fillStyle = '#9CC4FA'; g.beginPath(); g.moveTo(30, -15); g.lineTo(37, -7); g.lineTo(28, -1); g.lineTo(38, 6); g.lineTo(31, 15); g.lineTo(42, 12); g.lineTo(48, 0); g.lineTo(42, -12); g.fill(); }
  const P = g.createLinearGradient(0, -31, 0, 31); P.addColorStop(0, '#E6F1FF'); P.addColorStop(.35, '#BCD8FB'); P.addColorStop(1, '#7FA9DE'); g.fillStyle = P; g.fillRect(92, -31, 396, 62); g.fillStyle = '#2A62C2'; g.fillRect(100, -31, 7, 62); g.fillRect(472, -31, 7, 62); g.fillStyle = 'rgba(255,255,255,.5)'; g.fillRect(64, -20, 456, 6);
}
/** 握笔的手（俯视）：原点=笔尖 */
export function drawHold(g, { broken = false } = {}) {
  arm(g, 468, 196, .30, 1100, 112);
  finger(g, [[330, 190], [240, 190], [186, 128]], 36, SKD); finger(g, [[330, 150], [226, 142], [160, 88]], 37);
  crayonBody(g, broken);
  g.fillStyle = SK; g.beginPath(); g.moveTo(250, -44); g.bezierCurveTo(330, -112, 452, -40, 500, 92); g.bezierCurveTo(520, 190, 470, 290, 402, 288); g.bezierCurveTo(320, 280, 262, 214, 252, 150); g.bezierCurveTo(236, 80, 214, 0, 250, -44); g.fill();
  g.strokeStyle = LN; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(262, 176); g.quadraticCurveTo(284, 214, 322, 236); g.stroke();
  finger(g, [[330, 118], [232, 104], [150, 34]], 39); g.fillStyle = SK; g.beginPath(); g.ellipse(352, 112, 64, 60, .3, 0, 7); g.fill(); nail(g, 143, 26, .75);
  finger(g, [[332, -20], [240, -84], [128, -18]], 36); g.fillStyle = SK; g.beginPath(); g.ellipse(350, 6, 62, 60, 0, 0, 7); g.fill(); nail(g, 122, -14, -.6);
  g.strokeStyle = LN; g.lineWidth = 4.500; for (const [a, b, c, d] of [[222, -70, 238, -50], [214, 78, 232, 66]]) { g.beginPath(); g.moveTo(a, b); g.lineTo(c, d); g.stroke(); }
}
/** 侧着捏东西的手：原点=捏住的那条边，手从左下来（右手用 scaleX -1）。thumb=false 时先画一遍底下的四指，东西画完再单画拇指 */
export function drawSide(g, { part = 'back' } = {}) {
  if (part === 'back') { arm(g, -214, 118, 2.62, 1000, 100); for (let i = 3; i >= 0; i--) finger(g, [[-150, 14 + i * 36], [-60, -34 + i * 40], [24 - i * 5, -30 + i * 44]], 26, i % 2 ? '#FCD8CC' : SK); g.fillStyle = SK; g.beginPath(); g.moveTo(-96, -52); g.bezierCurveTo(-190, -76, -262, 10, -256, 96); g.bezierCurveTo(-250, 180, -170, 200, -96, 150); g.bezierCurveTo(-70, 96, -72, 0, -96, -52); g.fill(); } else { finger(g, [[-150, 42], [-70, -40], [44, -6]], 32); g.fillStyle = SK; g.beginPath(); g.ellipse(-152, 52, 50, 46, 0, 0, 7); g.fill(); nail(g, 50, -8, .25); }
}
/** 画成离屏贴图。返回 {cv, ox, oy}（原点在图里的位置）；shade=打一层灯光明暗；shadow>0 = 改成一团模糊影子 */
export function sprite(draw, { w, h, ox, oy, a = 0, k = 1, flip = 1, shadow = 0, light = null } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); g.translate(ox, oy); g.rotate(a); g.scale(k * flip, k); draw(g); g.setTransform(1, 0, 0, 1, 0, 0);
  if (light) { g.globalCompositeOperation = 'source-atop'; const G = g.createLinearGradient(...light.dir); light.stops.forEach(([o, q]) => G.addColorStop(o, q)); g.fillStyle = G; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'source-over'; }
  if (!shadow) return c; const d = document.createElement('canvas'); d.width = w; d.height = h; const q = d.getContext('2d'); q.filter = `blur(${shadow}px)`; q.drawImage(c, 0, 0); q.filter = 'none'; q.globalCompositeOperation = 'source-in'; q.fillStyle = '#2A1626'; q.fillRect(0, 0, w, h); return d;
}
void hash; void noise1;
