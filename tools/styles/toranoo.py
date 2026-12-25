"""虎尾: 地面斜向喷射的扇形火柱"""
from lib import *
ID, NAME, TOP, RISE = "toranoo", "虎の尾 (とらのお) 地面扇形喷花", 0, 0
COLORS = ["ffb040"]

def shell(name, at, delay, colors=COLORS, scale=1.0):
    out = []
    for i, vx in enumerate((-0.55, -0.28, 0.0, 0.28, 0.55)):
        out.append(emitter("%s.j%d" % (name, i), at, 220,
            [("lag", "40*%s" % hsh(1)), ("s", "max(particle.ageTicks-lag,0)"),
             ("jx", "(%s-0.5)*0.14" % hsh(2)), ("jz", "(%s-0.5)*0.14" % hsh(3)),
             ("vy", "1.15+0.25*%s" % hsh(4))],
            "vec3((%s+jx)*s*%s, (vy*s-0.028*s*s)*%s, jz*s)" % (n(vx), n(scale), n(scale)),
            [("color.a", "clamp(particle.ageTicks-lag,0,1)*clamp((34-s)/12,0,1)")],
            dot(colors[i % len(colors)], 0.22, " trail 4 trail_width 0 0.8"), 76, delay))
    return out
