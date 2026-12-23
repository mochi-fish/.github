#!/bin/bash
# 只换声音：画面那条原样搬过来，不重压，几秒钟的事。
#   tools/resound.sh 声音文件（wav 或 m4a） [成片 out/film.mp4]
# 换好以后核对：画面一个包没变，m4a 的声音也是原样搬进去的。旧成片留成 *.old.mp4
set -euo pipefail
cd "$(dirname "$0")/.."
A=$(realpath "${1:?要给一个声音文件}"); O=${2:-out/film.mp4}; N=${O%.mp4}.new.mp4
T=$(node -p "Math.max(...Object.values(JSON.parse(require('fs').readFileSync('data/cut.json'))).map(c=>c.end)).toFixed(3)")
case $A in *.m4a) AC=(-c:a copy);; *) AC=(-c:a aac -b:a 320k -ar 48000);; esac
ffmpeg -v error -y -i "$O" -i "$A" -i tools/film.ffmeta -map 0:v -map 1:a -map_metadata 2 -c:v copy "${AC[@]}" -t $T -movflags +faststart "$N"
h() { ffmpeg -v error -i "$1" -map 0:$2 -c copy -f framehash -hash sha256 - | grep -v '^#' | awk -F, '{print $NF}' | sha256sum | cut -c1-64; }
[ "$(h "$O" v)" = "$(h "$N" v)" ] || { echo '画面对不上，没换'; exit 1; }
case $A in *.m4a) [ "$(h "$A" a)" = "$(h "$N" a)" ] || { echo '声音对不上，没换'; exit 1; };; esac
mv "$O" "${O%.mp4}.old.mp4"; mv "$N" "$O"
echo "成片 $(stat -c %s "$O") 字节 $(sha256sum "$O" | cut -c1-64)"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,start_time,duration,bit_rate:format_tags -of compact=p=0 "$O"
