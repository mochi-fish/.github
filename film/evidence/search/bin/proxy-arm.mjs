// 跑一臂「折叠代理」（billion-context / trillion-context 的 npm 产物）：起真的代理进程 → 送一个月的对话 → 用它自己的 compress 工具按天折 → 用它自己的 search_context 逐题搜。
// 走的是包里自带的宿主插件口（/__bili/plugin/tool），DSH 里装它们时，她翻旧话调的就是这个口。
// 用法（必须在 inlab 里）：node proxy-arm.mjs <包入口 index.js> <数据目录> <输出.json> <家目录> <端口> [配置 JSON]
import http from 'node:http'
import { spawn } from 'node:child_process'
import { mkdirSync, writeFileSync, readFileSync, rmSync } from 'node:fs'
import { join } from 'node:path'
const [entry, dataDir, outFile, home, portS, cfgS = '{}', foldDaysS = '1'] = process.argv.slice(2)
const port = Number(portS); const upPort = port + 1; const foldDays = Number(foldDaysS)
rmSync(home, { recursive: true, force: true }); mkdirSync(home, { recursive: true })
const C = JSON.parse(readFileSync(join(dataDir, 'corpus.json'), 'utf8')); const Q = JSON.parse(readFileSync(join(dataDir, 'questions.json'), 'utf8'))
const up = http.createServer((req, res) => { const bs = []; req.on('data', (c) => bs.push(c)); req.on('end', () => { lastBody = Buffer.concat(bs).toString('utf8'); res.writeHead(200, { 'content-type': 'application/json' }); res.end(JSON.stringify({ id: 'x', object: 'chat.completion', choices: [{ index: 0, message: { role: 'assistant', content: '嗯' }, finish_reason: 'stop' }], usage: { prompt_tokens: 50000, completion_tokens: 1, total_tokens: 50001 } })) }) })
let lastBody = ''
await new Promise((ok) => up.listen(upPort, '127.0.0.1', ok))
const cfg = join(home, 'config.json')
writeFileSync(cfg, JSON.stringify({ port, host: '127.0.0.1', upstream: `http://127.0.0.1:${upPort}`, autoUpdate: false, advisoryCheck: false, releaseNotesCheck: false, ...JSON.parse(cfgS) }))
const env = { ...process.env, HOME: home, XDG_CONFIG_HOME: join(home, 'c'), XDG_DATA_HOME: join(home, 'd'), XDG_STATE_HOME: join(home, 's'), XDG_CACHE_HOME: join(home, 'k'), BILI_CONFIG_FILE: cfg }
let log = ''
const child = spawn(process.execPath, [entry, 'start', '--port', String(port)], { env, cwd: home, stdio: ['ignore', 'pipe', 'pipe'] })
child.stdout.on('data', (d) => { log += d }); child.stderr.on('data', (d) => { log += d })
const base = `http://127.0.0.1:${port}`
const die = (m) => { console.error(m, '\n', log.slice(-3000)); child.kill(); process.exit(1) }
let healthy = false
for (let i = 0; i < 100 && !healthy; i++) { await new Promise((r) => setTimeout(r, 150)); try { healthy = (await fetch(`${base}/__bili/plugin/manifest`)).ok } catch {} }
if (!healthy) die('代理没起来')
const conv = 'recall-test'
const tool = async (name, args) => { const r = await fetch(`${base}/__bili/plugin/tool`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ conversationId: conv, tool: name, args }) }); return r.json() }
// 尾巴：最近那一段它们都不让折，所以在后面垫一段和语料无关的占位话，让一个月的内容全部可以折进去
const tail = []; for (let i = 0; i < 40; i++) tail.push({ role: 'user', content: `尾巴 ${i} ${'垫垫'.repeat(200)}` }, { role: 'assistant', content: `尾巴回 ${i} ${'垫垫'.repeat(200)}` })
const messages = [{ role: 'system', content: '你是大肥鱼。' }, ...C.lines.map((l) => ({ role: l.who === '她' ? 'assistant' : 'user', content: l.full })), ...tail, { role: 'user', content: '在吗' }]
const send = async () => { const r = await fetch(`${base}/bili/http://127.0.0.1:${upPort}/v1/chat/completions`, { method: 'POST', headers: { 'content-type': 'application/json', 'x-bili-plugin': 'recall-test/1', 'x-bili-plugin-conversation': conv }, body: JSON.stringify({ model: 'fake-model', max_tokens: 64000, messages }) }); const t = await r.text(); if (!r.ok) die(`请求失败 ${r.status} ${t.slice(0, 400)}`) }
await send()
// 消息编号：从发给模型的那份请求里读代理自己标的 mNNNNN，对回我们的行
const sent = JSON.parse(lastBody).messages
const refOf = new Map(); let cur = 0 // 按顺序对：她连着说的两句，代理会并成一条消息，共用一个编号
const flat = (c) => typeof c === 'string' ? c : Array.isArray(c) ? c.map((p) => p.text ?? '').join('') : ''
for (const m of sent) { const t = flat(m.content); const ref = /\x3cacp[^\x3e]*\x3e(m\d+)\x3c\/acp\x3e/.exec(t)?.[1]; if (!ref) continue; while (cur < C.lines.length && t.includes(C.lines[cur].full)) refOf.set(C.lines[cur++].id, ref) }
if (process.env.DBG) { console.error('sent', sent.length, 'refs', refOf.size, JSON.stringify(sent.slice(1, 4))) }
const miss = C.lines.filter((l) => !refOf.has(l.id))
if (miss.length) die(`有 ${miss.length} 行没拿到编号，例：${miss[0].full}\n${JSON.stringify(sent.slice(0, 5)).slice(0, 1500)}`)
const receipts = []
const ranges = []
for (let i = 0; i < C.blocks.length; i += foldDays) { const g = C.blocks.slice(i, i + foldDays); ranges.push({ startId: refOf.get(g[0].from), endId: refOf.get(g.at(-1).to), topic: foldDays === 1 ? g[0].topic : `${g[0].topic} 到 ${g.at(-1).topic}`, summary: g.map((x) => x.summary).join('\n') }) }
// 它要求一次至少折 5000 字，一天不够；所以一次交 10 段，每段仍是独立的一块
for (let i = 0; i < ranges.length; i += 10) {
  const r = await tool('compress', { content: ranges.slice(i, i + 10) }); const txt = r.result ?? r.error ?? JSON.stringify(r); receipts.push(txt)
  if (!r.ok || /FAILED/.test(txt)) die(`折第 ${i} 段起失败：${txt.slice(0, 800)}`)
}
await send()
// 核对一：折叠以后发给模型的请求里，原话还剩几行（应该是 0）
const after = lastBody; const stillVisible = C.lines.filter((l) => l.text.length >= 8 && after.includes(JSON.stringify(l.full).slice(1, -1))).length
// 核对二：每一块都解开，看全月的话是不是一行不少都在它手里（这份就是它搜原话时用的底稿）
const status = (await tool('acp_status', {})).result ?? ''
let held = 0; const heldSet = new Set()
for (let b = 1; b <= Math.ceil(C.blocks.length / foldDays); b++) { const r = await tool('decompress', { blockId: `b${b}`, full: true }); const t = r.result ?? ''; for (const l of C.lines) if (t.includes(l.full)) { heldSet.add(l.id) } if (process.env.DBG && b === 1) console.error('DECOMP', t.slice(0, 600)) }
held = heldSet.size
const notHeld = C.lines.filter((l) => !heldSet.has(l.id)).map((l) => l.full)
const results = []; const t0 = performance.now()
for (const q of Q) { const t1 = performance.now(); const r = await tool('search_context', { query: q.q }); results.push({ id: q.id, ms: +(performance.now() - t1).toFixed(2), ok: r.ok, raw: r.result ?? r.error }) }
writeFileSync(outFile, JSON.stringify({ kind: 'proxy', entry, config: JSON.parse(cfgS), foldDays, blocks: C.blocks.length / foldDays, lines: C.lines.length, held, notHeld: notHeld.slice(0, 40), stillVisible, status: status.slice(0, 1500), receipt0: receipts[0], searchMs: +(performance.now() - t0).toFixed(1), results }, null, 1))
console.error(`${outFile}: 行 ${C.lines.length}，它手里 ${held}，折后仍可见 ${stillVisible}，搜 ${Q.length} 题 ${(performance.now() - t0).toFixed(0)}ms`)
if (process.env.DBG) console.error(log.slice(-1500))
child.kill(); up.close(); setTimeout(() => process.exit(0), 300)
