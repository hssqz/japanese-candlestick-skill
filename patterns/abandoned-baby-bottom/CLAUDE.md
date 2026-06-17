# patterns/abandoned-baby-bottom/
> L2 | 父级: ../AGENTS.md

弃婴底部 (Abandoned Baby Bottom) 形态 — 底部反转, 连续 3 根 K 线。源章节: 第五章 星线 (chunk-00010)。
abandoned-baby-top (弃婴顶) 的看涨镜像兄弟; 是 doji-morning-star 的极端特例 (实体跳空收紧为全幅孤立跳空)。

成员清单
construction.md: 第一层产物, 构造要件 (长阴/十字孤岛/上跳白 + 趋势前提/全幅跳空/变体) + 逐字原文引用
signal.md: 第一层产物, 买卖意见 (方向/类型/确认/止损失效/操作) + 逐字原文引用
rule.py: 第二层产物, detect(bars, trend) 判别式; 下降趋势 + a 长阴(LONG_BODY_R) + b 十字(DOJI_BODY_R) 全幅孤岛下跳(b.h<a.l 且 b.h<c.l) + c 白实体上跳(c.o>b.h); import ../candle + ../thresholds
tests/test_synthetic.py: 第二层产物, 合成正/负/边界例 (POS 4 / NEG+BOUND 13), __main__ 打印 "POS x/x NEG y/y"
verify-report.md: 第二层产物, 合成测试输出 (4/4, 13/13) + 真实抽样 (600519/000001/000002 各 0 命中, 5820 窗口) + 极罕见合理性归因

数据来源: raw/extracts/chunk-00010-第五章.txt (canonical_chapter: 第五章 星线)
法则: 几何用 ../candle·阈值用 ../thresholds·方向语义吃 trend='down'·全幅孤岛是与启明星的分水岭·GATED 不自评 verified

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
