// dsh-macro-memory：走它发布的 MCP 进程。每行原话 memory_remember 一次（关键词用切词机械给），再用 memory_search 默认参数查。
// 用法（inlab 里）：node macro-arm.mjs <bin/macro-memory.mjs> <数据目录> <输出.json> <家目录>
import { readFileSync, writeFileSync, rmSync, mkdirSync } from 'node:fs'; import { join } from 'node:path'; import { spawn } from 'node:child_process'
const [bin, dataDir, outFile, home] = process.argv.slice(2); rmSync(home, { recursive: true, force: true }); mkdirSync(home, { recursive: true })
const C = JSON.parse(readFileSync(join(dataDir, 'corpus.json'), 'utf8')); const Q = JSON.parse(readFileSync(join(dataDir, 'questions.json'), 'utf8'))
const c = spawn(process.execPath, [bin, 'mcp'], { stdio: ['pipe', 'pipe', 'ignore'], cwd: home, env: { ...process.env, HOME: home } })
let b = ''; const w = new Map(); c.stdout.setEncoding('utf8'); c.stdout.on('data', (d) => { b += d; let i; while ((i = b.indexOf('\n')) >= 0) { const l = b.slice(0, i); b = b.slice(i + 1); if (l.trim()) { const m = JSON.parse(l); w.get(m.id)?.(m) } } })
let n = 0; const rpc = (method, params) => new Promise((r) => { const id = ++n; w.set(id, r); c.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n') })
await rpc('initialize', { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'recall-test', version: '1' } }); c.stdin.write(JSON.stringify({ jsonrpc: '2.0', method: 'notifications/initialized' }) + '\n')
const call = async (name, args) => { const r = await rpc('tools/call', { name, arguments: args }); return (r.result?.content ?? []).map((p) => p.text).join('\n') || JSON.stringify(r.error ?? r) }
const seg = new Intl.Segmenter('zh', { granularity: 'word' }); const kw = (t) => [...new Set([...seg.segment(t)].filter((s) => s.isWordLike && s.segment.length > 1).map((s) => s.segment))].slice(0, 13)
const wr = []; const t0 = performance.now(); const cap = Number(process.env.MACRO_LIMIT ?? 1e9)
for (const l of C.lines.slice(0, cap)) { const k = kw(l.text); wr.push(await call('memory_remember', { content: l.full, project: '全局', keywords: k.length ? k : [l.text.slice(0, 8)], importance: 2 })) }
const writeMs = performance.now() - t0
const all = [await call('memory_search', { mode: 'list', status: 'all', k: 50 })]
// 语料进没进：直接看它自己的库文件，一行原话能不能在某条记忆的开头对上（它会把相近的并掉，也会在后面补一句「已巩固进…」）
const { DatabaseSync } = await import('node:sqlite'); const db = new DatabaseSync(join(home, '.dsh-meow/memory.db'), { readOnly: true }); const facts = db.prepare('select content from fact').all().map((r) => r.content); db.close()
const head = new Set(facts.map((f) => f.split(' （已巩固进：')[0])); const held = C.lines.filter((l) => head.has(l.full)).length
const results = []; for (const q of Q) { const t = performance.now(); const raw = await call('memory_search', { query: q.q }); results.push({ id: q.id, ms: +(performance.now() - t).toFixed(1), raw }) }
writeFileSync(outFile, JSON.stringify({ kind: 'macro', lines: C.lines.length, held, writeMs: Math.round(writeMs), writeSample: wr.slice(0, 3), list0: all[0].slice(0, 1500), results }, null, 1))
console.error(`${outFile}: 行 ${C.lines.length}，库里 ${held}，写入 ${Math.round(writeMs)}ms`); c.kill(); process.exit(0)
