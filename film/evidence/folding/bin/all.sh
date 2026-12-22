#!/bin/bash
# all.sh —— 正式全跑：两条线，各自排队等空台
cd /srv/lab/results/ghost; mkdir -p runs
line(){ while read -r x; do [ -n "$x" ] && bash bin/official.sh $x < /dev/null; done; }
line > runs/s1.log 2>&1 <<X &
tcng-fold tcng fold
bc-fold bc fold
weave weave ignore
tc-ignore tc ignore
host-110k hoststock ignore 110000
X
line > runs/s2.log 2>&1 <<X &
host host ignore
tcng-ignore tcng ignore
tc-fold tc fold
bc-ignore bc ignore
hoststock hoststock ignore
cci-110k cci-stock ignore 110000
X
wait; echo 全跑完
