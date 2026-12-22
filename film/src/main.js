// 全片装配：镜头顺序来自 data/cut.json；缺的、写坏的镜头用占位卡顶上，不连累别人
import { setCut, scene } from './core/film.js'; import './core/beats.js';
const cut = await (await fetch('/data/cut.json?' + Math.floor(performance.now()))).json(); setCut(cut);
const only = new URLSearchParams(location.search).get('scenes')?.split(',').filter(Boolean) || []; const extra = ['subs', 'marks', 'hud'];
for (const id of [...Object.keys(cut), ...extra]) { if (only.length && !only.includes(id)) { if (cut[id]) scene({ id, ...cut[id], build() { } }); continue; }
  try { await import(`./scenes/${id}.js`); } catch (e) { const miss = /Failed to fetch|Importing a module/.test(String(e)); if (!miss) { console.error('镜头 ' + id + ' 出错：' + (e.stack || e)); if (only.includes(id)) throw e; } if (cut[id]) scene({ id, ...cut[id], bg: '#33424f', build(ctx) { const d = ctx.el('div.abs.round', { left: 0, top: 460, width: 1920, textAlign: 'center', fontSize: 90, color: '#fff' }, ctx.root, id + '（还没做）'); void d; } }); } }
