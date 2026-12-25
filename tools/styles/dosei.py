"""土星: 球心加一道倾斜光环"""
from lib import *
ID, NAME, TOP, RISE = "dosei", "土星 (どせい) 光环型物", 38, 29
COLORS = ["b07bff", "ffe27a"]

def shell(name, at, delay, colors=COLORS, scale=1.0):
    top = (at[0], at[1] + TOP, at[2])
    out = rise(name, at, TOP, RISE, delay)
    R = n(6 * scale)
    out.append(emitter(name + ".b", top, 150, sphere_lets() + [("e", expand(7))],
        "vec3(dx*%s*e, dy*%s*e-%s, dz*%s*e)" % (R, R, fall(0.0012), R),
        [("color.a", fade())], dot(colors[0], 0.5), 46, delay + RISE))
    R = n(14 * scale)
    out.append(emitter(name + ".r", top, 140, [("a", "TAU*sample.u"), ("e", expand(7))],
        "vec3(cos(a)*%s*e, (sin(a)*0.35+cos(a)*0.3)*%s*e-%s, sin(a)*0.9*%s*e)" % (R, R, fall(0.0012), R),
        [("color.a", fade())], dot(colors[1], 0.5), 46, delay + RISE))
    return out
