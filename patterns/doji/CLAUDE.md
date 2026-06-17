# patterns/doji/
> L2 | 父级: ../AGENTS.md

标准十字线 (Doji) 形态第一+二层验证产物。源自 raw/extracts/chunk-00014-第八章.txt。

成员清单
construction.md: 构造要件 (实体退化为横线/双影存在但非双长影/趋势前提/北方南方/别名) + 逐字原文引用; 文学化阈值标注 [补定义]
signal.md: 买卖意见六要素 (方向中性偏空/反转/揭顶强于揭底/需后续确认/阻挡水平止损/操作) + 逐字原文引用 + 固定免责声明
rule.py: 第二层判别式 detect(bars, trend=None); 单根 OHLC, 小实体(body_r<DOJI_BODY_R) + 上下影皆存在(>=TINY_SHADOW_R) + 排除双影皆长; 几何中性不吃 trend; 引 ../candle + ../thresholds, 零魔数
tests/test_synthetic.py: 合成正(5)/负(10)+边界(5)例 + __main__ 打印 POS/NEG 全绿判定
verify-report.md: 第二层验证报告; 合成 POS5/5 NEG14/14 + 真实抽样(600519=81/1942≈4.2%, 000001=76/1942≈3.9%) + 几何核验 + 标准/长腿互斥归因

法则: 主张必有引用支撑·阈值标补定义·来源 chunk 注明·非投资建议·几何引共享库零魔数

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
