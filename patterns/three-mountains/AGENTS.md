# patterns/three-mountains/
> L2 | 父级: ../../AGENTS.md

三山顶 (Three Mountains Top) 形态 — 长周期"图形相"顶部反转 (长期上升后三个近似等高摆动高点 + 末峰回落确认), 对应西方三重顶。源章节: 第六章 其他反转形态 (chunk-00012)。
图形相: 用 ../formations 峰谷底座 (swing_highs), 非 ../candle 固定 N 根窗口。

成员清单
construction.md: 第一层产物, 构造要件 (趋势前提/峰数/峰高关系/峰间回撤/末峰确认) + 变体三尊顶 + 逐字原文引用 + [补定义] 标注
signal.md: 第一层产物, 买卖意见 (方向/类型/确认/止损失效/操作建议) + 原文引用
rule.py: 第二层产物, detect(bars, trend=None) 长窗口判别式; 恰3个 swing_highs(k) + 三峰 near 等高且处窗口高价区 + 峰间真山谷 + 前置上涨 + 末端回落; import ../formations + ../candle + ../thresholds (TM_*)
tests/test_synthetic.py: 第二层产物, 序列级合成正/负/边界 (POS 4 / NEG+BOUND 11), __main__ 打印 "POS x/x NEG y/y" + "ALL GREEN", 全绿 exit 0
verify-report.md: 第二层产物, 合成全绿 + Baostock 前复权真实抽样 (5股/2020-2024/43命中) + 滑窗聚簇/swing 敏感性/lower-high 假阳归因 + 启发式局限诚实标注

数据来源: raw/extracts/chunk-00012-第六章.txt (canonical_chapter: 第六章 其他反转形态)
法则: 峰谷用 ../formations·阈值用 ../thresholds (TM_*)·图形相非固定窗口·GATED 不自评 verified

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
