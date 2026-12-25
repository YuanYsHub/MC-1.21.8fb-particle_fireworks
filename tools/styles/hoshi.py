"""五角星: 圣诞之星"""
from lib import *
ID, NAME, TOP, RISE = "hoshi", "星 (ほし) 五角星型物", 40, 30
COLORS = ["ffe14d", "ffffff"]

def shell(name, at, delay, colors=COLORS, scale=1.0):
    top = (at[0], at[1] + TOP, at[2])
    out = rise(name, at, TOP, RISE, delay)
    for tag, count, r, col in (("o", 200, 13 * scale, colors[0]), ("i", 80, 6 * scale, colors[1])):
        lets = [("s", "sample.ordinal*10/sample.count"), ("k", "floor(s)"), ("f", "s-k"),
                ("m", "k-2*floor(k/2)"),
                ("r0", "1-0.58*m"), ("r1", "0.42+0.58*m"),
                ("a0", "PI/2+k*PI/5"), ("a1", "PI/2+(k+1)*PI/5"), ("e", expand(6))]
        R = n(r)
        out.append(emitter(name + "." + tag, top, count, lets,
            "vec3((r0*cos(a0)*(1-f)+r1*cos(a1)*f)*%s*e, (r0*sin(a0)*(1-f)+r1*sin(a1)*f)*%s*e-%s, 0)" % (R, R, fall(0.0010)),
            [("color.a", fade(0.7))], dot(col, 0.55), 50, delay + RISE))
    return out
