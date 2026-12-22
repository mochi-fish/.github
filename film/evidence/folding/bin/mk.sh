#!/bin/bash
# mk.sh <臂名> <host|hoststock|bc|tc|tcng|cci|weave> <规则.mjs> [窗口] —— 建一臂。版本全钉死在这里
set -euo pipefail; G=/srv/lab/results/ghost; N=$1; K=$2; R=$3; W=${4:-40000}
A=(--window "$W" --max-tokens 4096 --rules "$R" --force)
case $K in
 host) A+=(--patch $G/gen/preset-host4096.yml);;
 hoststock) A+=(--patch $G/gen/preset-stock.yml);;
 bc) A+=(--patch $G/gen/preset-stock.yml --pkg billion-context@0.1.219 --setup $G/bin/bili.setup.sh);;
 tc) A+=(--patch $G/gen/preset-stock.yml --pkg @mochi-fish/trillion-context@1.1.10 --setup $G/bin/bili.setup.sh);;
 tcng) A+=(--patch $G/gen/preset-stock.yml --pkg @mochi-fish/trillion-context@1.1.10 --setup $G/bin/bili.setup.sh --setup-env NG=1);;
 cci) A+=(--patch $G/gen/preset-host4096.yml --pkg dsh-context-compression-improved@0.27.2);;
 cci-stock) A+=(--patch $G/gen/preset-stock.yml --pkg dsh-context-compression-improved@0.27.2);;
 weave) A+=(--patch $G/gen/preset-host4096.yml --pkg dsh-compaction-weave@0.8.26);;
esac
exec /srv/lab/harness/bin/mkarm "$N" "${A[@]}"
