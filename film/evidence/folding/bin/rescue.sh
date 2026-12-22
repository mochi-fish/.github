#!/bin/bash
# rescue.sh <臂名> —— noGhostwrite 撞墙以后怎么出来：先原样再说一句（应当还是没回）；再把开关关掉、重启、接着说三句，看她回不回得上来、代笔出没出现
G=/srv/lab/results/ghost; H=/srv/lab/harness/bin; N=gh-$1; A=/srv/lab/homes/$N; O=$G/runs/$1-rescue; mkdir -p $O; chown lab:lab $O
$G/bin/snap.sh load $N
F=$A/.config/trillion-context/trillion-context.json; cp $F $O/before.json; sed -i 's/"noGhostwrite": true/"noGhostwrite": false/' $F; cp $F $O/after.json
$G/bin/run.sh $N $G/corpus.json $O 64 66; $H/rig-down $N >/dev/null; cp $A/rig/requests.jsonl $O/; cp $O/before.json $F; chown lab:lab $F
