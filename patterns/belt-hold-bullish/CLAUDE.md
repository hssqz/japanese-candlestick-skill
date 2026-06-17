# patterns/belt-hold-bullish/
> L2 | 父级: ../../CLAUDE.md

看涨捉腰带 (Bullish Belt-hold / 开盘光脚阳线) 形态第一+二层验证产物。源自 raw/extracts/chunk-00011-第六章.txt。

成员清单
construction.md: 构造要件 (单根/白色/开市即最低/极短下影/收市贴最高/长实体/趋势前提) + 逐字原文引用; 文学化阈值标注 [补定义]
signal.md: 买卖意见六要素 (方向多/底部反转/较弱条件性/低价区域确认/收破则失效/不予价格目标) + 逐字原文引用 + 固定免责声明
rule.py: 第二层判别式 detect(bars, trend=None); 单根 OHLC, 趋势 down + 白线 + 长实体(>0.60) + 下影近无(<0.10) + 上影近无(<0.10); 引 ../candle + ../thresholds, 零魔数
tests/test_synthetic.py: 合成正(5)/负+边界(12)例 + __main__ 打印 POS/NEG 全绿判定
verify-report.md: 第二层验证报告; 合成 POS5/5 NEG12/12 + 真实抽样命中(600519=12, 000001=22) + 几何核验 + 归因

法则: 主张必有引用支撑·阈值标补定义·来源 chunk 注明·非投资建议·几何引共享库零魔数

[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
