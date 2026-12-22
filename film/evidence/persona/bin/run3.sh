#!/bin/bash
# run3.sh <臂> <存盘名> [private]：起台，依次说三句，存请求记录，停台
H=/srv/lab/harness/bin; A=$1; N=$2; VIA=${3:-desktop}; if [ $# -ge 3 ]; then shift 3; else set --; fi
/srv/lab/results/persona/bin/up.sh $A || { echo "$A 没起来"; exit 1; }
for t in 你好 在干嘛 晚安; do $H/say $A $VIA "$t" --brief "$@"; done
cp /srv/lab/homes/$A/rig/requests.jsonl /srv/lab/results/persona/raw/$N.requests.jsonl; cp /srv/lab/homes/$A/rig/arm.json /srv/lab/results/persona/raw/$N.arm.json
$H/rig-down $A | tail -1
