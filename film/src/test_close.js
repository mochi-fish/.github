import { scene, W, H } from './core/film.js'; import { Puppet } from './core/puppet.js';
scene({ id: 'cl', start: 0, end: 8, bg: '#FFF3DF', build(ctx) {
  const { tl } = ctx; const a = new Puppet(ctx, { pose: 'crossed', hi: true, face: 'annoyed', x: 560, y: 2130, h: 2500, crop: [.1, .02, .9, .62], talk: false }); a.stare(0, 8); tl.fromTo(a.p, { lookX: 1 }, { lookX: 0, duration: .06 }, 1); a.face(2, 'sulk'); a.face(3, 'angry'); a.swing(3, 2.4); a.face(5, 'polite');
  const b = new Puppet(ctx, { pose: 'reach', face: 'cry', x: 1500, y: 1000, h: 760, seed: 4, talk: false }); tl.to(b.fx, { drain: 1.1, duration: 3 }, 1); tl.to(b.p, { tailAmp: 0, ahoAmp: 0, duration: 1 }, 3);
} });
