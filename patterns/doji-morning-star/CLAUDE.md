# patterns/doji-morning-star/
> L2 | 父级: ../CLAUDE.md

十字启明星 (Doji Morning Star) 形态 — 底部反转, 连续 3 根 K 线。源章节: 第五章 星线 (chunk-00010)。
morning-star (启明星) 的十字变体: 星线由"小实体(SMALL_BODY_R)"收缩为"十字线(DOJI_BODY_R)"; doji-evening-star (十字黄昏星) 的看涨镜像。

成员清单
construction.md: 第一层产物, 构造要件 (长阴/十字星/深入阳 + 趋势前提/跳空容差/长腿十字/弃婴底部边界) + 逐字原文引用
signal.md: 第一层产物, 买卖意见 (方向/类型/确认/止损失效/操作) + 逐字原文引用
rule.py: 第二层产物, detect(bars, trend) 判别式; 下降趋势 + a 长阴(LONG_BODY_R) + b 十字星(DOJI_BODY_R)下跳 + c 阳深入 a.mid; import ../candle + ../thresholds
tests/test_synthetic.py: 第二层产物, 合成正/负/边界例 (POS 4 / NEG+BOUND 12), 含"小实体非十字"决定性区分例; __main__ 打印 "POS x/x NEG y/y"
verify-report.md: 第二层产物, 合成测试输出 + 真实抽样命中 (600519/000001/000002 各 2 次, 0.103%) + 命中抽验 + 归因

数据来源: raw/extracts/chunk-00010-第五章.txt (canonical_chapter: 第五章 星线)
法则: 几何用 ../candle·阈值用 ../thresholds·方向语义吃 trend='down'·星线判据用 DOJI_BODY_R·GATED 不自评 verified

[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
