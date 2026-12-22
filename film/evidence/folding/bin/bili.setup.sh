#!/bin/bash
# 给 billion-context / trillion-context 写同一份最小配置：窗口 = 假模型的窗口，别的全用它自己的缺省；断网所以关掉联网查更新。NG=1 时多写 noGhostwrite
set -euo pipefail
W=$(node -p "JSON.parse(require('fs').readFileSync('$1/rig/arm.json')).window")
for n in billion-context trillion-context; do mkdir -p "$1/.config/$n"
node -e 'const [f,w,ng]=process.argv.slice(1);require("fs").writeFileSync(f,JSON.stringify({autoUpdate:false,advisoryCheck:false,releaseNotesCheck:false,compress:{modelContextLimit:+w,...(ng==="1"?{noGhostwrite:true}:{})}},null,2)+"\n")' "$1/.config/$n/$n.json" "$W" "${NG:-0}"; done
