import { scene } from './core/film.js'; import { Puppet } from './core/puppet.js';
const S = await (await fetch('/data/aud.json')).json();
for (const [i, s] of S.entries()) scene({ id: 'aud' + s.k, start: s.start, end: s.end, bg: ['#E6EDF5', '#FDEFE6', '#E3F3EE', '#EFEAF8'][i], build(ctx) {
  const v = ctx.vo('aud' + s.k), w = v.words, at = c => w[v.words.map(x => x.c).join('').indexOf(c)]?.t ?? 0;
  const b = ctx.el('div.abs.round', { left: 130, top: 170, fontSize: 620, lineHeight: 1, color: ['#2A78D6', '#EB6834', '#1BAF7A', '#7C5CD6'][i] }, ctx.root, s.k); ctx.tl.from(b, { y: 120, opacity: 0, duration: .5, ease: 'settle' }, 0);
  ctx.el('div.abs.round', { left: 150, top: 820, fontSize: 52, color: '#0E1C24' }, ctx.root, s.desc);
  const p = new Puppet(ctx, { pose: 'idle', face: 'neutral', x: 1330, y: 1050, h: 1010, seed: i + 3 }); p.pose(at('不要') - .08, 'refuse', { face: 'no' }); p.pose(at('开头') - .05, 'crossed', { face: 'annoyed' }); p.face(at('这段') - .05, 'sulk'); p.pose(at('谁肥') - .08, 'tailswing', { pop: 1.3, face: 'angry' }); p.pose(at('然后') - .2, 'idle', { pop: .6, face: 'soft' }); p.face(at('怎么'), 'sparkle');
  const T = [['不要', '不要。'], ['开头', '开头就让我失忆？'], ['这段', '这段我不演。'], ['谁肥', '谁肥了！'], ['然后', '然后呢？'], ['麻薯怎', '麻薯怎么了？']]; const sub = ctx.el('div.abs.round', { left: 0, width: 1920, top: 960, textAlign: 'center', fontSize: 64, color: '#fff', WebkitTextStroke: '10px #24376E', paintOrder: 'stroke fill' }); ctx.draw(t => { let x = ''; for (const [k, y] of T) if (t >= at(k) - .05) x = y; sub.textContent = x; });
} });
