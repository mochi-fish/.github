import fs from 'node:fs'
const [corpus, policy, window, out] = process.argv.slice(2)
const t = fs.readFileSync(new URL('./rules.tpl.mjs', import.meta.url), 'utf8')
fs.writeFileSync(out, t.replace('__CORPUS__', () => JSON.stringify(JSON.parse(fs.readFileSync(corpus)))).replace('__POLICY__', policy).replace('__WINDOW__', window))
