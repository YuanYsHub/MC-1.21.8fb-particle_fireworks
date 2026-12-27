# 烟花大会 (hanabi_demo_1.12.6)

环境: Minecraft 1.21.8 + Fabric Loader + Fabric API + [ParticleDrawing](https://github.com/NekoWs/ParticleDrawing) (1.21.8 Fabric 版)

## 安装
把本仓库 clone 到 `存档/datapacks/particle_fireworks`，游戏里执行 `/reload`。更新时 `git pull` 后再 `/reload`。

## 观看
站在会场中心执行 `/function hanabi_demo_1.12.6:show/start`，然后向南 (+Z) 走约 70 格，面朝北观看。
每场约 62 秒，65 秒一轮循环。停止: `/function hanabi_demo_1.12.6:stop`

## 样式 (单放: `/function hanabi_demo_1.12.6:hanabi/<名字>`)
| 名字 | 称呼 | 效果 |
| --- | --- | --- |
| kiku | 菊 | 带拖尾大球，红变金，内层小芯 |
| botan | 牡丹 | 无拖尾双层亮球 |
| kamuro | 冠 | 金色长尾垂柳 |
| dosei | 土星 | 球心 + 倾斜光环 |
| kokoro | 心 | 双层爱心 |
| hoshi | 星 | 双层五角星 |
| senrin | 千轮 | 16 朵彩色小花 |
| toranoo | 虎尾 | 地面扇形喷花 |
| niagara | ナイアガラ | 64 格宽光瀑 |
| seiju | 圣树 | 空中立体圣诞树 |

型物 (心、星、土星) 正面朝 +Z。

## 修改
版本号 `1.x.c`：x 是第几个项目条目（每个烟花样式一个，大会编排是 11），c 是该条目的修改次数，新条目从 1 开始；完成前带 `demo`。

样式在 `tools/styles/`，时间轴在 `tools/show.py`。改完把 `tools/build.py` 里的 `VERSION` 按上面的规则更新，运行 `python3 tools/build.py`。
`data/` 是生成结果，不要手改。版本号写在命名空间里，命令随版本变化。

## 1.12.6 昇龍升尾 金色椰子蕊 紫菊先紅點滅

命名顺序参照 [fireworksvision](https://fireworksvision.com/shell-name/): 升空 → 蕊 → 玉型 → 颜色变化 → 消失效果。两个模组各一份:

- ParticleDrawing: `/function hanabi_demo_1.12.6:hanabi/shoryu_yashi`
- AnotherColorBlock: `/function hanabi_acb_demo_1.12.6:hanabi/shoryu_yashi` (停止: `/function hanabi_acb_demo_1.12.6:stop`)

按实拍参考视频的生成规则:

| 时间 (约) | 表现 |
|---|---|
| 0–2.8 秒 | 亮白弹头笔直快速升空，拖出亮金色光柱，最后剩淡蓝烟线 |
| 爆开后 0–3 秒 | 40 根笔直长拖尾 (紫星尖)，内层 8 枝金色椰子蕊 |
| 约 3–4 秒 | 星尖变红，闪烁后熄灭 |
| 约 4–6 秒 | 黄绿色火星原地稀疏闪烁、微微下坠、熄灭 |

拖尾火星生成后不跟随星体: 带一点残余初速度，被空气阻力刹住，再缓慢下落。

开花直径约 100 格，爆高 150 格。观看距离建议 50–100 格，例如在前方 80 格燃放:
`/execute positioned ~ ~ ~80 run function hanabi_demo_1.12.6:hanabi/shoryu_yashi`

函数里的 `/pdraw` 报错不会显示在聊天栏。没有反应时查看 `logs/latest.log` 里带 `[PD-command]` 的行。

只装了其中一个模组时，另一套函数不会加载 (日志里会有报错)。
在电脑上模拟 AnotherColorBlock 版: `python3 tools/sim/preview.py <模组源码> <guava 和 asm 的 jar 目录> <函数文件> out.png 20,42,70`
