# dragonfly-doji/
> L2 | 父级: ../AGENTS.md

蜻蜓十字线模块。十字线家族的长下影具体子型, 允许真实日线微上影, 上涨背景拒绝。

成员清单
construction.md: 原书构造语义; 开收近最高、长下影、下跌后看涨, 与锤子线同源
signal.md: 买卖操作意见; 底部/下跌后出现偏多, 须结合后续确认
rule.py: OHLC 判别式; 使用 DOJI_BODY_R/DOJI_VARIANT_TINY_R/LONG_SHADOW_R, flat/down/None 可归类, up 拒绝
tests/: 合成正反例; 覆盖完美蜻蜓、微实体、微上影、镜像墓碑、标准十字、长腿十字和边界
verify-report.md: 第二层验证报告; 记录合成 POS6/6 NEG13/13、旧真实抽样与十字家族互斥边界

法则: 几何先归类·上涨背景拒绝·标准十字让位具体子型

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
