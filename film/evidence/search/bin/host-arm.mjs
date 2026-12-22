// 宿主 DSH 自己的查旧话工具：@deepseek-ai/dsh-experimental-session-search 这一包（出厂关着、列表里不显示）里的两件，
// 按它自己的 cordis.patch.yml 配（path ':memory:'、openAt first-search），调的是它注册的 session_event_search 的 execute。
// 会话、索引、检索、排版全是宿主发布版代码；只有 tools / systemPrompt / agents 三个服务是我垫的最小壳（登记工具、告诉它「当前步从第几条开始」）。
// 用法（inlab 里）：node host-arm.mjs <宿主 node_modules/@deepseek-ai> <数据目录> <输出.json>
import { readFileSync, writeFileSync } from 'node:fs'; import { join } from 'node:path'; import { pathToFileURL } from 'node:url'
const [root, dataDir, outFile] = process.argv.slice(2)
const load = async (n) => import(pathToFileURL(join(root, n, 'lib/index.js')).href)
const { Context, Service } = await load('cordis')
const Data = (await load('dsh-session-data-persisted')).default; const Store = await load('dsh-session-store'); const Proj = await load('dsh-session-projection')
const Sql = await load('dsh-session-query-sqlite'); const Tool = await load('dsh-tool-session-query')
const C = JSON.parse(readFileSync(join(dataDir, 'corpus.json'), 'utf8')); const Q = JSON.parse(readFileSync(join(dataDir, 'questions.json'), 'utf8'))
const ctx = new Context(); const defs = new Map(); let stepSeq = 0
class Tools extends Service { constructor (c) { super(c, 'tools') } register (d) { defs.set(d.name, d); return () => {} } }
class Sys extends Service { constructor (c) { super(c, 'systemPrompt') } section () { return () => {} } getSectionOrder () { return 0 } }
class Agents extends Service { constructor (c) { super(c, 'agents') } turnBoundaryOf () { return { lastStepStartSeq: stepSeq } } }
const pick = (m, re) => m.default ?? Object.values(m).find((v) => typeof v === 'function' && re.test(v.name))
for (const P of [Tools, Sys, Agents, Data, pick(Proj, /Projection/), pick(Store, /^SessionStore$/)]) await ctx.plugin(P)
await ctx.plugin(pick(Sql, /Sqlite/), { path: ':memory:', openAt: 'first-search' }); await ctx.plugin(Tool, {})
await new Promise((r) => setTimeout(r, 300))
const id = 'session-recall-test'
const data = await ctx.sessionData.create(id, { cwd: process.env.HOME })
const s = ctx.sessions.prepare(data, { mode: 'create' }); ctx.sessions.enter(s); ctx.sessions.announce(s)
let n = 0; const seqOf = new Map(); const push = (...a) => { const e = s.append(...a); return (Array.isArray(e) ? e[0] : e)?.seq ?? s.seq - 1 }
push('turn/start', { turn: 1 }); push('step/start', { turn: 1, step: 1 })
let first, last
for (const l of C.lines) {
  const mid = `msg-${++n}`; const content = [{ type: 'text', text: l.full }]
  const q = l.who === '她' ? push('assistant/message', { turn: 1, step: 1, message: { role: 'assistant', content, source: { kind: 'model', provider: 'lab', model: 'lab-model' }, id: mid }, stream: [] }, { surfaceOp: 'append' })
    : push('user/message', { role: 'user', content, source: { kind: 'user' }, id: mid }, { surfaceOp: 'append' })
  seqOf.set(l.id, q); first ??= q; last = q
}
// 像它自己的压缩那样：用一条摘要把整段旧话从眼前换掉；原事件还在会话记录里
push('user/message', { role: 'user', content: [{ type: 'text', text: C.blocks.map((b) => b.summary).join('\n') }], source: { kind: 'user' }, id: 'summary' }, { surfaceOp: { op: 'replace', startSeq: first, endSeq: last }, sourceEventSeqs: [...seqOf.values()] })
stepSeq = push('step/start', { turn: 1, step: 2 })
const exec = () => ({ agent: { session: s }, signal: new AbortController().signal })
const run = async (args) => { const r = await defs.get('session_event_search').execute(args, exec()); return typeof r === 'string' ? r : JSON.stringify(r) }
// 语料进没进索引：拿整行原文当短语去搜，看这一行自己在不在回来的结果里
let held = 0; const bad = []
for (const l of C.lines) { const r = await ctx.sessionQuery.searchEvents({ sessionId: id, query: l.full, limit: 100 }); if (r.items.some((x) => x.seq === seqOf.get(l.id))) held++; else bad.push(l.full) }
const results = []; for (const q of Q) { const t = performance.now(); let raw; try { raw = await run({ query: q.q }) } catch (e) { raw = `ERROR ${e.code ?? ''} ${e.message}` } results.push({ id: q.id, ms: +(performance.now() - t).toFixed(2), raw }) }
writeFileSync(outFile, JSON.stringify({ kind: 'host', lines: C.lines.length, held, notHeld: bad.slice(0, 20), tools: [...defs.keys()], results }, null, 1))
console.error(`${outFile}: 行 ${C.lines.length}，索引里 ${held}`); process.exit(0)
