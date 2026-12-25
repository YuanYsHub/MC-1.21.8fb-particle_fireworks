"""千轮: 主弹之后四处绽开的小花"""
import random
from lib import *
ID, NAME, TOP, RISE = "senrin", "千輪 (せんりん) 满天小菊", 38, 29
COLORS = ["ff5050", "50ff8c", "50b4ff", "ffd040", "d470ff", "ffffff"]

def shell(name, at, delay, colors=COLORS, scale=1.0):
    rnd = random.Random(1225)
    out = rise(name, at, TOP, RISE, delay)
    for i in range(16):
        while True:
            p = [rnd.uniform(-1, 1) for _ in range(3)]
            if sum(v * v for v in p) <= 1:
                break
        c = (at[0] + p[0] * 15 * scale, at[1] + TOP + p[1] * 10 * scale, at[2] + p[2] * 9 * scale)
        out.append(emitter("%s.s%d" % (name, i), c, 60, sphere_lets() + [("e", expand(4))],
            "vec3(dx*3.6*e, dy*3.6*e-%s, dz*3.6*e)" % fall(0.0020),
            [("color.a", fade(0.5))], dot(colors[i % len(colors)], 0.4), 22,
            delay + RISE + 6 + rnd.randrange(14)))
    return out
