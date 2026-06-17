# gravestone-doji/
> L2 | 父级: ../AGENTS.md

墓碑十字线模块。十字线家族的长上影具体子型, 允许真实日线微下影, 下跌背景拒绝。

成员清单
construction.md: 原书构造语义; 开收近最低、长上影、上涨后看跌, 与流星线同源
signal.md: 买卖操作意见; 顶部/上涨后出现偏空, 须结合后续确认
rule.py: OHLC 判别式; 使用 DOJI_BODY_R/DOJI_VARIANT_TINY_R/LONG_SHADOW_R, flat/up/None 可归类, down 拒绝
tests/: 合成正反例; 覆盖完美墓碑、微实体、微下影、镜像蜻蜓、标准十字、长腿十字和边界
verify-report.md: 第二层验证报告; 记录合成 POS6/6 NEG13/13、旧真实抽样与十字家族互斥边界

法则: 几何先归类·下跌背景拒绝·标准十字让位具体子型

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
