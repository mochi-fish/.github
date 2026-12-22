// preset.mjs —— 生成每一臂共用的补丁：把「她」的人设写进系统提示（preset-standard 的 persona），可选地给宿主自带压缩换参数。
// 用法：node preset.mjs <default-config.yml> '<compaction-basic 的 config JSON 或 null>' > out.yml   （改自台子的 recipes/host-compaction.mjs）
import fs from 'node:fs'
import * as YAML from '/srv/lab/harness/lib/yaml.mjs'
const [file, json] = process.argv.slice(2); const cfg = JSON.parse(json)
const PERSONA = '你叫大肥鱼，是阿满养的一条鱼，也是陪他过日子的朋友。你说话随便、爱笑、有自己的脾气，记得自己说过的话。这里只有你和阿满两个人。'
const row = YAML.parse(fs.readFileSync(file, 'utf8')).find((r) => r.id === 'preset-standard'); let hit = 0; let who = 0
const walk = (rows) => { for (const r of rows ?? []) {
  if (r?.id === 'compaction-basic') { if (cfg) r.config = { ...r.config, ...cfg }; hit++ }
  if (r?.id === 'persona') { r.config = { ...r.config, prefix: PERSONA }; who++ }
  if (Array.isArray(r?.config)) walk(r.config); if (Array.isArray(r?.config?.plugins)) walk(r.config.plugins) } }
walk([row]); if (hit !== 1 || who !== 1) throw new Error(`compaction-basic ${hit} 个，persona ${who} 个，都应该是 1 个`)
const M = 'deepseek-v4-flash' // 有的插件只认 DeepSeek 的型号名，所以各臂都用这个名字；背后都是同一个假模型
process.stdout.write('# 由 results/ghost/bin/preset.mjs 生成\n' + YAML.stringify([row,
  { id: 'agent-default-model', name: '@deepseek-ai/dsh-agent-default-model', config: { provider: 'lab', model: M } },
  { id: 'llm-pi-ai', name: '@deepseek-ai/dsh-llm-pi-ai', config: { providers: { lab: { displayName: '假模型', apiKeyEnv: 'LAB_FAKE_KEY', api: 'openai-completions', baseURL: 'http://127.0.0.1:8801/v1', retryPolicy: { mode: 'normal', maxRetries: 0 }, models: [{ id: M, name: '假模型', contextWindow: '@WINDOW@', maxTokens: '@MAXTOKENS@' }] } } } },
]).replaceAll("'@WINDOW@'", '@WINDOW@').replaceAll("'@MAXTOKENS@'", '@MAXTOKENS@'))
