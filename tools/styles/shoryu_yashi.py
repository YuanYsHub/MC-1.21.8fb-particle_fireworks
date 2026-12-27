"""昇龍升尾 金色椰子蕊 紫菊先紅點滅 (命名顺序参照 fireworksvision.com/shell-name)
爆高 150 格, 开花直径约 65 格。生成规则和运动逻辑按参考实拍视频:
- 火星在弹头/星体经过的位置生成, 之后不再跟随星体, 只做很小的自由落体
- 开花是约 40 根笔直的长拖尾: 刚生成时亮, 再转金、转黄绿, 稀疏闪烁后熄灭
- 星尖后期变色并闪灭; 中心和升空尾迹留下淡蓝色烟线
所有粒子都由 "第 k 个粒子在第 a 刻的位置和颜色" 描述, /pdraw 和 /particleex 共用。"""
import math, random
from lib import *

ID, NAME = "shoryu_yashi", "昇龙 金椰芯 紫先红点灭"
TOP, RISE = 150, 106                      # 爆点高度(格), 升空用时(刻, 5.3 秒)
COLORS = ["a050ff", "ff2a3a", "ffc23c"]   # 紫, 先红, 金
R_OUT, R_PALM = 32.5, 17                  # 外层半径, 椰子蕊半径
STARS, PALMS = 40, 8
T_FULL = 80.0                             # 星体飞到最大半径的刻数

SMOKE = (0.32, 0.4, 0.6)

def rgbf(h):
    return [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]

def step(x):
    return "min(max((%s)*1000,0),1)" % x

def ramp(x):
    return "min(max(%s,0),1)" % x

def rnd(k, seed, i):
    h = "sin(%s*%.4f+%.3f)*43758.5453" % (k, 12.9898 + i * 7.31, seed * (i + 1))
    return "(%s-floor(%s))" % (h, h)

def mix(c0, c1, c2):
    """按变量 c1, c2 做两段渐变"""
    return "(%.3f+(%.3f)*c1+(%.3f)*c2)" % (c0, c1 - c0, c2 - c1)

# ---------------- 开花的星体 ----------------
def stars():
    """固定随机种子: 每次生成结果相同"""
    r = random.Random(1227)
    out = []
    for i in range(STARS):                       # 紫菊: 球面均匀分布, 带少量抖动
        y = 1 - 2 * (i + 0.5) / STARS
        h, g = math.sqrt(1 - y * y), i * 2.39996
        v = [c + r.gauss(0, 0.07) for c in (h * math.cos(g), y, h * math.sin(g))]
        m = math.sqrt(sum(c * c for c in v))
        out.append(dict(kind="kiku", d=[c / m for c in v], R=R_OUT * r.gauss(0.99, 0.03),
                        end=r.uniform(78, 86), g=r.uniform(0.0004, 0.0006), n=190, head=16,
                        seed=r.uniform(1, 50), turn=r.uniform(52, 60), blink=r.uniform(64, 72),
                        period=r.uniform(1.6, 2.6)))
    tilt = r.random() * 6.28
    for i in range(PALMS):                       # 金色椰子蕊: 内层少量粗金枝
        az = tilt + i * 6.283 / PALMS + r.uniform(-0.25, 0.25)
        el = math.radians((10, 50, -25, 65, -5, 35, 15, -55)[i] + r.uniform(-7, 7))
        out.append(dict(kind="palm", d=[math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az)],
                        R=R_PALM * r.uniform(0.85, 1.12), end=r.uniform(60, 70), g=r.uniform(0.0011, 0.0015),
                        n=100, head=4, seed=r.uniform(1, 50)))
    return out

def star(st, k, a, colors):
    purple, red, _ = colors
    palm = st["kind"] == "palm"
    R = lambda i: rnd(k, st["seed"], i)
    v = [("hd", step("%d-%s-0.5" % (st["head"], k))), ("u0", R(0)),
         ("s", "hd*%s+(1-hd)*%.2f*u0" % (a, st["end"])), ("tp", "min(s,%.2f)" % st["end"]),
         ("u", "tp/%.1f" % T_FULL),                       # 半径: 爆开一瞬间很快, 之后缓慢减速
         ("e", "%.3f*(0.2*(1-exp(0-tp/4))+0.8*u*(1.15-0.15*u))" % st["R"]),
         ("q", "max(%s-s,0)" % a), ("m", R(4)),
         ("sm", "0" if palm else "(1-hd)*" + step("0.1-m")),     # 烟线
         ("du", "(1-hd)*" + step("m-0.78")),                      # 四散的碎火星
         ("w", "hd*%.2f+(1-hd)*(%.2f+0.008*q+du*(0.5+0.025*q))" % ((0.5, 0.2) if palm else (0.45, 0.06)))]
    for i, (axis, d) in enumerate(zip("xyz", st["d"])):
        extra = "-%.5f*tp*tp-(1-hd)*(1-0.6*sm)*0.0006*q*q" % st["g"] if axis == "y" else ""
        v.append(("p" + axis, "%.4f*e+w*(%s-0.5)%s" % (d, R(i + 1), extra)))
    v += [("c1", ramp("(q-12)/10")), ("c2", ramp("(q-24)/12")),
          ("tw", "1-%s*%s*0.65" % (step("q-26"), step("sin(%s*1.9+%s*2.3)" % (a, k)))),
          ("sp", "%s*tw" % ramp("(%s-q)/14" % (("12+26*%s+0.45*s" if palm else "10+36*%s+0.5*s") % R(5))))]
    fade = ramp("(%.2f-%s)/10" % (st["end"] + 8, a))
    if palm:
        v.append(("al", "%s*(hd*%s+(1-hd)*0.55*sp)" % (step("%s-s+0.01" % a), fade)))
        head = (1.0, 0.88, 0.5)
        young, mid, old = (1.0, 0.86, 0.45), (1.0, 0.66, 0.18), (0.8, 0.45, 0.12)
    else:
        on = step("sin(%s*%.2f+%.2f)+0.1" % (a, st["period"], st["seed"]))
        v.append(("al", "%s*(hd*%s*(1-%s*(1-%s))+(1-hd)*((1-sm)*0.75*sp+sm*0.4*%s))"
                  % (step("%s-s+0.01" % a), fade, step("%s-%.2f" % (a, st["blink"])), on,
                     ramp("(112-%s)/28" % a))))
        v.append(("c", ramp("(%s-%.2f)/6" % (a, st["turn"]))))
        head = None
        young, mid, old = (0.92, 0.8, 1.0), (1.0, 0.85, 0.48), (0.66, 0.82, 0.3)
    for i, ch in enumerate(("cr", "cg", "cb")):
        h = "%.3f" % head[i] if head else "(%.3f+(%.3f)*c)" % (purple[i], red[i] - purple[i])
        v.append((ch, "hd*%s+(1-hd)*((1-sm)*%s+sm*%.3f)" % (h, mix(young[i], mid[i], old[i]), SMOKE[i])))
    return v

# ---------------- 升空: 昇龍 ----------------
def rise(k, a):
    R = lambda i: rnd(k, 7.7, i)
    v = [("hd", step("100-%s-0.5" % k)),
         ("tb", "hd*min(%s,%d)+(1-hd)*%d*%s" % (a, RISE, RISE, R(0))),
         ("h", "%d*(1-(1-tb/%d)*(1-tb/%d))" % (TOP, RISE, RISE)),
         ("q", "max(%s-tb,0)" % a), ("m", R(4)), ("sm", "(1-hd)*" + step("0.12-m")),
         ("w", "hd*1.1+(1-hd)*(0.3+0.012*q)"),
         ("px", "0.9*sin(tb*0.23)+0.35*sin(tb*0.71+2)+w*(%s-0.5)" % R(1)),
         ("py", "h+w*(%s-0.5)-(1-hd)*(1-0.7*sm)*0.0006*q*q" % R(2)),
         ("pz", "0.9*cos(tb*0.23)+0.35*cos(tb*0.71+2)+w*(%s-0.5)" % R(3)),
         ("c1", ramp("(q-10)/14")), ("c2", ramp("(q-24)/16")),
         ("sp", ramp("(22+46*%s-q)/14" % R(5))),
         ("al", "%s*(hd*%s+(1-hd)*((1-sm)*sp+sm*0.35*%s))"
          % (step("%s-tb+0.01" % a), step("%.1f-%s" % (RISE + 0.5, a)), ramp("(%d-%s)/30" % (RISE + 80, a))))]
    for i, ch in enumerate(("cr", "cg", "cb")):
        v.append((ch, "hd*%.3f+(1-hd)*((1-sm)*%s+sm*%.3f)"
                  % ((1.0, 0.97, 0.88)[i], mix((1.0, 0.95, 0.82)[i], (1.0, 0.82, 0.42)[i], (0.62, 0.78, 0.3)[i]), SMOKE[i])))
    return v

def burst_ball(k, a, seed, radius, alpha, color, sink="0"):
    """爆点的球形小团: 闪光 / 残留的中心烟团 / 发射口火焰"""
    R = lambda i: rnd(k, seed, i)
    return [("h", "1-2*%s" % R(0)), ("o", "sqrt(1-h*h)"), ("g", "%s*6.283185" % R(1)),
            ("r", "(0.2+0.8*%s)*%s" % (R(2), radius)),
            ("px", "r*o*cos(g)"), ("py", "r*h-%s" % sink), ("pz", "r*o*sin(g)"),
            ("al", alpha), ("cr", "%.3f" % color[0]), ("cg", "%.3f" % color[1]), ("cb", "%.3f" % color[2])]

def groups(colors):
    """[(名字, 是否在爆点, 粒子数, 模型(k,a), 延迟刻, 寿命刻, 点大小)]"""
    cols = [rgbf(c) for c in colors]
    out = [("launch", False, 120, lambda k, a: burst_ball(k, a, 3.1, "3*(1-exp(0-%s/3))" % a,
            ramp("1-%s/16" % a), (1.0, 0.5, 0.15)), 0, 18, 1.2),
           ("rise", False, 1500, rise, 0, RISE + 82, 1.0),
           ("flash", True, 160, lambda k, a: burst_ball(k, a, 5.3, "5*(1-exp(0-%s/2))" % a,
            "0.7*" + ramp("1-%s/8" % a), (1.0, 0.95, 0.92)), RISE, 10, 1.8),
           ("core", True, 60, lambda k, a: burst_ball(k, a, 9.9, "2.2",
            "0.25*" + ramp("(100-%s)/45" % a), (0.78, 0.74, 0.6), "0.0002*%s*%s" % (a, a)), RISE, 100, 1.6)]
    for i, st in enumerate(stars()):
        out.append(("s%d" % i, True, st["n"], lambda k, a, st=st: star(st, k, a, cols), RISE,
                    int(st["end"]) + (72 if st["kind"] == "palm" else 84), 0.8 if st["kind"] == "palm" else 0.75))
    return out

# ---------------- ParticleDrawing ----------------
def shell(name, at, delay, colors=COLORS, scale=1.0):
    top = (at[0], at[1] + TOP, at[2])
    return [emitter("%s.%s" % (name, g), top if burst else at, count,
                    model("sample.ordinal", "particle.ageTicks"), "vec3(px, py, pz)",
                    [("color.r", "cr"), ("color.g", "cg"), ("color.b", "cb"), ("color.a", "al")],
                    dot("ffffff", size), life, delay + wait)
            for g, burst, count, model, wait, life, size in groups(colors)]

# ---------------- AnotherColorBlock ----------------
def acb(at=(0, 0, 0), colors=COLORS):
    top = (at[0], at[1] + TOP, at[2])
    out = []
    # 每组一条命令: 出生偏移 (0.5+0.02*k, 0, 0) 记录粒子序号 k
    for g, burst, count, model, wait, life, _ in groups(colors):
        speed = ("a=max(t-%d,0); k=floor((ddis-0.5)/0.02+0.5); " % wait +
                 "".join("%s=%s; " % kv for kv in model("k", "a")) +
                 "vx,vy,vz=px-x, py-y, pz-z; alpha=(t>=%d)*al" % wait)
        out.append('particleex rgbaparameter minecraft:end_rod %s 0 0 0 0 %d "%s" 1 %d "%s" 1 xh_acb'
                   % (rel(*(top if burst else at)), count - 1,
                      "k=t; x,y,z,cr,cg,cb,alpha=0.5+0.02*k,0,0,1,1,1,0", wait + life, speed))
    return out
