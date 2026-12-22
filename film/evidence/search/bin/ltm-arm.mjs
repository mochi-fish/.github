// @tr1v3r/dsh-ltm：走它发布的命令行。每行原话当一条记忆，用它自己的 import 灌进去，再用它自己的 search 查（默认条数）。
// 用法（inlab 里）：node ltm-arm.mjs <bin/dsh-ltm.mjs> <数据目录> <输出.json> <家目录>
import { readFileSync, writeFileSync, rmSync, mkdirSync } from 'node:fs'; import { join } from 'node:path'; import { execFile } from 'node:child_process'; import { promisify } from 'node:util'
const [bin, dataDir, outFile, home] = process.argv.slice(2); const x = promisify(execFile)
rmSync(home, { recursive: true, force: true }); mkdirSync(home, { recursive: true })
const C = JSON.parse(readFileSync(join(dataDir, 'corpus.json'), 'utf8')); const Q = JSON.parse(readFileSync(join(dataDir, 'questions.json'), 'utf8'))
const db = join(home, 'ltm.db'); const cli = async (...a) => { try { return (await x(process.execPath, [bin, '--db', db, '--json', ...a], { cwd: home, env: { ...process.env, HOME: home }, maxBuffer: 1 << 28 })).stdout } catch (e) { return `ERROR ${e.stderr || e.message}` } }
const t0 = Date.UTC(2026, 10, 1); const mem = C.lines.map((l, i) => ({ id: i + 1, text: l.full, tags: '', scope: 'global', pinned: false, createdAt: t0 + i * 60000, updatedAt: t0 + i * 60000, lastConfirmedAt: t0 + i * 60000, revision: 1 }))
writeFileSync(join(home, 'in.json'), JSON.stringify({ format: 'dsh-ltm-export/2', exportedAt: t0, records: mem }))
const imp = await cli('import', join(home, 'in.json')); await cli('export', '--out', join(home, 'out.json'))
let out = ''; try { out = readFileSync(join(home, 'out.json'), 'utf8') } catch {}
const texts = new Set(out ? (JSON.parse(out).records ?? []).map((m) => m.text) : []); const held = C.lines.filter((l) => texts.has(l.full)).length
const results = new Array(Q.length); let k = 0
await Promise.all([0, 1, 2].map(async () => { while (k < Q.length) { const i = k++; const t = performance.now(); const raw = await cli('search', Q[i].q); results[i] = { id: Q[i].id, ms: +(performance.now() - t).toFixed(1), raw } } }))
writeFileSync(outFile, JSON.stringify({ kind: 'ltm', lines: C.lines.length, held, import: imp.slice(0, 400), results }, null, 1))
console.error(`${outFile}: 行 ${C.lines.length}，库里 ${held}，import: ${imp.slice(0, 200).replace(/\s+/g, ' ')}`)
