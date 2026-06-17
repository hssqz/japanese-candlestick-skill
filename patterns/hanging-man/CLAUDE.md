# patterns/hanging-man/
> L2 | 父级: ../../CLAUDE.md

上吊线 (Hanging Man) 形态第一+二层验证产物。源自 raw/extracts/chunk-00009-第四章.txt。
与锤子线 (hammer) 几何全等, 唯一分野: 趋势前提 up (看跌反转) vs down (看涨反转)。

成员清单
construction.md: 构造要件 (实体大小/影线/相对位置/趋势前提/颜色/别名英文名) + 逐字原文引用; 阈值未量化处标 [补定义]
signal.md: 买卖意见六要素 (方向/信号类型/强度/确认/止损失效位/操作) + 逐字原文引用 + 固定免责声明
rule.py: 第二层判别式 detect(bars, trend=None); 单根 OHLC, 趋势 up + 小实体 + 长下影(>=2倍) + 上影近无 + 实体居顶; 引 ../candle + ../thresholds, 零魔数
tests/test_synthetic.py: 合成正(4)/负+边界(14)例 + __main__ 打印 POS/NEG 全绿判定
verify-report.md: 第二层验证报告; 合成 POS4/4 NEG14/14 + 真实抽样命中(600519=9, 000001=12) + 趋势门控核验(伞形 up/down/flat 拆分) + 归因

法则: 主张必有引用支撑·阈值标补定义·来源 chunk 注明·非投资建议·几何引共享库零魔数

[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
