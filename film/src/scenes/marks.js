import { scene, CUT } from '../core/film.js';
// 「演示对话」角标，第一帧挂到最后一帧
const end = Math.max(...Object.values(CUT).map(c => c.end)); scene({ id: 'marks', start: 0, end, z: 980, build(ctx) { const L = CUT.b12.end - .81; const e = ctx.el('div.abs.sans', { left: 46, top: 34, height: 46, padding: '0 20px', lineHeight: '46px', borderRadius: 10, background: 'rgba(12,24,44,.46)', color: 'rgba(255,255,255,.94)', fontSize: 25, fontWeight: 700, letterSpacing: '.08em' }, ctx.root, '演示对话'); ctx.tl.set(e, { autoAlpha: 0 }, L); } });
