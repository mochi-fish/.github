#!/bin/bash
# run.sh <臂> <corpus> <输出目录> [从] [到] —— 等空位、起台、跑剧本（台子留着，方便接着翻旧话）
G=/srv/lab/results/ghost; H=/srv/lab/harness/bin; N=$1
for _ in $(seq 1 9000); do $H/rig-up "$N" 2>/dev/null >/dev/null; r=$?; [ $r = 0 ] && break; [ $r = 4 ] || exit 1; sleep 0.2; done
mkdir -p "$3"; chown lab:lab "$3"
inlab "node $G/bin/drive.mjs $N $2 $3/turns.jsonl ${4:-1} ${5:-9999}"
