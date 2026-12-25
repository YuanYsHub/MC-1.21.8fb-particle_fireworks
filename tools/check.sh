#!/bin/sh
# 用 ParticleViewer 校验全部函数: tools/check.sh <ParticleViewer 目录>
d=$(cd "$(dirname "$0")/.." && pwd); bad=0
for f in $(find "$d/data" -name '*.mcfunction' | sort); do
  grep -q '^pdraw particle emitter' "$f" || continue
  tmp=$(mktemp --suffix=.mcfunction); grep '^pdraw particle emitter' "$f" > "$tmp"
  out=$(cd "$1" && npm run --silent validate -- --command-file "$tmp" 2>&1) || bad=1
  echo "${f#$d/}: $(echo "$out" | cut -c1-300)"; rm "$tmp"
done; exit $bad
