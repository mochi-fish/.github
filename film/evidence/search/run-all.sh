#!/bin/bash
# 从头重跑「折起来以后，原话找不找得回来」。要 root（用 inlab 降权断网）。
#   bash run-all.sh                        主成绩：种子 101 × 两套语料 × 七臂，三分钟内
#   SEEDS="101 202 303" bash run-all.sh    三颗种子都跑，结果写 summary-all.json
#   WITH_MACRO=1 bash run-all.sh   再加 dsh-macro-memory（逐行写入很慢，每颗种子要几分钟）
set -eu; R=/srv/lab/results/recall; B=$R/bin; N=/srv/lab/node/bin/node; cd $R; S="${SEEDS:-101}"
$N $B/prepare.mjs $R 101 202 303 >/dev/null; $N $B/prepare.mjs --no-stamp $R 101 202 303 >/dev/null
sha256sum --quiet -c FROZEN.sha256 && echo "语料、题库、规则、脚本和冻结时一致（$(cat FROZEN.at)）"
# ltm 的命令行偶尔会撞库锁报错，撞到就重跑那一臂，不算它答错
one() { bash $B/run-seed.sh $R/seed-$1 $2 billion billion-planaware trillion trillion-cjk trillion-recommended host ltm; bash $B/run-seed.sh $R/seed-$1-nostamp $2 billion trillion trillion-cjk trillion-recommended host ltm; }
if [ "${WITH_MACRO:-0}" = 1 ]; then for s in $S; do bash $B/run-seed.sh $R/seed-$s 0 macro & done; wait; fi
for s in $S; do one $s 21200; done
for s in $S; do for d in seed-$s seed-$s-nostamp; do for i in 1 2 3; do grep -q '"raw": "ERROR' $R/$d/raw/ltm.json || break; bash $B/run-seed.sh $R/$d 21200 ltm; done; done; done
A=""; for s in $S; do A="$A $s"; done; for s in $S; do A="$A $s-nostamp"; done
$N $B/score.mjs $R $R/summary${SEEDS:+-all}.json $A | tee $R/table${SEEDS:+-all}.txt
