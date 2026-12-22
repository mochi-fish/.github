// drive.mjs <臂> <corpus.json> <输出.jsonl> [从第几轮] [到第几轮] —— 桌面一轮一轮说话，每轮等跑完
import fs from 'node:fs'
import { call } from '/srv/lab/harness/lib/ctl.mjs'
const [arm, corpus, out, a = '1', b = '9999'] = process.argv.slice(2)
const C = JSON.parse(fs.readFileSync(corpus)); let bad = 0
for (const t of C.turns.filter((t) => t.i >= +a && t.i <= +b)) {
  let r; try { r = await call(`/srv/lab/homes/${arm}/rig/ctl.sock`, 'POST', '/say', { via: 'desktop', text: t.owner, quietMs: 250, timeoutMs: 15000 }) } catch (e) { r = { error: e.message, requests: [] } }
  const q = r.requests.map((x) => [x.seq, x.rule, x.reply?.error ? 'ERR' : '', x.promptTokensEst])
  fs.appendFileSync(out, JSON.stringify({ i: t.i, nail: t.nail?.id, ms: r.ms, timedOut: r.timedOut, error: r.error, q }) + '\n')
  if (r.timedOut || r.error) { if (++bad >= 4) { console.log('连着四次没跑成，停在第', t.i, '轮'); break } } else bad = 0
}
console.log('跑完')
