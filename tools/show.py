"""大会时间轴。每条: (第几秒, 样式, x, z, 配色, 缩放)"""
C = None
CUES = [
  # 第一幕 开幕: 虎尾 + 单发菊
  (0, "toranoo", -24, 0, C, 1), (0, "toranoo", 24, 0, C, 1),
  (3, "kiku", 0, 0, C, 1), (6, "kiku", -22, -4, ["50a0ff", "ffffff"], .9), (7.5, "kiku", 22, -4, ["50ff8c", "ff66cc"], .9),
  # 第二幕 牡丹对打
  (11, "botan", -20, 0, C, 1), (12, "botan", 20, 0, ["ffd040", "50ff8c"], 1),
  (13.5, "botan", -8, -6, ["ff5050", "ffffff"], .9), (14.5, "botan", 8, -6, ["b07bff", "55c8ff"], .9),
  (16, "botan", 0, 0, ["ffffff", "ffd040"], 1.2),
  # 第三幕 型物
  (20, "kokoro", -18, 0, C, 1), (21.5, "kokoro", 18, 0, C, 1),
  (25, "dosei", -22, 0, C, 1), (26, "dosei", 22, 0, ["40e0d0", "ff9040"], 1),
  (30, "hoshi", 0, 0, C, 1.2),
  # 第四幕 千轮与瀑布
  (34, "senrin", -12, 0, C, 1), (36, "senrin", 12, 0, C, 1),
  (39, "niagara", 0, 8, C, 1), (41, "kamuro", -20, -10, C, .9), (43, "kamuro", 20, -10, C, .9),
  # 终幕 大合射
  (48, "toranoo", -30, 4, ["ff6060"], 1), (48, "toranoo", 0, 4, C, 1), (48, "toranoo", 30, 4, ["60d0ff"], 1),
  (49, "kiku", -30, -6, C, 1), (49.5, "botan", 30, -6, C, 1), (50, "senrin", 0, -8, C, 1),
  (51, "kamuro", -26, -10, C, 1), (51.5, "kamuro", 26, -10, C, 1),
  (52.5, "kiku", -14, 0, ["b07bff", "55c8ff"], 1), (53, "kiku", 14, 0, ["50ff8c", "ffd040"], 1),
  (55, "seiju", 0, 0, C, 1.4), (56, "kamuro", -34, -8, C, 1.1), (56, "kamuro", 34, -8, C, 1.1),
  (57, "hoshi", -26, 0, C, .8), (57, "hoshi", 26, 0, C, .8),
]
LOOP_TICKS = 65 * 20

def build(ns, styles, write):
    lines = ["# 大会时间轴 (由 tools/show.py 生成)"]
    for i, (sec, key, x, z, colors, scale) in enumerate(CUES):
        m = styles[key]
        lines.append("# %ss %s" % (sec, m.NAME))
        lines += m.shell("xh:s%02d" % i, (x, 0, z), int(sec * 20), colors or m.COLORS, scale)
    write("show/cues", lines)
    write("show/loop", [
        "execute at @e[type=minecraft:marker,tag=xh_center,limit=1] run function %s:show/cues" % ns,
        "schedule function %s:show/loop %dt replace" % (ns, LOOP_TICKS)])
    write("show/start", [
        "function %s:stop" % ns,
        "summon minecraft:marker ~ ~ ~ {Tags:[\"xh_center\"]}",
        "function %s:show/loop" % ns])
