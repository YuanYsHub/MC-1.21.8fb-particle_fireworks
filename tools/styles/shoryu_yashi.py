"""昇龍升尾 金色椰子蕊 紫菊先紅點滅 (命名顺序参照 fireworksvision.com/shell-name)
爆高 150 格, 开花直径 65 格。shell() 用 /pdraw, acb() 用 /particleex, 共用下面的参数和几何。"""
import math
from lib import *

ID, NAME = "shoryu_yashi", "昇龙 金椰芯 紫先红点灭"
TOP, RISE = 150, 80                       # 爆点高度(格), 升空用时(刻, 4 秒)
COLORS = ["a050ff", "ff2a3a", "ffc23c"]   # 紫, 先红, 金
R_OUT, LIFE, BLINK = 32.5, 90, 58         # 外层半径, 爆后寿命, 点灭开始(刻)
STARS, TAU_E, G = 180, 11, 0.0015         # 外层星数, 空气阻力时间常数, 下坠系数
TAIL_LAG = 30                             # 龙尾最长落后刻数

def sphere(i, n_):
    y = 1 - 2 * (i + 0.5) / n_
    h, a = math.sqrt(1 - y * y), i * 2.39996
    return h * math.cos(a), y, h * math.sin(a)

# ---------------- 椰子蕊: 树干 + 6 片下垂的羽状叶 ----------------
K, L, SPINE, STATIONS = 1.3, 15, 80, 20
FRONDS = [(sx * hx, lift, sz) for sx in (-1, 1) for hx, lift, sz in   # (水平伸展, 上扬, 前后)
          ((1.0, 3, 0.1), (0.92, 18, -0.1), (0.62, 27, 0.1))]
PER_FROND = SPINE + STATIONS * 8          # 叶轴 + 每节左右各 4 点的小叶
TRUNK, TRUNK_H = 240, 17

def frond_vars(k, hx, lift, sz):
    """第 k 个点的坐标 (px,py,pz) 和沿叶轴位置 u; 两个模组的表达式通用"""
    return [("sp", "min(max(%d-%s,0),1)" % (SPINE, k)), ("m", "max(%s-%d,0)" % (k, SPINE)),
            ("i", "floor(m/8)"), ("j", "m-8*i"), ("side", "1-2*floor(j/4)"), ("f", "(1-sp)*(j-4*floor(j/4)+1)/4"),
            ("u", "sp*(%s/%d)+(1-sp)*(0.12+0.84*i/%d)" % (k, SPINE - 1, STATIONS - 1)),
            ("tx", "%.3f" % (L * hx)), ("ty", "%d-44*u" % lift), ("len", "sqrt(tx*tx+ty*ty)"),
            ("w", "f*(0.4+2.3*sin(PI*min(u,1)))"),
            ("px", "%.2f*(%.3f*u+w*(0.55*tx-side*0.8*ty)/len)" % (K, L * hx)),
            ("py", "%.2f*(%d*u-22*u*u+w*(0.55*ty+side*0.8*tx)/len-1.6*f*f)" % (K, lift)),
            ("pz", "%.2f*(%.3f*u+side*f*0.5)" % (K, L * sz))]

def trunk_vars(k):
    return [("v", "%s/%d" % (k, TRUNK - 1)), ("g", "%s*2.39996" % k), ("r", "1.1-0.6*(1-v)"),
            ("px", "%.2f*1.8*v*v+r*cos(g)" % K), ("py", "0-%.2f*v" % (K * TRUNK_H)), ("pz", "r*sin(g)")]

# ---------------- ParticleDrawing ----------------
def shell(name, at, delay, colors=COLORS, scale=1.0):
    purple, red, gold = colors
    top = (at[0], at[1] + TOP, at[2])
    def y(t):
        q = "clamp((%s)/%d,0,1)" % (t, RISE)
        return "(%d*(1-(1-%s)*(1-%s)))" % (TOP, q, q)
    def swirl(s, f):
        return "1.6*%s(%s*0.32)" % (f, s)
    out = [emitter(name + ".h", at, 80, sphere_lets() + [("s", "particle.ageTicks")],
        "vec3(%s+0.9*dx, %s+0.9*dy, %s+0.9*dz)" % (swirl("s", "sin"), y("s"), swirl("s", "cos")),
        [], dot("fff2c0", 1.6), RISE, delay)]
    out.append(emitter(name + ".t", at, 900,
        [("q", hsh(1)), ("lag", "0.5+%d*q*q" % TAIL_LAG), ("w", "1.8*(1-lag/%d)" % (TAIL_LAG + 2)),
         ("a", "%s*TAU" % hsh(2)), ("rr", "w*sqrt(%s)" % hsh(3)), ("s", "particle.ageTicks-lag")],
        "vec3(%s+rr*cos(a), %s-0.004*lag*lag, %s+rr*sin(a))" % (swirl("s", "sin"), y("s"), swirl("s", "cos")),
        [("color.a", "clamp(s,0,1)*(1-lag/%d)" % (TAIL_LAG + 2))], dot(gold, 1.0), RISE + 6, delay))
    start = delay + RISE
    out.append(emitter(name + ".f", top, 160, sphere_lets() + [("e", expand(2)), ("k", "0.4+0.6*%s" % hsh(5))],
        "vec3(dx*7*k*e, dy*7*k*e, dz*7*k*e)", [("color.a", fade(0.1))], dot("fff6e0", 1.8), 10, start))
    out.append(emitter(name + ".tr", top, TRUNK, trunk_vars("sample.ordinal"), "vec3(px, py, pz)",
        [("color.a", "clamp((66-20*v-particle.ageTicks)/10,0,1)")], dot("b06c10", 0.9), 72, start))
    for i, fr in enumerate(FRONDS):
        out.append(emitter("%s.p%d" % (name, i), top, PER_FROND, frond_vars("sample.ordinal", *fr),
            "vec3(px, py-0.0012*particle.ageTicks*particle.ageTicks, pz)",
            [("color.a", "clamp(particle.ageTicks+1-24*u*u,0,1)*clamp((52+28*u-particle.ageTicks)/12,0,1)")],
            dot("e89010", 0.7), 82, start))
    on = "clamp(floor(sin((particle.ageTicks+%s*12)*1.3)+1),0,1)" % hsh(4)
    blink = "(1-clamp(particle.ageTicks-%d,0,1)*(1-%s))" % (BLINK, on)
    R = n(R_OUT)
    out.append(emitter(name + ".o", top, STARS, sphere_lets() + [("e", expand(TAU_E))],
        "vec3(dx*%s*e, dy*%s*e-%s, dz*%s*e)" % (R, R, fall(G), R),
        shift(purple, red, 0.45) + [("color.a", fade(0.8) + "*" + blink)],
        dot(purple, 2.0, " trail 14 trail_width 0 0.8"), LIFE, start))
    return out

# ---------------- AnotherColorBlock ----------------
# end_rod 粒子大小不能调, 远处很小, 所以外层每颗星用 3 粒叠成星头
def rgbf(h):
    return [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]

def cmd(at, count, init, age, speed):
    return ('particleex rgbaparameter minecraft:end_rod %s 0 0 0 0 %d "%s" 1 %d "%s" 1 xh_acb'
            % (rel(*at), count - 1, init, age, speed))

def acb(at=(0, 0, 0), colors=COLORS):
    purple, red, gold = [rgbf(c) for c in colors]
    top = (at[0], at[1] + TOP, at[2])
    col = lambda c: "%.3f,%.3f,%.3f" % tuple(c)
    out = []
    # 升龙: 出生偏移 dx,dz (千分之一格) 记横向位置, dy 记落后弹头的刻数
    for count, lag, width, c in ((100, "0", "0.9", rgbf("fff2c0")),
                                 (1100, "0.5+%d*q*q" % TAIL_LAG, "1.8*(1-(0.5+%d*q*q)/%d)" % (TAIL_LAG, TAIL_LAG + 2), gold)):
        init = ("q=random(); w=%s; a=random()*2*PI; r=w*sqrt(random()); "
                "x,y,z,cr,cg,cb,alpha=r*cos(a)/1000,(%s)/1000,r*sin(a)/1000,%s,0" % (width, lag, col(c)))
        speed = ("l=dy*1000; s=t-l; h=%d*(1-(1-min(max(s/%d,0),1))^2); "
                 "vx,vy,vz=dx*1000+1.6*sin(s*0.32)-x, h-0.004*l*l+dy-y, dz*1000+1.6*cos(s*0.32)-z; "
                 "alpha=(s>0)*(s<%d)*(1-l/%d)" % (TOP, RISE, RISE, TAIL_LAG + 2))
        out.append(cmd(at, count, init, RISE + TAIL_LAG + 4, speed))
    # 爆炸部分提前生成并隐藏, t=RISE 才出现
    age = RISE + LIFE + 6
    wait = "a=max(t-%d,0); " % RISE
    out.append(cmd(top, 300, "q=0.4+0.6*random(); h=1-2*random(); s=sqrt(1-h*h); g=t*2.39996; "
                             "x,y,z,cr,cg,cb,alpha=q*s*cos(g)*0.01,q*h*0.01,q*s*sin(g)*0.01,1,0.96,0.88,0", RISE + 10,
                   wait + "e=700*(1-exp(0-a/2)); vx,vy,vz=dx+dx*e-x, dy+dy*e-y, dz+dz*e-z; alpha=(t>=%d)*max(1-a/9,0)" % RISE))
    g = "0.816,0.541,0.125"
    out.append(cmd(top, TRUNK, "k=t; " + "".join("%s=%s; " % v for v in trunk_vars("k")) +
                   "x,y,z,cr,cg,cb,alpha=px,py,pz,%s,0" % g, age,
                   wait + "v=min(max(0-dy/%.2f,0),1); vx,vy,vz=dx-x, dy-y, dz-z; alpha=(t>=%d)*min(max((66-20*v-a)/10,0),1)"
                   % (K * TRUNK_H, RISE)))
    for hx, lift, sz in FRONDS:
        init = ("k=t; " + "".join("%s=%s; " % v for v in frond_vars("k", hx, lift, sz)) +
                "x,y,z,cr,cg,cb,alpha=px,py,pz,%s,0" % col(gold))
        speed = (wait + "u=min(abs(dx/%.3f),1); vx,vy,vz=dx-x, dy-0.0012*a*a-y, dz-z; "
                 "alpha=(t>=%d)*(a+1>24*u*u)*min(max((52+28*u-a)/12,0),1)" % (K * L * hx, RISE))
        out.append(cmd(top, PER_FROND, init, age, speed))
    # 外层紫菊: 出生偏移长度记拖尾序号 k (0..2 星头, 3..12 拖尾), 方向记飞行方向
    for i in range(STARS):
        d = sphere(i, STARS)
        init = ("k=t; l=0.5+0.02*k; x,y,z,cr,cg,cb,alpha=l*(%.4f),l*(%.4f),l*(%.4f),%s,0" % (d[0], d[1], d[2], col(purple)))
        speed = ("k=floor((ddis-0.5)/0.02+0.5); n=max(k-2,0); a=max(t-%d-n*1.5,0); e=%.2f*(1-exp(0-a/%d))/ddis; "
                 "c=(k<3)*(k-1)*0.22; vx,vy,vz=dx+dx*e+c-x, dy+dy*e-%s*a*a+c-y, dz+dz*e-z; "
                 % (RISE, R_OUT, TAU_E, G) +
                 "p=min(max((a/%d-0.45)*6,0),1); cr,cg,cb=%.3f+(%.3f)*p,%.3f+(%.3f)*p,%.3f+(%.3f)*p; "
                 % (LIFE, purple[0], red[0] - purple[0], purple[1], red[1] - purple[1], purple[2], red[2] - purple[2]) +
                 "f=min(max((%d-a)/18,0),1); b=1-(a>%d)*(floor((t+floor((ds1+4)*19))/3)%%2); alpha=(a>0)*f*b*(1-n/12)"
                 % (LIFE, BLINK))
        out.append(cmd(top, 13, init, age, speed))
    return out
