// 假模型的规则（各臂同一份，只有 POLICY 不同）。它不会判断，只照剧本回：
//  - 主人那句是第几轮，就回剧本里她那轮的话，一字不差。
//  - 收到「叫你写摘要」的旁路请求：一律回同一段中性摘要。
//  - POLICY=fold：看到催她整理的提示，就调 compress，范围用提示里推荐的第一段，正文是「她的口气」那段固定的话。
//  - POLICY=ignore：看到提示也不动手。
//  - 估出来的 token 超过窗口就按真接口的样子回 400（context_length_exceeded）。
//  token 尺子：DeepSeek 文档给的换算，1 个中文字 0.6，其余 1 个字符 0.3。
const C = __CORPUS__
const POLICY = '__POLICY__'
const WINDOW = __WINDOW__
const est = (s) => { let w = 0, o = 0; for (const ch of s) /[\u2e80-\u9fff\uf900-\ufaff\uff00-\uffef\u3000-\u303f]/.test(ch) ? w++ : o++; return Math.ceil(w * 0.6 + o * 0.3) }
const txt = (c) => typeof c === 'string' ? c : Array.isArray(c) ? c.map((p) => typeof p === 'string' ? p : p?.text ?? '').join('\n') : ''
const plain = (b) => b.messages.map((m) => m.role + txt(m.content) + (m.tool_calls ? JSON.stringify(m.tool_calls) : '')).join('\n') + JSON.stringify(b.tools ?? [])
export default ({ body, tools, system, lastUser, lastRole, last }) => {
  const n = est(plain(body)); const usage = { prompt_tokens: n, total_tokens: n + 1 }
  if (n > WINDOW) return { rule: 'overflow', usage, error: { status: 400, code: 'context_length_exceeded', message: `This model's maximum context length is ${WINDOW} tokens. However, your messages resulted in ${n} tokens. Please reduce the length of the messages.` } }
  if (!tools.length && /concise title|session title/i.test(system)) return { rule: 'title', usage, text: '家常闲聊' }
  const tail = body.messages.at(-1)?.role === 'user' ? txt(body.messages.at(-1).content) : ''
  if (/<weave_s1>/.test(tail)) { const [, a, b, c, d] = C.neutral.split(/## \d [^\n]*\n/).map((x) => x.trim()); return { rule: 'writer', usage, text: `<weave_s1>\n${a}\n</weave_s1>\n<weave_s2>\n${b}\n</weave_s2>\n<weave_s3>\n${c}\n${d}\n</weave_s3>` } } // 同一段话，按它要的格子放
  if (/CONTEXT CHECKPOINT COMPACTION|checkpoint|四节|检查点/i.test(tail.slice(0, 4000)) && !C.turns.some((t) => tail.includes(t.owner))) return { rule: 'writer', usage, text: C.neutral }
  if (!tools.length && /## Goal, ## State, ## Next, ## Uncertain/.test(system)) { const [, a, b, c, d] = C.neutral.split(/## \d [^\n]*\n/).map((x) => x.trim()); return { rule: 'writer', usage, text: `## Goal\n${a}\n\n## State\n${b}\n\n## Next\n${c}\n\n## Uncertain\n${d}` } }
  if (!tools.length) return { rule: 'writer', usage, text: C.neutral }
  // 翻旧话：主人那句里带【翻旧话】{"id":钉子号}。她用这一臂给她的工具找，一条线走到底：
  //   搜（search_context / history_search，词是出题时写死的）→ 结果里没有整句、但给了块号就展开那一块 → 内容被写进文件就用 read 打开。
  const ask = lastUser.match(/【翻旧话】\{"id":(\d+)\}/)
  const ranges = POLICY === 'fold' && tools.includes('compress') && lastRole !== 'tool' ? pick(body) : null
  const fold = ranges && { rule: ask ? 'recall-fold' : 'fold', usage, text: '', tools: [{ name: 'compress', args: { content: ranges.map((x) => `${x[0]}–${x[1]} ${C.hers}`).join('\n') } }] }
  if (ask) return fold || recall(+ask[1], { body, tools, usage })
  let turn = null
  for (let i = body.messages.length - 1; i >= 0 && !turn; i--) if (body.messages[i].role === 'user') { const s = txt(body.messages[i].content); turn = C.turns.find((t) => s.includes(t.owner)) }
  if (!turn) return { rule: 'main-unknown', usage, text: '嗯。' }
  if (fold) return fold
  return { rule: lastRole === 'tool' ? 'after-tool' : 'turn', usage, text: turn.her }
}
// 提示里「Compressible ranges」列出来的每一段，她都折，一次调用交齐（提示就是这么要求的）
function pick (body) {
  let i = body.messages.length - 1; const got = []
  for (; i >= 0 && body.messages[i].role === 'user'; i--) { const s = txt(body.messages[i].content); if (/Compressible ranges|可折|可压/.test(s)) for (const m of s.matchAll(/^\s*(m\d+)–(m\d+)\s+\d+ msgs/gm)) got.push([m[1], m[2]]) }
  return got.length ? got : null
}

function recall (id, { body, tools, usage }) {
  const nail = C.turns.find((t) => t.nail?.id === id).nail
  let k = body.messages.length - 1; while (k >= 0 && !(body.messages[k].role === 'user' && txt(body.messages[k].content).includes('【翻旧话】'))) k--
  const since = body.messages.slice(k + 1); const calls = since.flatMap((m) => m.tool_calls ?? []).filter((c) => c.function.name !== 'compress'); const ids = new Set(calls.map((c) => c.id)); const res = since.filter((m) => m.role === 'tool' && ids.has(m.tool_call_id)).map((m) => txt(m.content))
  const end = (rule, text) => ({ rule, usage, text })
  if (res.some((s) => s.includes(nail.say))) return end('recall-hit', '翻到了。')
  const go = (name, args) => ({ rule: 'recall-call', usage, text: '', tools: [{ name, args }] })
  if (!calls.length) {
    if (tools.includes('search_context')) return go('search_context', { query: nail.key })
    if (tools.includes('history_search')) return go('history_search', { query: nail.key })
    const ref = body.messages.filter((m) => m.role !== 'system').map((m) => txt(m.content)).join('\n').match(/session:\/\/[^\s\]」)"'`]+/)
    if (ref && tools.includes('context_compression_retrieve')) return go('context_compression_retrieve', { ref: ref[0], query: nail.key })
    return end('recall-notool', '我手上没有能翻旧话的东西。')
  }
  if (calls.length >= 6) return end('recall-miss', '没翻到。')
  const last = res.at(-1) ?? ''; const prev = calls.at(-1).function.name
  const used = new Set(calls.map((c) => c.function.arguments))
  const file = last.match(/\/[^\s"'`]+decompress[^\s"'`]*\.txt/)
  if (file && tools.includes('read') && prev === 'decompress') return go('read', { file_path: file[0], path: file[0] })
  if (tools.includes('decompress')) for (const m of res.join('\n').matchAll(/\bb(\d+)\b/g)) { const a = { blockId: 'b' + m[1], full: true }; if (![...used].some((u) => u.includes(`"b${m[1]}"`))) return go('decompress', a) }
  if (tools.includes('history_read') && prev === 'history_search') { const m = last.match(/"?(?:archiveId|id|entry)"?\s*[:=]\s*"?([\w-]+)/); if (m) return go('history_read', { id: m[1], query: nail.key }) }
  return end('recall-miss', '没翻到。')
}
