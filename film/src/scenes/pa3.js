// 【现在不在片子里】数还没测完，07z_pa2 / 09z_pa3 两个 json 挪到了 vo/hold/，cut.json 里没有它们，hud、marks、b10、配乐都会自己跳过。
// 装回来：填好下面的 q、sub、rows、note，删掉 stub: true → 把 json 挪回 vo/scenes/ → 跑 retime.sh → GATE=2 node tools/plates.cjs /src/main.js pa3_end pa3 → el/music_cut.py 重排配乐
// pa3 实测纸三：过了半个月，换新会话。【占位】数、行、小字都等实测结果。纸轻轻放下来，留到最后一帧，由 b10 的红幕布盖住
import { scene, W, H, CUT } from '../core/film.js'; import { proof } from './proof.js';
scene({ id: 'pa3', ...CUT.pa3, bg: '#050B16', build(ctx) {
  const B = ctx.b, pl = ctx.plate('b09_end', -1 / 60); if (pl) { const i = ctx.el('img.abs', { left: 0, top: 0, width: W, height: H }); i.src = pl.src; }
  proof(ctx, { stub: true, enter: { t: B('lay'), style: 'lay' },
    q: '过了半个月，新会话里还是她吗', sub: '（测了什么，一行小字）',
    rows: [{ label: '（别家做法）', who: 'other', total: 20, got: 0, t: B('r1'), te: B('r1e') }, { label: '她', who: 'her', total: 20, got: 0, t: B('r2'), te: B('r2e') }],
    note: null });
  ctx.plate('pa3_end', ctx.dur - 1 / 60);
} });
