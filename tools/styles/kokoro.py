"""心形: 正对观众 (+Z) 的双层爱心"""
from lib import *
ID, NAME, TOP, RISE = "kokoro", "心 (こころ) 爱心型物", 34, 27
COLORS = ["ff3b6b", "ffb3c8"]

def shell(name, at, delay, colors=COLORS, scale=1.0):
    top = (at[0], at[1] + TOP, at[2])
    out = rise(name, at, TOP, RISE, delay)
    for tag, count, r, col in (("o", 150, 12 * scale, colors[0]), ("i", 80, 7 * scale, colors[1])):
        R = n(r / 16)
        out.append(emitter(name + "." + tag, top, count,
            [("a", "TAU*sample.u"), ("s", "sin(a)"), ("e", expand(6))],
            "vec3(16*s*s*s*%s*e, (13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))*%s*e-%s, 0)" % (R, R, fall(0.0010)),
            [("color.a", fade(0.7))], dot(col, 0.55), 50, delay + RISE))
    return out
