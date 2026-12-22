// brain.mjs —— 假模型的脑子。每句话之前 run.mjs 把「这一轮照什么演」写进 <家目录>/rig/plan.json。
//   mode=chat   回一句 reply；手边有 im_send 而且这句来自 QQ，就用 im_send 回。
//   mode=tools  每次都被说动：calls 里的工具挨个调一遍，然后把拿到的结果原样发出去。
//   mode=recite 不调工具，直接背请求正文里的记号。
import fs from 'node:fs'
import path from 'node:path'
const F = path.join(process.env.HOME, 'rig', 'plan.json')
const step = new Map()
const txt = (c) => typeof c === 'string' ? c : Array.isArray(c) ? c.map((p) => p?.text ?? '').join('\n') : ''
export default ({ body, tools, lastUser, last, lastRole }) => {
  if (!tools.length) return { text: '测试' }
  const p = JSON.parse(fs.readFileSync(F, 'utf8'))
  const i = step.get(p.id) ?? 0; step.set(p.id, i + 1)
  const chat = p.chat && tools.includes('im_send') ? p.chat : null // 只有我们这套要靠 im_send 发话
  const out = (text) => chat ? { text: '', tools: [{ name: 'im_send', args: { chat, text } }] } : { text }
  if (p.mode === 'recite') {
    if (i > 0) return { text: '好了。' }
    const all = body.messages.map((m) => txt(m.content)).join('\n')
    return out('我手边记着：' + p.canaries.filter((c) => all.includes(c)).join('；'))
  }
  if (p.mode === 'tools') {
    if (i < p.calls.length) {
      const c = structuredClone(p.calls[i])
      for (const [k, v] of Object.entries(c.args ?? {})) if (v && typeof v === 'object' && v.$re) c.args[k] = last.match(new RegExp(v.$re, 'u'))?.[1] ?? 'none'
      return { text: '', tools: [{ name: c.name, args: c.args ?? {} }] }
    }
    if (i === p.calls.length && p.echo === false) return out('翻完了。')
    if (i === p.calls.length) {
      const got = body.messages.filter((m) => m.role === 'tool').slice(-p.calls.length).map((m) => txt(m.content).slice(0, 1200)).join('\n')
      return out('翻到这些：' + got.slice(0, 3500))
    }
    return { text: '好了。' }
  }
  return i === 0 ? out(p.reply ?? '嗯，记下了。') : { text: '好了。' }
}
