#!/bin/bash
# dsh-fish-soul 接假 QQ：它的设置都在 ~/.dsh/fish-soul-config.json（设置页写的就是这个文件）。只填连接、主人、群白名单，别的都是它的缺省。
set -euo pipefail
cat > "$1/.dsh/fish-soul-config.json" <<'J'
{"masterQqUin":"10000001","qq":{"enabled":true,"wsUrl":"ws://127.0.0.1:8802","accessToken":"lab-onebot-token","groupAllowList":["30000001"]},"update":{"autoCheck":false}}
J
