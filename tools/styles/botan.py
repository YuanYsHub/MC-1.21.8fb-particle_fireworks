"""牡丹: 无拖尾的实心亮球, 双层同心"""
from lib import *
ID, NAME, TOP, RISE = "botan", "牡丹 (ぼたん) 双层牡丹", 36, 28
COLORS = ["55c8ff", "ff66cc"]

def shell(name, at, delay, colors=COLORS, scale=1.0):
    top = (at[0], at[1] + TOP, at[2])
    out = rise(name, at, TOP, RISE, delay)
    for tag, count, r, col in (("o", 280, 13 * scale, colors[0]), ("i", 140, 7 * scale, colors[1])):
        R = n(r)
        out.append(emitter(name + "." + tag, top, count, sphere_lets() + [("e", expand(6))],
            "vec3(dx*%s*e, dy*%s*e-%s, dz*%s*e)" % (R, R, fall(0.0018), R),
            [("color.a", fade(0.6))], dot(col, 0.55), 36, delay + RISE))
    return out
