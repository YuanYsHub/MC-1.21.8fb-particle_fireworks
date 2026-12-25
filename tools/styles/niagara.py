"""尼亚加拉: 横贯会场的光之瀑布"""
from lib import *
ID, NAME, TOP, RISE = "niagara", "ナイアガラ 光之瀑布", 0, 0
COLORS = ["fff0c8"]

def shell(name, at, delay, colors=COLORS, scale=1.0):
    w, h = 64 * scale, 20
    wire = emitter(name + ".w", (at[0], at[1] + h, at[2]), 160, [("x", "(sample.u-0.5)*%s" % n(w))],
        "vec3(x, 0, 0)", [("color.a", fade(0.8))], dot("ffd080", 0.45), 130, delay)
    drops = emitter(name + ".d", (at[0], at[1] + h, at[2]), 1600,
        [("x", "(sample.u-0.5)*%s" % n(w)), ("lag", "70*%s" % hsh(1)),
         ("s", "max(particle.ageTicks-lag,0)"), ("v", "0.2+0.12*%s" % hsh(2)),
         ("j", "(%s-0.5)*0.8" % hsh(3))],
        "vec3(x+j*s/40, 0-min(v*s+0.002*s*s,%d), j*s/60)" % h,
        [("color.a", "clamp(particle.ageTicks-lag,0,1)*clamp((60-s)/20,0,1)")],
        dot(colors[0], 0.25, " trail 6 trail_width 0 0.8"), 130, delay)
    return [wire, drops]
