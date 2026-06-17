# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 GSSW_BODY_SIM/GSSW_OPEN_TOL
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别(向上)跳空并列阳线(看涨持续, 3 根 K 线)
[POS]: gapping-side-by-side-white 的第二层判别式具现; 与 upside-gap-two-crows 同属"跳空+双子线"族,
       但本形态以"向上窗口未补 + 两白并列"为骨架, 是持续(非反转)信号; 仅实现向上(看涨)版, 向下版极罕见且对称
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  跳空并列阳线 (Gapping Side-by-side White) — 看涨持续, 连续 3 根 K 线
#  三根命名: a=窗口前的基准线, b=第一根白线(向上跳空于 a), c=第二根白线(与 b 并列)
#
#  决定性因素 (construction.md §构造要件):
#    1. 上升趋势出现 (方向语义 → 必须吃 trend='up')
#    2. 向上的窗口 (本形态的本质, 书: "唯有窗口本身提供趋势信息"):
#       —— 硬判据 = 影线之间不重叠, 即 b.l > a.h (书原文: 实体间空白不算窗口, 须影线间有缺口)
#    3. b 与 c 皆为白线 (bull)
#    4. 两白"大小相当": 实体之比 min/max >= GSSW_BODY_SIM
#    5. 两白"开市价差不多同一水平" (并列): |c.o - b.o| / b.o <= GSSW_OPEN_TOL
#    6. 窗口未回补 (看涨持续的命脉): c 未向下吃掉窗口, 即 c.l > a.h
#       —— 与 b.l>a.h 合起来 = 整对白线悬于窗口之上, 多头防线稳固
#
#  阈值校准 (construction.md §阈值待补, 书未给数值, 此处落地):
#    [GSSW_BODY_SIM=0.50] "大小相当"未量化; 书只说"相当"非"相等", 取实体比 >= 0.50
#      (短者不小于长者一半) 表达视觉并列, 排除一长一短的退化形。
#    [GSSW_OPEN_TOL=0.01] "开市价差不多同一水平"未量化; 取 1% 容"差不多"的模糊,
#      仍远紧于实体长度量级, 守住"并列"语义。
#
#  书的留白处理 (construction.md §颜色容差): 原书强调窗口之后两线颜色"无关宏旨",
#    并列双白 与 并列阴阳 实用等价。但本 skill 一形态一判别式, 此处只识别
#    "并列阳线"原型(两白), 阴阳混合版归属其它/泛化跳空形态, 不在本 detect 收口。
#
#  与 upside-gap-two-crows 的区别: 两乌鸦是跳空后两根"黑"线且第3根收得更低(顶部恶化→反转);
#    本形态跳空后两根"白"线且并列同高(窗口未补→持续)。颜色与方向语义截然相反。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 3:
        return False
    a, b, c = (candle(x) for x in bars)

    if trend != "up":                                  # 方向语义: 看涨持续只在涨势成立
        return False

    window_up = b["l"] > a["h"]                         # 向上窗口: 影线不重叠(书的硬判据)
    both_white = b["bull"] and c["bull"]               # b/c 皆白线

    big = max(b["body"], c["body"])
    sim_size = big > 0 and min(b["body"], c["body"]) / big >= GSSW_BODY_SIM  # 大小相当

    side_by_side = b["o"] > 0 and abs(c["o"] - b["o"]) / b["o"] <= GSSW_OPEN_TOL  # 开市价并列

    window_unfilled = c["l"] > a["h"]                  # 窗口未补: 第二根白线也悬于窗口之上

    return window_up and both_white and sim_size and side_by_side and window_unfilled
