import { scene } from './core/film.js'; import { Puppet } from './core/puppet.js';
scene({ id: 'pt', start: 0, end: 6, bg: 'radial-gradient(circle at 50% 40%,#1b4f86,#061423 75%)', build(ctx) {
  const { tl, post } = ctx; ctx.el('div.abs.round', { left: 120, top: 80, fontSize: 200, color: '#fff' }, ctx.root, '大肥鱼'); const p = new Puppet(ctx, { pose: 'idle', face: 'neutral', x: 960, y: 1040, h: 950 }); p.fx.ra = .9; p.fx.rx = .012; p.fx.ry = -.012;
  p.pose(1, 'tailswing', { face: 'angry' }); ctx.hit(1.05, { shake: 26, zoom: .06, ca: 14, flash: .5 }); tl.fromTo(post, { ripple: 1, rippleT: 0 }, { ripple: 0, rippleT: 1, duration: 1, ease: 'power2.out', immediateRender: false }, 1.05); ctx.mb(1, 1.4, 6);
  tl.to(p.p, { x: 1500, duration: .5, ease: 'whip' }, 2.2); ctx.mb(2.2, 2.7, 8, .8); p.pose(2.5, 'refuse', { face: 'no' });
  tl.fromTo(post, { zoomBlur: 0 }, { zoomBlur: .3, duration: .3, ease: 'power2.in' }, 3.4).to(post, { zoomBlur: 0, duration: .3 }, 3.7); tl.to(post, { dirBlur: 120, duration: .15 }, 4.3).to(post, { dirBlur: 0, duration: .25 }, 4.45); tl.set(post, { glitch: .8 }, 5).set(post, { glitch: 0 }, 5.4); tl.set(post, { bloom: .8, bloomThresh: .6 }, 0); tl.set(post, { vignette: .5 }, 0);
} });
