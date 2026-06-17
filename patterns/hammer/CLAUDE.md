# patterns/hammer/
> L2 | 父级: ../../AGENTS.md

锤子线 (Hammer) 形态第一+二层验证产物。源自 raw/extracts/chunk-00009-第四章.txt。

成员清单
construction.md: 构造要件 (实体大小/影线/相对位置/趋势前提/颜色/别名英文名) + 逐字原文引用; 文学化阈值标注 [补定义]
signal.md: 买卖意见六要素 (方向/信号类型/强度/确认/止损失效位/操作) + 逐字原文引用 + 固定免责声明
rule.py: 第二层判别式 detect(bars, trend=None); 单根 OHLC, 趋势 down + 小实体 + 长下影(>=2倍) + 上影近无; 引 ../candle + ../thresholds, 零魔数
tests/test_synthetic.py: 合成正(5)/负+边界(12)例 + __main__ 打印 POS/NEG 全绿判定
verify-report.md: 第二层验证报告; 合成 POS5/5 NEG12/12 + 真实抽样命中(600519=4, 000001=12) + 几何核验 + 归因

法则: 主张必有引用支撑·阈值标补定义·来源 chunk 注明·非投资建议·几何引共享库零魔数

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
