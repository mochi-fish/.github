#!/bin/bash
# 一次出片：b06 的小画面 → 全片画面 → 压成片 → 体检 → 审片小样。
#   tools/final.sh 声音文件（wav 或 m4a） [成片 out/film.mp4]
# WORKERS=8 同时开几个浏览器；断了再跑一遍就行，渲好的段不会重来。REDO=b03,b10@2-6 只重渲这几处，再重新压。
set -euo pipefail
cd "$(dirname "$0")/.."
A=$(realpath "${1:?要给一个声音文件}"); O=${2:-out/film.mp4}; W=${WORKERS:-8}; M=out/v2m.mp4; mkdir -p out/_m
T=$(node -p "Math.max(...Object.values(JSON.parse(require('fs').readFileSync('data/cut.json'))).map(c=>c.end)).toFixed(3)")
echo "[$(date +%T)] 全长 $T 秒，$W 个浏览器"
[ "$(ls assets/clips/b06 2>/dev/null | wc -l)" = 354 ] || { rm -rf assets/clips/b06; W=4 node tools/clip.cjs b06 5.9 17.7 30 b06; }
echo "[$(date +%T)] b06 小画面 $(ls assets/clips/b06 | wc -l) 张"
for c in starA:864 starW:396; do [ "$(ls assets/clips/${c%:*} 2>/dev/null | wc -l)" = ${c#*:} ] || echo "缺 assets/clips/${c%:*}（星图录像），b09 会渲成一块空底"; done
# 源码变过、又没说只重渲哪几处，旧的段就不能用了
D=out/_seg/v2m_mp4; mkdir -p out/_seg; H=$(find src data/cut.json data/beats.json data/vo.json assets fonts/ tools/render.cjs tools/post.py tools/page.cjs -type f ! -path 'assets/clips/*' -print0 | sort -z | xargs -0 sha1sum | sha1sum | cut -c1-40)
if [ -z "${REDO:-}" ] && [ "$(cat $D.src 2>/dev/null)" != "$H" ]; then rm -rf $D; echo "[$(date +%T)] 从头渲"; fi; echo "$H" > $D.src
R=(--m /src/main.js --fps 60 --scale 1 --out $M --workers $W --crf 11 --preset veryfast --keep ${REDO:+--redo $REDO} ${RANGE:-})
for i in 1 2 3; do GRAIN_K=0.5 node tools/render.cjs "${R[@]}" && break; [ $i = 3 ] && exit 1; echo "[$(date +%T)] 断了，接着渲（第 $((i+1)) 遍）"; done
echo "[$(date +%T)] 画面好了：$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets,width,height -of csv=p=0 $M)"
case $A in *.m4a) AC=(-c:a copy);; *) AC=(-c:a aac -b:a 320k -ar 48000);; esac
ffmpeg -v error -y -i $M -i "$A" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -maxrate 40M -bufsize 60M -profile:v high -level 4.2 -pix_fmt yuv420p \
  -x264-params aq-mode=3:aq-strength=0.9:keyint=120:min-keyint=1 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv "${AC[@]}" -t $T -movflags +faststart \
  -metadata title='看我干嘛｜mochi-fish' -metadata copyright='角色「大肥鱼」© ZipZipPipe（space.bilibili.com/4168597），有改编；本片 CC BY-NC-SA 4.0（creativecommons.org/licenses/by-nc-sa/4.0）；编剧、动画、剪辑、实测 Claude；配音由 AI 合成：Fish Audio Drama 3（Built with Fish Audio）+ 音色模型 yu1大肥鱼 by 铭言sir（space.bilibili.com/386992101，CC BY-NC-SA 4.0，模型未改动）；配乐 ElevenLabs；社区项目，非官方' "$O"
echo "[$(date +%T)] 成片 $(stat -c %s "$O") 字节 $(sha256sum "$O" | cut -c1-64)"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,bit_rate -of compact=p=0 "$O"
../venv/bin/python tools/qc.py "$O" > out/qc.txt 2>&1 || true
ffmpeg -v error -y -i "$O" -vf scale=960:-2:flags=area,fps=30 -c:v libx264 -preset slow -crf 25 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart out/review.mp4
echo "[$(date +%T)] 小样 $(stat -c %s out/review.mp4) 字节"; echo 完
