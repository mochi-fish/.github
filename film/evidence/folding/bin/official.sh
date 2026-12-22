#!/bin/bash
# official.sh <名字> <种类> <fold|ignore> [窗口] —— 正式跑一臂：重建 → 160+ 轮剧本 → 存档 → 三批各 10 句翻旧话（每批都从同一份存档重来）→ 收记录
set -uo pipefail; G=/srv/lab/results/ghost; H=/srv/lab/harness/bin; N=gh-$1; W=${4:-40000}; O=$G/runs/$1; C=$G/corpus.json
rm -rf "$O"; mkdir -p "$O"; chown lab:lab "$O"; R=$G/gen/rules-$3-$W.mjs
/srv/lab/node/bin/node $G/bin/mkrules.mjs $C $3 $W $R; chown lab:lab $R
$G/bin/mk.sh $N $2 $R $W > $O/mk.log 2>&1 || exit 1
$G/bin/run.sh $N $C $O; $H/rig-down $N > /dev/null
A=/srv/lab/homes/$N; $G/bin/snap.sh save $N
$H/sessions $N --full > $O/session-end.txt 2>&1
for b in "1 10" "11 20" "21 30"; do $G/bin/recall.sh $N $C $O $b recall; $H/rig-down $N > /dev/null; $G/bin/snap.sh load $N; done
cp $A/rig/requests.jsonl $A/rig/arm.json $A/rig/composed-config.yml $A/rig/dsh.log $O/; for f in $A/.local/state/*/*.log $A/.config/*context*/*.json; do [ -f $f ] && cp $f $O/; done
$H/rig-down $N > /dev/null 2>&1; echo "$1 完"
