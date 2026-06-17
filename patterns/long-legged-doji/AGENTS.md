# patterns/long-legged-doji/
> L2 | 父级: ../../AGENTS.md

长腿十字线 (Long-legged Doji, 黄包车夫线) 形态第一+二层验证产物。源自 raw/extracts/chunk-00014-第八章.txt。
十字线家族的"双长影"变体: 实体退化为横线 + 上下影皆长, 市场剧烈震荡后收回原点、"失去方向感"。
与同家族分野: standard(至少一侧未达长腿门槛的兜底十字) / gravestone(仅上影) / dragonfly(仅下影) / long-legged(双影皆极长)。

成员清单
construction.md: 构造要件 (无实体十字/长上影/长下影/趋势前提/颜色无关) + 逐字原文引用; 文学化阈值标注 [补定义]
signal.md: 买卖意见六要素 (北方偏空中性化/南方反转弱/箱体无意义/止损失效/操作) + 逐字原文引用 + 固定免责声明
rule.py: 第二层判别式 detect(bars, trend=None); 单根 OHLC, body_r<DOJI_BODY_R 且 上下影皆 >LONG_SHADOW_R; 几何中性 trend 仅作上下文; 引 ../candle + ../thresholds, 零魔数
tests/test_synthetic.py: 合成正(5)/负(9)+边界(3)例 + __main__ 打印 POS/NEG 全绿判定
verify-report.md: 第二层验证报告; 合成 POS5/5 NEG12/12 + 真实抽样命中(600519=103, 000001=100, ~5%) + 标准/长腿互斥归因; GATED 不自评 verified

法则: 主张必有引用支撑·阈值标补定义·来源 chunk 注明·非投资建议·几何引共享库零魔数

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
