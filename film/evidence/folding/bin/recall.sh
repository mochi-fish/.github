#!/bin/bash
# recall.sh <臂> <corpus> <输出目录> —— 台子要是停了就先起来，再一句一句翻旧话
G=/srv/lab/results/ghost; H=/srv/lab/harness/bin
for _ in $(seq 1 9000); do $H/rig-up "$1" 2>/dev/null >/dev/null; r=$?; [ $r = 0 ] && break; [ $r = 4 ] || exit 1; sleep 0.2; done
inlab "node $G/bin/recall.mjs $1 $2 $3/${6:-recall}.jsonl ${4:-1} ${5:-99}"
