"""菊: 带拖尾的大球, 中途变色, 内层小芯"""
from lib import *
ID, NAME, TOP, RISE = "kiku", "菊 (きく) 变色大菊", 40, 30
COLORS = ["ff4a3d", "ffd34a"]

def shell(name, at, delay, colors=COLORS, scale=1.0):
    c0, c1 = colors
    top = (at[0], at[1] + TOP, at[2])
    out = rise(name, at, TOP, RISE, delay)
    for tag, count, r, col, col2 in (("o", 260, 15, c0, c1), ("i", 90, 7, "fff2c0", c0)):
        R = r * scale
        pos = "vec3(dx*%s*e, dy*%s*e-%s, dz*%s*e)" % (n(R), n(R), fall(0.0022), n(R))
        out.append(emitter(name + "." + tag, top, count, sphere_lets() + [("e", expand(9))], pos,
            shift(col, col2) + [("color.a", fade())],
            dot(col, 0.38, " trail 7 trail_width 0 0.8"), 52, delay + RISE))
    return out
