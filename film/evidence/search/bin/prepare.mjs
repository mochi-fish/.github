// 造语料、出题、存盘、记 sha256。用法：node prepare.mjs <输出根> <种子>…
import { mkdirSync, writeFileSync } from 'node:fs'; import { join } from 'node:path'; import { createHash } from 'node:crypto'
import { buildCorpus } from './corpus.mjs'; import { buildQuestions } from './questions.mjs'
const bare = process.argv.includes('--no-stamp') // 每行只写「谁：话」，不带日期时间；题和标准原话跟带时间戳的那套逐字相同
const [root, ...seeds] = process.argv.slice(2).filter((a) => a !== '--no-stamp'); const sha = (s) => createHash('sha256').update(s).digest('hex')
for (const s of seeds) { const d = join(root, `seed-${s}${bare ? '-nostamp' : ''}`); mkdirSync(join(d, 'raw'), { recursive: true }); const C = buildCorpus(s); const q = JSON.stringify(buildQuestions(C), null, 1); if (bare) for (const l of C.lines) l.full = `${l.who}：${l.text}`; const c = JSON.stringify(C, null, 1); writeFileSync(join(d, 'corpus.json'), c); writeFileSync(join(d, 'questions.json'), q); writeFileSync(join(d, 'corpus.txt'), C.lines.map((l) => l.full).join('\n') + '\n'); const t = `${sha(c)}  corpus.json\n${sha(q)}  questions.json\n`; writeFileSync(join(d, 'SHA256SUMS'), t); console.log(d, C.lines.length, '行\n' + t) }
