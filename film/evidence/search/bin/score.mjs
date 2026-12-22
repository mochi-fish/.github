// 判分。规则见 ../RULES.txt。用法：node score.mjs <根目录> <输出 summary.json> <种子>…
import { readFileSync, writeFileSync, existsSync } from 'node:fs'; import { join } from 'node:path'
const [root, outF, ...seeds] = process.argv.slice(2)
const ARMS = ['billion', 'billion-planaware', 'trillion', 'trillion-cjk', 'trillion-recommended', 'host', 'ltm', 'macro']
const norm = (s) => s.replace(/[【】\s]/g, '')
const split = (raw, re) => { const at = [...raw.matchAll(re)].map((m) => m.index); return at.map((a, i) => raw.slice(a, at[i + 1] ?? raw.length)) }
const entries = (arm, raw) => {
  if (!raw || /^ERROR/.test(raw)) return []
  if (arm === 'ltm') { const j = JSON.parse(raw); return (Array.isArray(j) ? j : j.results ?? j.records ?? j.hits ?? []).map((r) => { const t = (r.record ?? r).text; return { kind: '原话', text: t, day: /^\[(11-\d\d)/.exec(t)?.[1] } }) }
  if (arm === 'host') return split(raw, /^\d+\. seq \d+/gm).map((t) => ({ kind: /11月\d+日，/.test(t) ? '摘要' : '原话', text: t, day: /11-\d\d/.exec(norm(t))?.[0] }))
  if (arm === 'macro') return split(raw.split('（星图')[0], /^\[\d+\] \[/gm).map((t) => ({ kind: '原话', text: t, day: /\[(11-\d\d) \d\d:\d\d /.exec(t)?.[1] }))
  if (arm === 'trillion-cjk' || arm === 'trillion-recommended') { const b = raw.split(/^要看整块/m)[0]; const [o, s = ''] = b.split(/^你写的摘要：$/m); return [...split(o, /^\[\d+\] /gm).map((t) => ({ kind: '原话', text: t, block: Number(/\bb(\d+)\b/.exec(t)?.[1]) })), ...split(s, /^- b\d+/gm).map((t) => ({ kind: '摘要', text: t, block: Number(/b(\d+)/.exec(t)[1]) }))] }
  return split(raw, /^b\d+ \((?:T\d|original text)/gm).map((t) => ({ kind: /^b\d+ \(original text/.test(t) ? '原话' : '摘要', text: t, block: Number(/^b(\d+)/.exec(t)[1]) }))
}
const lcs = (a, b) => { let best = 0; let p = new Uint16Array(b.length + 1); for (let i = 1; i <= a.length; i++) { const c = new Uint16Array(b.length + 1); for (let j = 1; j <= b.length; j++) if (a[i - 1] === b[j - 1]) { c[j] = p[j - 1] + 1; if (c[j] > best) best = c[j] } p = c } return best }
const S = { rule: 'RULES.txt', seeds: {} }
for (const seed of seeds) {
  const d = join(root, `seed-${seed}`); const C = JSON.parse(readFileSync(join(d, 'corpus.json'))); const Q = JSON.parse(readFileSync(join(d, 'questions.json')))
  const byId = new Map(C.lines.map((l) => [l.id, l])); const dayBlock = new Map(C.blocks.map((b, i) => [b.day, i + 1])); const o = S.seeds[seed] = { lines: C.lines.length, questions: Q.length, arms: {} }; const detail = []
  for (const arm of ARMS) {
    const f = join(d, 'raw', `${arm}.json`); if (!existsSync(f)) continue
    const R = JSON.parse(readFileSync(f)); const a = o.arms[arm] = { held: R.held, lines: R.lines, all: null, byClass: {} }
    const zero = () => ({ of: 0, top1: 0, top5: 0, loose5: 0, day5: 0, none: 0, firstIsSummary: 0 }); a.all = zero(); const ms = [], ch = []
    for (const q of Q) {
      const r = R.results.find((x) => x.id === q.id); const E = entries(arm, r.raw).slice(0, 5); const gold = q.gold.map((i) => byId.get(i)); ms.push(r.ms); ch.push([...(arm === 'ltm' && !/^ERROR/.test(r.raw) ? E.map((e) => e.text).join('') : r.raw)].length)
      const has = (e) => e.kind === '原话' && gold.some((g) => norm(e.text).includes(norm(g.text)))
      const loose = (e) => e.kind === '原话' && gold.some((g) => lcs(norm(g.text), norm(e.text)) >= 0.6 * norm(g.text).length)
      const day = (e) => gold.some((g) => e.block ? e.block === dayBlock.get(g.day) : e.day === g.full.slice(1, 6))
      const v = { top1: E[0] ? has(E[0]) : false, top5: E.some(has), loose5: E.some(loose), day5: E.some(day), none: E.length === 0, firstIsSummary: E[0]?.kind === '摘要' }
      for (const t of [a.all, (a.byClass[q.cls] ??= zero())]) { t.of++; for (const k in v) if (v[k]) t[k]++ }
      detail.push({ arm, id: q.id, cls: q.cls, q: q.q, ...v })
    }
    ms.sort((x, y) => x - y); a.msMedian = ms[ms.length >> 1]; ch.sort((x, y) => x - y); a.charsMedian = ch[ch.length >> 1]
  }
  writeFileSync(join(d, 'judged.json'), JSON.stringify(detail))
  console.log(`\n种子 ${seed}：${C.lines.length} 行，${Q.length} 题`); console.log('臂 | 进索引 | 第一条就中 | 前五条里有 | 宽一档 | 指对那天 | 一条没给 | 首条是摘要 | 中位毫秒 | 回来的字数中位')
  for (const [k, a] of Object.entries(o.arms)) { const t = a.all; console.log(`${k} | ${a.held}/${a.lines} | ${t.top1} | ${t.top5} | ${t.loose5} | ${t.day5} | ${t.none} | ${t.firstIsSummary} | ${a.msMedian} | ${a.charsMedian}`) }
  console.log('分类（前五条里有 / 第一条就中）'); const cls = [...new Set(Q.map((q) => q.cls))]; console.log(['臂', ...cls].join(' | ')); for (const [k, a] of Object.entries(o.arms)) console.log([k, ...cls.map((c) => `${a.byClass[c].top5}/${a.byClass[c].top1}/${a.byClass[c].of}`)].join(' | '))
}
writeFileSync(outF, JSON.stringify(S, null, 1))
