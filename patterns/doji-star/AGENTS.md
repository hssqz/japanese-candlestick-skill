# patterns/doji-star/
> L2 | 父级: ../../AGENTS.md

十字星 (Doji Star) 形态 — 警告级反转, 连续 2 根 K 线 (较大趋势蜡烛 + 跳空十字)。源章节: 第五章 星线 (chunk-00010)。
evening/morning-star 三线形态的二线核; 方向看 trend, 颜色无关。

成员清单
construction.md: 第一层产物, 构造要件 (实体/影线/相对位置/趋势前提/颜色/别名) + 文学化阈值 [补定义] 标注 + 逐字原文引用
signal.md: 第一层产物, 买卖意见六要素 (方向/类型/强度/确认/止损失效/操作) + 逐字原文引用 + 固定免责声明
rule.py: 第二层产物, detect(bars, trend) 判别式; a 较大蜡烛(SMALL_BODY_R) + b 十字(DOJI_BODY_R) + 随趋势相对 a 实体区间跳空(up上跳/down下跳); import ../candle + ../thresholds
tests/test_synthetic.py: 第二层产物, 合成正/负/边界例 (POS 6 / NEG+BOUND 13, 含双向), __main__ 打印 "POS x/x NEG y/y"
verify-report.md: 第二层产物, 合成测试输出 + 真实抽样命中 (600519 32次/1.65%, 000001 33次/1.70%) + 命中抽验 + 频率排序合理性 (bare doji > doji-star ≫ tri-star)

数据来源: raw/extracts/chunk-00010-第五章.txt (canonical_chapter: 第五章 星线)
法则: 几何用 ../candle·阈值用 ../thresholds·方向语义吃 trend·颜色无关·GATED 不自评 verified

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
