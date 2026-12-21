import { scene } from './core/film.js'; import { Puppet } from './core/puppet.js';
scene({ id: 'a', start: 0, end: 1, bg: '#BFE0F7', build(ctx) { const p = new Puppet(ctx, { pose: 'idle', face: 'soft', x: 960, y: 1900, h: 2050, seed: 3, talk: false }); p.stare(0, 1); } });
