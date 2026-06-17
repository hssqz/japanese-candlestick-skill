# patterns/separating-lines/
> L2 | 父级: ../AGENTS.md

分手线 (Separating Lines) 形态第一+二层验证产物。源自 raw/extracts/chunk-00013-第七章.txt。
本质: 反击线(counterattack)的镜像——同**开市价**(持续) vs 同**收市价**(反转)。

成员清单
construction.md: 构造要件 (双蜡烛/颜色相反/同开市价/第二根顺势捉腰带/趋势前提) + 逐字原文引用; 文学化阈值标 [补定义]
signal.md: 买卖意见六要素 (方向看趋势/持续信号/稀有/位置确认/收破阻挡支撑失效/顺势操作) + 逐字原文引用 + 免责声明
rule.py: 第二层判别式 detect(bars, trend=None); 2 根 OHLC; 同开(<NEAR_EQ)+颜色相反+b 双端影线<TINY_SHADOW_R(捉腰带)+b 色顺 trend; _DIR 表折叠看涨/看跌; 引 ../candle + ../thresholds, 零魔数
tests/test_synthetic.py: 合成正(5)/负(10)+边界(4)例 + __main__ 打印 POS/NEG 全绿判定; 含 counterattack(同收市价)混淆负例
verify-report.md: 第二层验证报告; 合成 POS5/5 NEG14/14 ALL GREEN + 真实抽样(600519=4, 000001=3, 共7/3884=0.18% 印证"难得一见") + 4 例几何核验 + signal 保真核对

法则: 主张必有引用支撑·阈值标补定义·来源 chunk 注明·非投资建议·几何引共享库零魔数

[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
