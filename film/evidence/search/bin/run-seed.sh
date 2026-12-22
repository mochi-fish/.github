#!/bin/bash
# 跑一个数据目录的各臂。用法：run-seed.sh <数据目录> <端口起点> <臂…>。插件代码全在 inlab（断网、普通用户、空环境）里跑
set -u; D=$1; PORT=$2; shift 2; B=/srv/lab/results/recall/bin; P=/srv/lab/pkgs/recall/inst; T=/srv/lab/tmp/recall/$(basename "$D"); mkdir -p "$T"; chown lab:lab "$T" "$D/raw"
BI=$P/billion/node_modules/billion-context/dist/index.js; TR=$P/trillion/node_modules/@mochi-fish/trillion-context/dist/index.js
proxy() { inlab "timeout 100 node $B/proxy-arm.mjs $2 $D $D/raw/$1.json $T/h-$1 $PORT '$3'" 2>&1 | tail -3; }
for a in "$@"; do case $a in
  billion) proxy $a $BI '{}';;
  billion-planaware) proxy $a $BI '{"compress":{"search":{"planAware":true}}}';;
  trillion) proxy $a $TR '{}';;
  trillion-cjk) proxy $a $TR '{"compress":{"search":{"engine":"cjk"}}}';;
  trillion-recommended) proxy $a $TR "$(cat $B/recommended.json)";;
  host) inlab "timeout 100 node $B/host-arm.mjs /srv/lab/host/node_modules/@deepseek-ai $D $D/raw/host.json" 2>&1 | cut -c1-300 | tail -3;;
  ltm) inlab "timeout 100 node $B/ltm-arm.mjs $P/ltm/node_modules/@tr1v3r/dsh-ltm/bin/dsh-ltm.mjs $D $D/raw/ltm.json $T/h-ltm" 2>&1 | tail -3;;
  macro) inlab "timeout ${MACRO_T:-1500} node $B/macro-arm.mjs $P/macro/node_modules/dsh-macro-memory/bin/macro-memory.mjs $D $D/raw/macro.json $T/h-macro" 2>&1 | tail -3;;
esac; done
