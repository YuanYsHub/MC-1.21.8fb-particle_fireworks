"""昇龍升尾 金色椰子蕊 紫菊先紅點滅 (命名顺序参照 fireworksvision.com/shell-name)
两个版本共用同一组参数: shell() 用 /pdraw (ParticleDrawing), acb() 用 /particleex (AnotherColorBlock)"""
import math
from lib import *

ID, NAME, TOP, RISE = "shoryu_yashi", "昇龙 金椰芯 紫先红点灭", 40, 32
COLORS = ["a050ff", "ff2a3a", "ffc23c"]          # 紫, 先红, 金
R_OUT, R_IN, LIFE, BLINK = 16, 11, 60, 34          # 外层半径, 芯半径, 爆后寿命, 点灭开始(刻)
ARMS, STARS = 12, 130

def sphere(i, n_):
    y = 1 - 2 * (i + 0.5) / n_
    h, a = math.sqrt(1 - y * y), i * 2.39996
    return h * math.cos(a), y, h * math.sin(a)

# ---------------- ParticleDrawing ----------------
def shell(name, at, delay, colors=COLORS, scale=1.0):
    purple, red, gold = colors
    top = (at[0], at[1] + TOP, at[2])
    def y(t):
        q = "clamp((%s)/%d,0,1)" % (t, RISE)
        return "(%d*(1-(1-%s)*(1-%s)))" % (TOP, q, q)
    out = [emitter(name + ".h", at, 30,
        [("a", "sample.ordinal*2.39996"), ("v", "1-2*(sample.ordinal+0.5)/sample.count")],
        "vec3(0.6*sin(particle.ageTicks*0.6)+0.4*sqrt(1-v*v)*cos(a), %s+0.4*v, 0.6*cos(particle.ageTicks*0.6)+0.4*sqrt(1-v*v)*sin(a))" % y("particle.ageTicks"),
        [], dot("fff2c0", 0.7), RISE, delay)]
    out.append(emitter(name + ".t", at, 260,
        [("q", hsh(1)), ("lag", "0.5+13*q*q"), ("w", "0.7*(1-lag/15)"), ("a", "%s*TAU" % hsh(2)),
         ("r", "w*sqrt(%s)" % hsh(3)), ("s", "particle.ageTicks-lag")],
        "vec3(0.6*sin(s*0.6)+r*cos(a), %s, 0.6*cos(s*0.6)+r*sin(a))" % y("s"),
        [("color.a", "clamp(s,0,1)*(1-lag/15)")], dot(gold, 0.42), RISE, delay))
    start = delay + RISE
    for i in range(ARMS):                                      # 金椰子蕊: 12 根粗光尾
        d = sphere(i, ARMS)
        out.append(emitter("%s.y%d" % (name, i), top, 3, [("e", expand(9))],
            "vec3(%.4f*e+0.2*sin(sample.ordinal*2.1), %.4f*e-%s+0.2*cos(sample.ordinal*2.1), %.4f*e)"
            % (d[0] * R_IN * scale, d[1] * R_IN * scale, fall(0.0022), d[2] * R_IN * scale),
            [("color.a", fade(0.6))], dot(gold, 1.1, " trail 18 trail_width 0 1"), LIFE - 10, start))
    on = "clamp(floor(sin((particle.ageTicks+%s*12)*1.6)+1),0,1)" % hsh(4)
    blink = "(1-clamp(particle.ageTicks-%d,0,1)*(1-%s))" % (BLINK, on)
    R = n(R_OUT * scale)
    out.append(emitter(name + ".o", top, STARS, sphere_lets() + [("e", expand(9))],
        "vec3(dx*%s*e, dy*%s*e-%s, dz*%s*e)" % (R, R, fall(0.0022), R),
        shift(purple, red, 0.4) + [("color.a", fade(0.8) + "*" + blink)],
        dot(purple, 0.8, " trail 6 trail_width 0 0.8"), LIFE, start))
    return out

# ---------------- AnotherColorBlock ----------------
def rgbf(h):
    return [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]

def cmd(at, count, init, age, speed):
    return ('particleex rgbaparameter minecraft:end_rod %s 0 0 0 0 %d "%s" 1 %d "%s" 1 xh_acb'
            % (rel(*at), count - 1, init, age, speed))

def acb(at=(0, 0, 0), colors=COLORS):
    purple, red, gold = [rgbf(c) for c in colors]
    top = (at[0], at[1] + TOP, at[2])
    col = lambda c: "%.3f,%.3f,%.3f" % tuple(c)
    rise_h = lambda s: "%d*(1-(1-min(max(%s/%d,0),1))^2)" % (TOP, s, RISE)
    out = []
    # 升龙: 出生偏移 dx,dz (千分之一格) 记录横向位置, dy 记录落后弹头的刻数
    for count, lag, width, c in ((30, "0", "0.4", rgbf("fff2c0")), (260, "0.5+13*q*q", "0.7*(1-(0.5+13*q*q)/15)", gold)):
        init = ("q=random(); w=%s; a=random()*2*PI; r=w*sqrt(random()); "
                "x,y,z,cr,cg,cb,alpha=r*cos(a)/1000,(%s)/1000,r*sin(a)/1000,%s,0" % (width, lag, col(c)))
        speed = ("s=t-dy*1000; h=%s; "
                 "vx,vy,vz=dx*1000+0.6*sin(s*0.6)-x, h+dy-y, dz*1000+0.6*cos(s*0.6)-z; "
                 "alpha=(s>0)*(s<%d)*(1-dy*1000/15)" % (rise_h("s"), RISE))
        out.append(cmd(at, count, init, RISE + 16, speed))
    # 爆炸部分: 全部提前生成并隐藏 (alpha=0), 到 t=RISE 才展开。
    # 出生偏移长度 0.5+0.02*k 记录粒子在拖尾里的序号 k, 方向记录飞行方向。
    age = RISE + LIFE + 12
    def burst(dirs, segs, lag, radius, jitter, c0, c1, fade0, blink):
        count = len(dirs) * segs
        table = []
        for i, d in enumerate(dirs):
            init = ("k=t; l=0.5+0.02*k; x,y,z,cr,cg,cb,alpha=l*(%.4f),l*(%.4f),l*(%.4f),%s,0"
                    % (d[0], d[1], d[2], col(c0)))
            speed = ("k=floor((ddis-0.5)/0.02+0.5); j=k%%%d; m=floor(k/%d); a=max(t-%d-j*%s,0); "
                     "e=1-exp(0-a/9); g=%d*e/ddis; "
                     "vx,vy,vz=dx+dx*g+%s*sin(m*2.1)-x, dy+dy*g-0.0022*a*a+%s*cos(m*2.1)-y, dz+dz*g-z; "
                     % (segs // (3 if jitter else 1), segs // (3 if jitter else 1), RISE, lag, radius, jitter or 0, jitter or 0))
            if c1:
                speed += "p=min(max((a/%d-0.4)*6,0),1); cr,cg,cb=%.3f+(%.3f)*p,%.3f+(%.3f)*p,%.3f+(%.3f)*p; " % (
                    LIFE, c0[0], c1[0] - c0[0], c0[1], c1[1] - c0[1], c0[2], c1[2] - c0[2])
            speed += "f=min(max((%d-a)/%d,0),1); b=1" % (LIFE, int(LIFE * (1 - fade0)))
            if blink:
                speed += "-(a>%d)*(floor((t+floor((ds1+4)*19))/3)%%2)" % BLINK
            speed += "; alpha=(a>0)*f*b*(1-j/%d)" % (segs // (3 if jitter else 1) + 2)
            out.append(cmd(top, segs, init, age, speed))
    burst([sphere(i, ARMS) for i in range(ARMS)], 48, "1.2", R_IN, "0.25", gold, None, 0.6, False)
    burst([sphere(i, STARS) for i in range(STARS)], 5, "1.4", R_OUT, "", purple, red, 0.8, True)
    return out
