# patterns/tri-star/
> L2 | 父级: ../../AGENTS.md

三星 (Tri-star) 形态 — 极其罕见的反转, 连续 3 根十字线 (三连十字 + 中峰/中谷, 头肩顶/底类比)。源章节: 第八章 神奇的十字线 (chunk-00014)。
doji-star 的三线极致版; 方向看 trend (up顶/down底, 互为镜像), 颜色无关。

成员清单
construction.md: 第一层产物, 构造要件 (实体/影线/相对位置/趋势前提/颜色/别名) + 文学化阈值 [补定义] 标注 + 逐字原文引用
signal.md: 第一层产物, 买卖意见六要素 (方向/类型/强度/确认/止损失效/操作) + 关键纪律(不预测幅度·来源单一·结合环境) + 逐字原文引用 + 固定免责声明
rule.py: 第二层产物, detect(bars, trend) 判别式; 三根 body_r<DOJI_BODY_R + 中峰(up)/中谷(down) 用 candle.mid 衡量; import ../candle + ../thresholds
tests/test_synthetic.py: 第二层产物, 合成正/负/边界例 (POS 5 / NEG+BOUND 11, 含顶部+底部双向), __main__ 打印 "POS x/x NEG y/y"
verify-report.md: 第二层产物, 合成测试输出(全绿) + 真实抽样(600519/000001 各 0 命中, 三连十字仅 4/0 窗口) + 接线证伪 + 罕见性逐级坍缩合理性 (裸十字≫三连十字≫≫三星)

数据来源: raw/extracts/chunk-00014-第八章.txt (canonical_chapter: 第八章 神奇的十字线)
法则: 几何用 ../candle·阈值用 ../thresholds·方向语义吃 trend·颜色无关·GATED 不自评 verified

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
