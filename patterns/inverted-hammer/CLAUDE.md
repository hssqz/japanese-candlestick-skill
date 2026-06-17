# patterns/inverted-hammer/
> L2 | 父级: ../../CLAUDE.md

倒锤子线 (Inverted Hammer) 形态第一+二层验证产物。源自 raw/extracts/chunk-00010-第五章.txt。
几何与流星线完全相同, 唯一区别在趋势前提 (倒锤=下跌后看涨底部反转; 流星=上涨后看跌顶部反转)。

成员清单
construction.md: 构造要件 (小实体居价格区间下端/长上影/下影近无/趋势前提 down/颜色无关) + 逐字原文引用; 文学化阈值标注 [补定义]
signal.md: 买卖意见六要素 (方向/信号类型/强度/确认/止损失效位/操作) + 逐字原文引用 + 固定免责声明
rule.py: 第二层判别式 detect(bars, trend=None); 单根 OHLC, 趋势 down + 小实体(<0.34) + 长上影(>=2倍) + 下影近无; 与 hammer 互为上下镜像; 引 ../candle + ../thresholds, 零魔数
tests/test_synthetic.py: 合成正(5)/负+边界(12)例 + __main__ 打印 POS/NEG 全绿判定
verify-report.md: 第二层验证报告; 合成 POS5/5 NEG12/12 + 真实抽样命中(600519=21, 000001=12) + 几何核验 + 趋势过滤交叉验证 + 归因

法则: 主张必有引用支撑·阈值标补定义·来源 chunk 注明·非投资建议·几何引共享库零魔数

[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
