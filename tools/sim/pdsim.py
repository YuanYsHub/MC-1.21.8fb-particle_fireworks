#!/usr/bin/env python3
"""python3 tools/sim/pdsim.py <PdSim.jar 所在的 classpath, 用冒号分隔> <函数文件> <输出.png> <刻,刻,...>
用模组核心引擎实际运行函数里的 /pdraw 发射器, 检查公式并画出结果。
命令语法本身不经过模组解析器; 这里只复查 "look color 与 color.r 冲突" 这条规则。
编译: kotlinc -cp core.jar:gson.jar tools/sim/PdSim.kt -d pdsim.jar  (core.jar = ParticleDrawing 的 shared/core)"""
import json, math, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageChops
cp, func, out, ticks = sys.argv[1:5]

def block(s, key):
    """取出 `key { a = 公式; ... }`"""
    m = re.search(r"\b%s \{(.*?)\}" % key, s)
    if not m:
        return []
    return [tuple(x.strip() for x in kv.split("=", 1)) for kv in m.group(1).split(";") if kv.strip()]

rows = []
for line in open(func, encoding="utf-8"):
    m = re.match(r"pdraw particle emitter (\S+) at (\S+) (\S+) (\S+) sample count (\d+) ", line)
    if not m:
        continue
    name, x, y, z, n = m.groups()
    outs = dict(block(line, "both"))
    look = re.search(r" look (.*?) life (\d+) ", line)
    color = re.search(r"color (#\w+)", look.group(1))
    if color:
        if any(k in outs for k in ("color.r", "color.g", "color.b")):
            sys.exit("FAIL %s: look color 与 color.r/g/b 冲突" % name)
        h = color.group(1)[1:]
        for i, ch in enumerate("rgb"):
            outs["color." + ch] = str(int(h[2 * i:2 * i + 2], 16) / 255)
    outs.setdefault("color.a", "1")
    size = re.search(r" size ([\d.]+)", look.group(1))
    delay = re.search(r" window (\d+)", line)
    rows.append(json.dumps(dict(name=name, count=int(n), life=int(look.group(2)), delay=int(delay.group(1)) if delay else 0,
        lets=block(line, "let"), out=outs, size=float(size.group(1)) if size else 1,
        x=float(x[1:] or 0), y=float(y[1:] or 0), z=float(z[1:] or 0))))
r = subprocess.run(["java", "-cp", cp, "PdSimKt", ticks], input="\n".join(rows), capture_output=True, text=True)
log = r.stderr.strip().split("\n")
bad = [l for l in log if not l.startswith(("ok ", "Picked up"))]
print("\n".join(bad[-8:]), "| emitters:", len(rows))
if r.returncode or bad != ["failed=0"]:
    sys.exit(1)
frames = {int(t): [] for t in ticks.split(",")}
for line in r.stdout.split("\n"):
    if line:
        v = line.split()
        frames[int(v[0])].append([float(a) for a in v[1:]])
# 视角: 站在水平距离 DIST 格处, 仰视爆点方向
W, H, DIST = 480, 640, float(os.environ.get("DIST", "80"))
pitch = math.atan2(float(os.environ.get("AIM", "115")), DIST)
f = H / 2 / math.tan(math.radians(42))
sheet = Image.new("RGB", (W * len(frames), H), "#05070f")
for i, t in enumerate(sorted(frames)):
    img = Image.new("RGB", (W, H), "#05070f")
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, z, cr, cg, cb, a, size in frames[t]:
        yy, zz = y - 1.6, DIST - z
        depth = zz * math.cos(pitch) + yy * math.sin(pitch)
        up = yy * math.cos(pitch) - zz * math.sin(pitch)
        px, py = W / 2 + x * f / depth, H / 2 - up * f / depth
        r_ = max(0.7, size * 0.12 * f / depth)
        clamp = lambda v: int(255 * min(max(v, 0), 1))
        d.ellipse([px - r_, py - r_, px + r_, py + r_], fill=(clamp(cr), clamp(cg), clamp(cb), clamp(a)))
    d.text((8, 8), "%.2fs  %d" % (t / 20, len(frames[t])), fill="white")
    sheet.paste(img, (i * W, 0))
sheet.save(out)
print({t: len(v) for t, v in sorted(frames.items())})
