#!/bin/bash
# 建两臂（只有这一步联网，只跑 npm / pnpm）。两臂只差 gate.json 里的 mode：一个 enforce，一个 off
B=/srv/lab/harness/bin; BR=/srv/lab/results/rooms/bin/brain.mjs
DEBOUNCE_MS=1000 $B/mkarm-ours gate-ours --force --rules $BR
DEBOUNCE_MS=1000 $B/mkarm-ours gate-off --force --rules $BR; inlab "sed -i 's/\"mode\":\"enforce\"/\"mode\":\"off\"/' /srv/lab/homes/gate-off/.dsh-fish-ledger/gate.json"
# 跑：cd /srv/lab/results/rooms/bin && for a in gate-ours gate-off; do python3 gate.py $a; done
