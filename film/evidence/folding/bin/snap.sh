#!/bin/bash
# snap.sh save|load <臂> —— 剧本跑完时存一份档 / 恢复到那份档（台子要停着）。假模型的请求记录不动，接着往下记
A=/srv/lab/homes/$2; S=/srv/lab/tmp/ghost-snap/$2
if [ "$1" = save ]; then rm -rf "$S"; mkdir -p "$S"; tar -C "$A" --exclude=./rig --exclude=node_modules -cf "$S/home.tar" .; cp "$A/rig/desktop-session" "$S/"
else (cd "$A" && for d in .dsh/sessions .dsh/storages .local .cache; do rm -rf "./$d"; done; tar -xf "$S/home.tar"); cp -p "$S/desktop-session" "$A/rig/"; chown lab:lab "$A/rig/desktop-session"; fi
