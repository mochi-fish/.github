// 从语料里机械抽题：不看任何一臂的结果。抽法全在这里，种子定了题就定了。
import { rngOf, POOL } from './corpus.mjs'
const seg = new Intl.Segmenter('zh', { granularity: 'word' })
const CJK = /^[\u4e00-\u9fff]+$/
const bigrams = (s) => { const o = new Set(); const c = s.replace(/[^\u4e00-\u9fffa-z0-9]/gi, ''); for (let i = 0; i + 1 < c.length; i++) o.add(c.slice(i, i + 2)); return o }

export const QUOTA = { 两字词: 25, 三四字词: 20, 名字店名: 20, 数字日期: 20, 两个词一起搜: 25, 换个说法: 15 }

export function buildQuestions (C) {
  const r = rngOf(`recall-questions/${C.seed}`)
  const L = C.lines
  const textCount = new Map(); for (const l of L) textCount.set(l.text, (textCount.get(l.text) ?? 0) + 1)
  const ok = L.filter((l) => l.text.length >= 8 && textCount.get(l.text) === 1)   // 标准原话：8 个字以上、全月只说过一次
  const having = (...ws) => L.filter((l) => ws.every((w) => l.text.includes(w)))
  const goldOf = (ls) => ls.map((l) => l.id)
  const good = (ls) => ls.length >= 1 && ls.length <= 3 && ls.every((l) => textCount.get(l.text) === 1)
  const words = (t) => [...seg.segment(t)].filter((x) => x.isWordLike).map((x) => x.segment)
  const out = []; const used = new Set(); const usedLine = new Set()
  const add = (cls, q, gold, src) => { used.add(q); usedLine.add(src.id); out.push({ id: `Q${String(out.length + 1).padStart(3, '0')}`, cls, q, gold: goldOf(gold), goldText: gold.map((g) => g.text) }) }
  const fill = (cls, gen) => {
    let n = 0
    for (const l of r.shuffle(ok)) {
      if (n >= QUOTA[cls]) break
      if (usedLine.has(l.id)) continue
      const c = gen(l); if (!c || used.has(c.q)) continue
      add(cls, c.q, c.gold, l); n++
    }
    if (n < QUOTA[cls]) throw new Error(`${cls} 只抽到 ${n} 题`)
  }
  const oneOf = (cands) => { for (const w of r.shuffle([...new Set(cands)])) { const g = having(w); if (good(g)) return { q: w, gold: g } } return null }
  fill('两字词', (l) => oneOf(words(l.text).filter((w) => w.length === 2 && CJK.test(w))))
  // 三四字词：分词器认的三四字词、两个两字词挨着的四字词组、词表里三四个字的东西（菜名、物件、植物……）
  const terms34 = Object.entries(POOL).filter(([k]) => !['friend', 'other', 'cat', 'eat', 'cafe', 'cake', 'fix', 'clinic', 'vet', 'hairshop', 'flower', 'books'].includes(k)).flatMap(([, v]) => v).map((x) => x.replace(/[《》]/g, '')).filter((x) => x.length >= 3 && x.length <= 4)
  fill('三四字词', (l) => { const w = words(l.text); const c = w.filter((x) => x.length >= 3 && x.length <= 4 && CJK.test(x)); for (let i = 0; i + 1 < w.length; i++) { const j = w[i] + w[i + 1]; if (w[i].length === 2 && w[i + 1].length === 2 && CJK.test(j) && l.text.includes(j)) c.push(j) } c.push(...terms34.filter((x) => l.text.includes(x))); return oneOf(c) })
  const ents = [...POOL.cat, ...POOL.friend, ...POOL.other, ...POOL.eat, ...POOL.cafe, ...POOL.cake, ...POOL.fix, ...POOL.clinic, ...POOL.vet, ...POOL.hairshop, ...POOL.flower, ...POOL.books, '警长', '校长', '三花太太', '橘座', '阿福', '保安队长', '小绿', '大将军', '二号员工', '绿巨人', '阿翠', '老张', '毛毛', '翡翠哥']
  // 名字店名：名字本身常常不止出现三次，所以放宽到 8 行以内都算标准原话（搜到任何一行都算找到）
  fill('名字店名', (l) => { for (const w of r.shuffle(ents.filter((e) => l.text.includes(e)))) { const g = having(w); if (g.length <= 8 && g.every((x) => textCount.get(x.text) === 1)) return { q: w, gold: g } } return null })
  fill('数字日期', (l) => {
    const c = l.text.match(/[A-Za-z]*\d+(?:[-.]\d+)*(?:月\d+号|点\d+分?|度|公里|公斤|块|楼|路|路公交)?/g) ?? []
    for (const w of r.shuffle(c.filter((x) => (x.match(/\d/g) ?? []).length >= 2))) { const g = L.filter((x) => new RegExp(`(?<![0-9.])${w.replace(/\./g, '\\.')}(?![0-9])`).test(x.text)); if (good(g)) return { q: w, gold: g } } return null
  })
  // 两个词一起搜：同一句里两个不同的词，中间一个空格；单个词可以很常见，合起来只有 1–3 句
  fill('两个词一起搜', (l) => { const w = r.shuffle([...new Set(words(l.text).filter((x) => x.length >= 2 && (CJK.test(x) || /\d/.test(x))))]); for (let i = 0; i < w.length; i++) for (let j = i + 1; j < w.length; j++) { if (w[i].includes(w[j]) || w[j].includes(w[i])) continue; const g = having(w[i], w[j]); if (good(g)) return { q: `${w[i]} ${w[j]}`, gold: g } } return null })
  // 换个说法：和标准原话没有任何两个字连着相同；同一模板的几句都算对，最多 6 句
  fill('换个说法', (l) => { if (!l.ask) return null; const g = L.filter((x) => x.ask === l.ask); if (g.length > 6 || g.some((x) => textCount.get(x.text) !== 1)) return null; const b = bigrams(l.ask); if (g.some((x) => [...bigrams(x.text)].some((y) => b.has(y)))) return null; return { q: l.ask, gold: g } })
  return out
}
