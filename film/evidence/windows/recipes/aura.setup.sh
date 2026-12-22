#!/bin/bash
# dsh-aurabot-qq 接假 QQ：等价于走完向导再上线。只填连接、机器人号、主人、群白名单，别的都是它的缺省。
set -euo pipefail
mkdir -p "$1/.dsh/plugins-data/aurabot"
cat > "$1/.dsh/plugins-data/aurabot/config.json" <<'J'
{"enabled":true,"dryRun":false,"setupDone":true,"botQQ":"20000001","ownerQQ":"10000001","gateway":"onebot","snowluma":{"autoStart":false,"wsUrl":"ws://127.0.0.1:8802","wsToken":"lab-onebot-token","httpUrl":"http://127.0.0.1:8803","httpToken":""},"allow":{"private":[],"groups":["30000001"]}}
J
