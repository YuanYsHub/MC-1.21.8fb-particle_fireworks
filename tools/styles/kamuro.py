"""冠菊: 金色长尾, 缓缓垂落成柳"""
from lib import *
ID, NAME, TOP, RISE = "kamuro", "冠 (かむろ) 金色垂柳", 44, 32
COLORS = ["ffc23c"]

def shell(name, at, delay, colors=COLORS, scale=1.0):
    top = (at[0], at[1] + TOP, at[2])
    R = n(16 * scale)
    return rise(name, at, TOP, RISE, delay) + [emitter(name + ".w", top, 220,
        sphere_lets() + [("e", expand(14)), ("k", "0.8+0.2*%s" % hsh(1))],
        "vec3(dx*k*%s*e, dy*k*%s*e-%s, dz*k*%s*e)" % (R, R, fall(0.0024), R),
        [("color.a", fade(0.55))],
        dot(colors[0], 0.3, " trail 22 trail_width 0 0.9"), 90, delay + RISE)]
