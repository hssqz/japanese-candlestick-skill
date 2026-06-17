# patterns/
> L2 | 父级: ../AGENTS.md

形态规则库 = 双层验证的产物与真相源。几何共享、阈值集中、每形态一目录。
状态机: pending → l1-passed → review-pending(GATED) / verified → failed。进度 = verified 50/50 (high-wave 列 wontfix, 不计)。

成员清单
candle.py: 单根 K 线原语 candle() + 趋势上下文 trend_before(); 全形态共享的几何真相源 (实现方案 §2/§3)
thresholds.py: 全部可调阈值常量; 第二层验证只在此调参, 禁止散落进 rule.py (实现方案 §7)
patterns.index.json: 51 条形态的队列+进度表 (50 verified + high-wave wontfix); 每条 {cn,en,chunk,chapter,chapter_ord,intra_ord,track?,status,signal_status,blocked_at,metrics}; loop 的唯一状态源 (loop设计方案 §3)
formations.py: 长周期图形几何原语 swing_highs()/swing_lows()/arc_curvature(); 8 个 formation-track 图形 (三山/三尊/三川/头肩底/圆形顶/平底锅/顶部/底部 V 形反转) 共享 (实现方案 §3)
<slug>/: 每形态一目录, 产物见下

每个 <slug>/ 的产物 (loop 七步逐一落盘, INV-3 先产物后状态)
  construction.md: 第一层产物, 构造描述 + extracts 原文引用 (实现方案 §4)
  signal.md: 第一层产物, 买卖操作意见(方向/类型/确认/止损失效/建议) + 原文引用 (prd §5.3)
  rule.py: 第二层产物, OHLC 判别式, import ../candle + ../thresholds
  tests/: 合成正反例 + Baostock 前复权真实抽样
  verify-report.md: 验证报告 (漏报/误报 + signal 保真核对)

法则: 几何唯一·阈值集中·一形态一目录·状态即队列

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
