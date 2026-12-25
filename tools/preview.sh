#!/bin/sh
# 渲染一个函数的胶片条: tools/preview.sh <ParticleViewer 目录> <函数文件> <输出.png> <秒,秒,...> [镜头参数]
tmp=$(mktemp --suffix=.mcfunction)
echo "execute as @p run pdraw camera pos ${5:-~ ~26 ~88 180 -4 70 0}" > "$tmp"
grep '^pdraw particle emitter' "$2" >> "$tmp"
out=$(realpath -m "$3"); rm -f "$out"
cd "$1" && timeout 500 npm run --silent render -- --command-file "$tmp" --filmstrip "$out" --seconds 60 --times "$4" --columns "${COLS:-$(echo "$4" | tr "," "\n" | wc -l)}" --width 480 --height 360
rm "$tmp"
