import { scene, CUT } from '../core/film.js'; import { subtitles } from '../core/props.js';
const end = Math.max(...Object.values(CUT).map(c => c.end)); scene({ id: 'subs', start: 0, end, z: 990, build(ctx) { ctx.root.style.pointerEvents = 'none'; subtitles(ctx); } });
