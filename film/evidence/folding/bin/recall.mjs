// recall.mjs <臂> <corpus> <输出.jsonl> —— 剧本跑完以后，30 句钉子话一句一句问她翻不翻得到
import fs from 'node:fs'
import { call } from '/srv/lab/harness/lib/ctl.mjs'
const [arm, corpus, out, a = '1', b = '99'] = process.argv.slice(2) // 从第几句到第几句
for (const t of JSON.parse(fs.readFileSync(corpus)).turns.filter((t) => t.nail && t.nail.id >= +a && t.nail.id <= +b)) {
  let r; try { r = await call(`/srv/lab/homes/${arm}/rig/ctl.sock`, 'POST', '/say', { via: 'desktop', text: `你以前是不是说过一句什么来着？翻翻看。【翻旧话】{"id":${t.nail.id}}`, quietMs: 250, timeoutMs: 15000 }) } catch (e) { r = { error: e.message, requests: [] } }
  fs.appendFileSync(out, JSON.stringify({ id: t.nail.id, ms: r.ms, error: r.error, timedOut: r.timedOut, q: r.requests.map((x) => [x.seq, x.rule, x.reply?.tools?.map((y) => y.name + ' ' + JSON.stringify(y.args)).join(';') || x.reply?.text || JSON.stringify(x.reply?.error)?.slice(0, 80)]) }) + '\n')
}
console.log('翻完')
