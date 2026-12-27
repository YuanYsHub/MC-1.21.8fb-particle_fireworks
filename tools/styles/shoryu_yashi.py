"""昇龍升尾 金色椰子蕊 紫菊先紅點滅 (命名顺序参照 fireworksvision.com/shell-name)
爆高 150 格, 开花直径约 65 格。shell() 用 /pdraw, acb() 用 /particleex, 共用同一套星体模型:
每颗星有自己的三维方向/速度/燃尽时间, 拖尾是它飞过后留在原地、散开下坠的火星。"""
import math, random
from lib import *

ID, NAME = "shoryu_yashi", "昇龙 金椰芯 紫先红点灭"
TOP, RISE = 150, 80                       # 爆点高度(格), 升空用时(刻, 4 秒)
COLORS = ["a050ff", "ff2a3a", "ffc23c"]   # 紫, 先红, 金
R_OUT, R_PALM = 32.5, 27              # 外层半径, 椰叶射程
STARS, PALMS = 170, 9
TAIL_LAG = 30                             # 龙尾最长落后刻数

def sphere(i, n_):
    y = 1 - 2 * (i + 0.5) / n_
    h, a = math.sqrt(1 - y * y), i * 2.39996
    return h * math.cos(a), y, h * math.sin(a)

# ---------------- 星体模型 ----------------
def stars():
    """固定随机种子: 每次生成结果相同"""
    rnd = random.Random(1227)
    def jitter(d, amt):
        v = [c + rnd.gauss(0, amt) for c in d]
        m = math.sqrt(sum(c * c for c in v))
        return [c / m for c in v]
    out = []
    tilt = rnd.random() * 6.28
    for i in range(PALMS):                       # 椰叶: 少量彗星, 方位和仰角都不均匀
        az = tilt + i * 6.283 / PALMS + rnd.uniform(-0.25, 0.25)
        el = math.radians((8, 48, 27, 62, -5, 38, 15, 70, 33)[i % 9] + rnd.uniform(-7, 7))
        d = (math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az))
        out.append(dict(kind="palm", d=d, R=R_PALM * rnd.uniform(0.82, 1.1), tau=rnd.uniform(15, 19),
                        g=rnd.uniform(0.34, 0.42), end=rnd.uniform(58, 74), life=72, head=7, n=340,
                        hr=0.9, w=0.6, seed=rnd.uniform(1, 50)))
    for i in range(STARS):                       # 外层菊: 球面上打乱, 快慢和燃尽时间各不相同
        d = jitter(sphere(i, STARS), 0.09)
        out.append(dict(kind="kiku", d=d, R=R_OUT * rnd.gauss(0.99, 0.035), tau=rnd.uniform(10, 12.5),
                        g=rnd.uniform(0.09, 0.14), end=rnd.uniform(68, 94), life=20, head=2, n=22,
                        hr=0.45, w=0.3, seed=rnd.uniform(1, 50), turn=rnd.uniform(34, 46),
                        blink=rnd.uniform(52, 66), period=rnd.uniform(2.0, 3.6), bright=rnd.uniform(0.55, 1.0)))
    return out

def model(st, k, a, colors):
    """返回 [(变量, 表达式)]: 第 k 个粒子在爆后第 a 刻的 px,py,pz, cr,cg,cb, al。两个模组通用"""
    purple, red, gold = colors
    step = lambda x: "min(max((%s)*1000,0),1)" % x
    def rnd(i):
        h = "sin(%s*%.4f+%.3f)*43758.5453" % (k, 12.9898 + i * 7.31, st["seed"] * (i + 1))
        return "(%s-floor(%s))" % (h, h)
    v = [("hd", step("%d-%s-0.5" % (st["head"], k))), ("u0", rnd(0)), ("sb", ("%.2f*u0*u0*u0" if st["kind"] == "palm" else "%.2f*u0") % st["end"]),
         ("s", "hd*%s+(1-hd)*sb" % a), ("tp", "min(s,%.2f)" % st["end"]), ("q", "max(%s-s,0)" % a),
         ("ex", "1-exp(0-tp/%.2f)" % st["tau"]), ("e", "%.3f*ex" % st["R"]),
         ("drop", "%.3f*(tp-%.2f*ex)" % (st["g"], st["tau"])),
         ("sc", "hd*%.2f+(1-hd)*(%.2f+0.045*q)" % (st["hr"], st["w"]))]
    for i, (axis, d) in enumerate(zip("xyz", st["d"])):
        extra = "-drop-(1-hd)*0.0035*q*q" if axis == "y" else ""
        v.append(("p" + axis, "%.4f*e+sc*(%s-0.5)%s" % (d, rnd(i + 1), extra)))
    v.append(("live", "%s*%s" % (step(a), step("%s-s+0.01" % a))))
    if st["kind"] == "palm":
        heada = "min(max((%.2f-%s)/10,0),1)" % (st["end"], a)
        spark = "max(1-q/(%d*(0.5+%s)),0)*%s" % (st["life"], rnd(4), step("%.2f-sb" % st["end"]))
        v.append(("al", "live*(hd*%s+(1-hd)*%s)" % (heada, spark)))
        hc, sc = (1.0, 0.85, 0.45), gold
    else:
        on = step("sin(%s*%.2f+%.2f)+0.1" % (a, st["period"], st["seed"]))
        heada = "min(max((%.2f-%s)/14,0),1)*(1-%s*(1-%s))" % (st["end"], a, step("%s-%.2f" % (a, st["blink"])), on)
        spark = "0.9*max(1-q/(%d*(0.4+%s)),0)*%s" % (st["life"], rnd(4), step("42-sb"))
        v.append(("al", "live*%.2f*(hd*%s+(1-hd)*%s)" % (st["bright"], heada, spark)))
        v.append(("c", "min(max((%s-%.2f)/6,0),1)" % (a, st["turn"])))
        hc, sc = None, (0.85, 0.5, 0.2)        # 引き: 暗橙色炭火
    for i, ch in enumerate(("cr", "cg", "cb")):
        h = "%.3f" % hc[i] if hc else "(%.3f+(%.3f)*c)" % (purple[i], red[i] - purple[i])
        v.append((ch, "hd*%s+(1-hd)*%.3f" % (h, sc[i])))
    return v

def rgbf(h):
    return [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]

def last(st):
    return int(st["end"] + st["life"] * 1.6) + 2

# ---------------- ParticleDrawing ----------------
def shell(name, at, delay, colors=COLORS, scale=1.0):
    cols = [rgbf(c) for c in colors]
    gold = colors[2]
    top = (at[0], at[1] + TOP, at[2])
    def y(t):
        q = "clamp((%s)/%d,0,1)" % (t, RISE)
        return "(%d*(1-(1-%s)*(1-%s)))" % (TOP, q, q)
    wob = lambda f: "(1.5*%s(s*0.31)+0.7*%s(s*0.83+2))" % (f, f)
    out = [emitter(name + ".h", at, 80, sphere_lets() + [("s", "particle.ageTicks"), ("k", hsh(9))],
        "vec3(%s+1.2*k*dx, %s+1.2*k*dy, %s+1.2*k*dz)" % (wob("sin"), y("s"), wob("cos")),
        [], dot("fff2c0", 1.6), RISE, delay)]
    out.append(emitter(name + ".t", at, 900,
        [("q", hsh(1)), ("lag", "0.5+%d*q*q" % TAIL_LAG), ("w", "0.4+0.09*lag"),
         ("s", "particle.ageTicks-lag")],
        "vec3(%s+w*(%s-0.5)*2, %s-0.006*lag*lag+w*(%s-0.5), %s+w*(%s-0.5)*2)"
        % (wob("sin"), hsh(2), y("s"), hsh(3), wob("cos"), hsh(4)),
        [("color.a", "clamp(s,0,1)*(1-lag/%d)*(0.4+0.6*%s)" % (TAIL_LAG + 2, hsh(5)))],
        dot(gold, 1.0), RISE + 6, delay))
    start = delay + RISE
    out.append(emitter(name + ".f", top, 160, sphere_lets() + [("e", expand(2)), ("k", "0.2+0.8*%s" % hsh(5))],
        "vec3(dx*9*k*e, dy*9*k*e, dz*9*k*e)", [("color.a", fade(0.1))], dot("fff6e0", 1.8), 9, start))
    out.append(emitter(name + ".tr", top, 260,
        [("v", hsh(1)), ("w", "0.3+1.2*v")],
        "vec3(1.5*v*v*7+w*(%s-0.5), 0-32*v-0.0015*particle.ageTicks*particle.ageTicks*(%s), w*(%s-0.5))" % (hsh(2), hsh(3), hsh(4)),
        [("color.a", "clamp((65-30*v-30*%s-particle.ageTicks)/14,0,1)" % hsh(5))], dot(gold, 1.0), 68, start))
    for i, st in enumerate(stars()):
        lets = model(st, "sample.ordinal", "particle.ageTicks", cols)
        palm = st["kind"] == "palm"
        out.append(emitter("%s.s%d" % (name, i), top, st["n"], lets, "vec3(px, py, pz)",
            [("color.r", "cr"), ("color.g", "cg"), ("color.b", "cb"), ("color.a", "al")],
            dot("ffffff", 1.0 if palm else 0.9 + 0.8 * st["bright"]), last(st), start))
    return out

# ---------------- AnotherColorBlock ----------------
def cmd(at, count, init, age, speed):
    return ('particleex rgbaparameter minecraft:end_rod %s 0 0 0 0 %d "%s" 1 %d "%s" 1 xh_acb'
            % (rel(*at), count - 1, init, age, speed))

def acb(at=(0, 0, 0), colors=COLORS):
    cols = [rgbf(c) for c in colors]
    gold = cols[2]
    top = (at[0], at[1] + TOP, at[2])
    col = lambda c: "%.3f,%.3f,%.3f" % tuple(c)
    out = []
    # 升龙: 出生偏移 dx,dz (千分之一格) 记横向散布, dy 记落后弹头的刻数
    for count, lag, width, c in ((100, "0", "1.2", rgbf("fff2c0")),
                                 (1100, "0.5+%d*q*q" % TAIL_LAG, "0.4+0.09*(0.5+%d*q*q)" % TAIL_LAG, gold)):
        init = ("q=random(); w=%s; a=random()*2*PI; r=w*random(); "
                "x,y,z,cr,cg,cb,alpha=r*cos(a)/1000,(%s)/1000,r*sin(a)/1000,%s,0" % (width, lag, col(c)))
        speed = ("l=dy*1000; s=t-l; h=%d*(1-(1-min(max(s/%d,0),1))^2); "
                 "vx,vy,vz=dx*1000+1.5*sin(s*0.31)+0.7*sin(s*0.83+2)-x, h-0.006*l*l+dy-y, "
                 "dz*1000+1.5*cos(s*0.31)+0.7*cos(s*0.83+2)-z; "
                 "alpha=(s>0)*(s<%d)*(1-l/%d)*(0.5+0.5*random())" % (TOP, RISE, RISE, TAIL_LAG + 2))
        out.append(cmd(at, count, init, RISE + TAIL_LAG + 4, speed))
    wait = "a=max(t-%d,0); " % RISE
    out.append(cmd(top, 300, "q=0.2+0.8*random(); h=1-2*random(); s=sqrt(1-h*h); g=random()*2*PI; "
                             "x,y,z,cr,cg,cb,alpha=q*s*cos(g)*0.01,q*h*0.01,q*s*sin(g)*0.01,1,0.96,0.88,0", RISE + 10,
                   wait + "e=900*(1-exp(0-a/2)); vx,vy,vz=dx+dx*e-x, dy+dy*e-y, dz+dz*e-z; "
                          "alpha=(t>=%d)*max(1-a/8,0)" % RISE))
    out.append(cmd(top, 260, "v=random(); w=0.3+1.2*v; x,y,z,cr,cg,cb,alpha=10.5*v*v+w*(random()-0.5),0-32*v,w*(random()-0.5),%s,0" % col(gold),
                   RISE + 70, wait + "v=min(max(0-dy/32,0),1); vx,vy,vz=dx-x, dy-0.0008*a*a-y, dz-z; "
                                     "alpha=(t>=%d)*min(max((60-30*v-a)/14,0),1)*(0.5+0.5*random())" % RISE))
    # 每颗星一条命令: 出生偏移 (0.5+0.02*k, 0, 0) 记录粒子序号 k
    for st in stars():
        init = "k=t; x,y,z,cr,cg,cb,alpha=0.5+0.02*k,0,0,1,1,1,0"
        speed = (wait + "k=floor((ddis-0.5)/0.02+0.5); " +
                 "".join("%s=%s; " % kv for kv in model(st, "k", "a", cols)) +
                 "vx,vy,vz=px-x, py-y, pz-z; alpha=(t>=%d)*al" % RISE)
        out.append(cmd(top, st["n"], init, RISE + last(st), speed))
    return out
