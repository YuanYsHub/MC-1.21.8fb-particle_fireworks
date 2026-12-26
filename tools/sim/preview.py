#!/usr/bin/env python3
"""python3 tools/sim/preview.py <AnotherColorBlock源码目录> <jar目录(guava, asm)> <函数文件> <输出.png> <刻,刻,...>"""
import glob, math, os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageChops
acb, jars, func, out, ticks = sys.argv[1:6]
here = os.path.dirname(os.path.abspath(__file__))
util = acb + "/common/src/main/java/com/noone/particleex/util"
cp = os.pathsep.join(glob.glob(jars + "/*.jar"))
build = tempfile.mkdtemp()
src = [f for f in glob.glob(util + "/*.java") if re.search(r"/(Expression\w*|ClassExpression|CodeGen|Lexer|Parser|Token|EnumToken|ParticleStruct|IExecutable|MessageBridge|IMessageSink|MatrixUtil|Optimize)\.java$", f)]
subprocess.run(["javac", "-d", build, "-cp", cp] + src + [here + "/Sim.java"], check=True, capture_output=True)
rows = []
for line in open(func, encoding="utf-8"):
    m = re.match(r'particleex rgbaparameter \S+ (\S+) (\S+) (\S+) \S+ \S+ \S+ (\S+) (\S+) "([^"]*)" (\S+) (\d+) "([^"]*)"', line)
    if m:
        x, y, z, b, e, init, step, age, speed = m.groups()
        pos = [v[1:] or "0" for v in (x, y, z)]
        rows.append("\t".join(pos + [b, e, step, age, init, speed]))
r = subprocess.run(["java", "-cp", build + os.pathsep + cp, "Sim", ticks], input="\n".join(rows), capture_output=True, text=True, check=True)
if "Exception" in r.stderr:
    sys.exit(r.stderr[:2000])
frames = {int(t): [] for t in ticks.split(",")}
for line in r.stdout.split("\n"):
    if line:
        v = line.split()
        frames[int(v[0])].append([float(a) for a in v[1:]])
W, H = 480, 360
f = H / 2 / math.tan(math.radians(35))
sheet = Image.new("RGB", (W * len(frames), H), "#070b16")
for i, t in enumerate(sorted(frames)):
    img = Image.new("RGB", (W, H), "#070b16")
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, z, cr, cg, cb, a in frames[t]:
        depth = float(os.environ.get("CAM", "88")) - z
        px, py = W / 2 + x * f / depth, H / 2 - (y - float(os.environ.get("CAMY", "30"))) * f / depth
        d.ellipse([px - 1.6, py - 1.6, px + 1.6, py + 1.6], fill=(int(cr * 255), int(cg * 255), int(cb * 255), int(a * 255)))
    d.text((8, 8), "%.2fs  %d" % (t / 20, len(frames[t])), fill="white")
    sheet.paste(img, (i * W, 0))
sheet.save(out)
print(r.stderr.strip().split("\n")[-1], {t: len(v) for t, v in frames.items()})
TOP = float(os.environ.get("TOP", "0"))
if TOP:   # 实测: 各刻离爆心 (含整体下坠前的爆点) 最远的距离
    for t in sorted(frames):
        if frames[t]:
            ys = [p[1] for p in frames[t]]
            print(t, "max_r %.1f" % max(math.dist(p[:3], (0, TOP, 0)) for p in frames[t]),
                  "width %.1f" % (max(p[0] for p in frames[t]) - min(p[0] for p in frames[t])), "y %.0f..%.0f" % (min(ys), max(ys)))
