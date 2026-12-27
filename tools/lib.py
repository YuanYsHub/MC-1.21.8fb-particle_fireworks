"""烟花公共部件。所有样式都是: 升空弹(球形弹头 + 尖尾) -> 爆炸。"""
import math, re

def hsh(k):
    """按粒子序号生成 0..1 的固定伪随机数"""
    e = "sin(sample.ordinal*%.4f+%.4f)*43758.5453" % (12.9898 + k * 7.31, 1.7 * k + 0.5)
    return "(%s-floor(%s))" % (e, e)

def n(v):
    return ("%.3f" % v).rstrip("0").rstrip(".")

def rel(x, y, z):
    return " ".join("~" + (n(v) if abs(v) > 1e-9 else "") for v in (x, y, z))

def emitter(name, at, count, lets, pos, sets, look, life, delay):
    """一次性爆发的发射器。pos/sets 在出生和每刻都求值。"""
    s = "pdraw particle emitter %s at %s sample count %d" % (name, rel(*at), count)
    if lets:
        s += " let { %s }" % " ".join("%s = %s;" % kv for kv in lets)
    s += " both { pos = %s;" % pos
    s += "".join(" %s = %s;" % kv for kv in sets) + " }"
    # 模组规定: 公式写了 color.r/g/b 时, look 里不能再写 color, 否则整条命令被拒绝 (函数里不显示报错)
    if any(k[:7] in ("color.r", "color.g", "color.b") or k == "color" for k, _ in sets):
        look = re.sub(r"^color #\w+ ", "", look)
    s += " look %s life %d rate all max all" % (look, life)
    if delay:
        s += " window %d" % delay
    return s + " burst"

def dot(color, size, extra=""):
    return "color %s style soft_dot size %s glow additive emission 2%s" % ("#" + color, n(size), extra)

def rise(name, at, height, ticks, delay, color="ffd9a0"):
    """升空弹: 弹头小球 + 越远越细越稀的尖尾, 减速上升到爆点"""
    def y(t):
        q = "clamp((%s)/%d,0,1)" % (t, ticks)
        return "(%s*(1-(1-%s)*(1-%s)))" % (n(height), q, q)
    # 弹头
    head = emitter(name + ".h", at, 24,
        [("a", "sample.ordinal*2.39996"), ("v", "1-2*(sample.ordinal+0.5)/sample.count")],
        "vec3(0.22*sqrt(1-v*v)*cos(a), %s+0.22*v, 0.22*sqrt(1-v*v)*sin(a))" % y("particle.ageTicks"),
        [], dot("fff4d6", 0.22), ticks, delay)
    # 尾巴: 每颗粒子落后弹头 lag 刻, 越落后散得越开但越少
    tail = emitter(name + ".t", at, 90,
        [("q", hsh(1)), ("lag", "0.6+9*q*q"), ("w", "0.22*(1-lag/10)"),
         ("a", "%s*TAU" % hsh(2)), ("r", "w*sqrt(%s)" % hsh(3)), ("s", "particle.ageTicks-lag")],
        "vec3(r*cos(a), %s, r*sin(a))" % y("s"),
        [("color.a", "clamp(s,0,1)*(1-lag/10)")], dot(color, 0.14), ticks, delay)
    return [head, tail]

def sphere_lets():
    """斐波那契球面上均匀分布的方向 (dx,dy,dz)"""
    return [("a", "sample.ordinal*2.39996"), ("dy", "1-2*(sample.ordinal+0.5)/sample.count"),
            ("h", "sqrt(1-dy*dy)"), ("dx", "h*cos(a)"), ("dz", "h*sin(a)")]

def expand(tau):
    """空气阻力: 先快后慢地撑开"""
    return "(1-exp(0-particle.ageTicks/%s))" % n(tau)

def fall(g):
    return "%s*particle.ageTicks*particle.ageTicks" % ("%.5f" % g)

def fade(start=0.65):
    return "clamp((1-particle.progress)/%s,0,1)" % n(1 - start)

def shift(c0, c1, at=0.5):
    """寿命过了 at 之后从 c0 变成 c1"""
    a, b = [[int(c[i:i+2], 16) / 255 for i in (0, 2, 4)] for c in (c0, c1)]
    k = "clamp((particle.progress-%s)*6,0,1)" % n(at)
    return [("color." + ch, "%.3f+(%.3f)*%s" % (a[i], b[i] - a[i], k)) for i, ch in enumerate("rgb")]
