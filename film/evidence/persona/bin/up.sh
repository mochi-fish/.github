#!/bin/bash
# up.sh <臂>：排队起台（公用台子同时最多 2 台），最多等 25 分钟
for _ in $(seq 1 2000); do o=$(/srv/lab/harness/bin/rig-up $1 2>&1); r=$?; [ $r = 4 ] || { [ $r = 0 ] || echo "$o"; exit $r; }; sleep 0.7; done; echo "$1 等不到空位"; exit 4
