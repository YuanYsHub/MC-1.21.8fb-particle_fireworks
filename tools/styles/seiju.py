"""圣树: 空中绽开一棵立体圣诞树"""
from lib import *
ID, NAME, TOP, RISE = "seiju", "聖樹 (せいじゅ) 空中圣诞树", 34, 27
COLORS = ["35e06a", "ff4040", "ffe14d"]

def shell(name, at, delay, colors=COLORS, scale=1.0):
    top = (at[0], at[1] + TOP, at[2])
    out = rise(name, at, TOP, RISE, delay)
    H, R = 22 * scale, 10 * scale
    def part(tag, count, lets, x, y, z, col, size):
        out.append(emitter(name + "." + tag, top, count, lets + [("e", expand(6))],
            "vec3((%s)*e, (%s)*e-%s, (%s)*e)" % (x, y, fall(0.0006), z),
            [("color.a", fade(0.75))], dot(col, size), 60, delay + RISE))
    for tag, count, col, size, lift in (("g", 420, colors[0], 0.4, 0), ("o", 60, colors[1], 0.7, 0.3)):
        part(tag, count,
            [("u", "(sample.ordinal+0.5)/sample.count"), ("h", "1-sqrt(1-u)"), ("t", "h*4-floor(h*4)"),
             ("r", "%s*(1-h)*(1.25-0.5*t)" % n(R)), ("a", "sample.ordinal*2.39996")],
            "r*cos(a)", "%s*h-%s+%s" % (n(H), n(H / 2), n(lift)), "r*sin(a)", col, size)
    part("s", 50, sphere_lets(), "dx*1.2", "%s+dy*1.2" % n(H / 2 + 1), "dz*1.2", colors[2], 0.5)
    part("k", 40, [("u", "sample.u")], "(sample.ordinal-2*floor(sample.ordinal/2)-0.5)*2.2",
         "0-%s-u*3" % n(H / 2), "0", "b07840", 0.45)
    return out
