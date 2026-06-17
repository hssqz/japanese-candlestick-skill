# inverse-three-buddha/
> L2 | 父级: ../AGENTS.md

头肩底形态模块。长周期图形相, 以 swing_lows 三谷结构 + 前置下降 + 颈线突破表达原书"倒三尊底部形态"。

成员清单
construction.md: 原书构造语义; 三谷中谷最低、下降行情中三度试底、向上突破最高水平才确认
signal.md: 买卖操作意见; 头肩底确认后偏多, 原阻挡区转支撑区
rule.py: OHLC 判别式; 使用 formations.swing_lows/near 与 thresholds.ITB_* 判断三谷、肩部、整窗底部锚点、前置下降、颈线突破
tests/: 合成正反例; 覆盖标准头肩底、边界突破、谷数错误、不等肩、无前置下降、左侧更低点、右肩抬升等
verify-report.md: 第二层验证报告; 记录合成 POS4/4 NEG10/10、真实抽样、局限与标注驱动误报修正

法则: 底部反转必须先有下跌·头必须锚定整窗底部·三谷只是骨架·颈线突破才完成

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
