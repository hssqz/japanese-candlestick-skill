# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的 LONG_BODY_R/SMALL_BODY_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别看跌孕线 (Bearish Harami)
[POS]: harami-bearish 的第二层判别式; 看涨孕线(harami-bullish)的看跌镜像; 与吞没(engulfing)前后长短恰好颠倒
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  看跌孕线 (Bearish Harami) — 顶部看跌反转, 2 根 K 线 ("怀孕"形态)
#  铁律(construction.md):
#    [前提] 上升趋势之后 (顶部反转的必要前提, 方向语义必须吃 trend)
#    [a] 母线: 长长的白色实体 (a.bull 且 a.body_r >= LONG_BODY_R)
#    [b] 子线: 小实体 (b.body_r <= SMALL_BODY_R); 颜色不限 (孕线不要求颜色相反)
#    [孕含] 唯一硬性要求: 第二个实体居于第一个实体内部
#           b.o 与 b.c 均落在 a 的 open-close 区间内 [a.o, a.c] (a 为白, a.o<a.c)
#           影线不要求被包含 (b 上影可超越 a 高点, 仍成立)
#  与吞没之别: 孕线"前长后短长包小", 吞没"后长前短长包小", 两根顺序恰好颠倒。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = candle(bars[0]), candle(bars[1])

    # [前提] 上升趋势 (带方向语义的形态必须吃 trend)
    if trend != "up":
        return False

    # [a] 母线: 白色(阳) + 长实体
    if not a["bull"]:
        return False
    if a["body_r"] < LONG_BODY_R:
        return False

    # [b] 子线: 小实体 (颜色不限, 含十字线的退化情形)
    if b["body_r"] > SMALL_BODY_R:
        return False

    # [孕含] 第二个实体完全居于第一个实体内部 (只论实体, 不论影线)
    #   a 为白 → 实体区间 [a.o, a.c]; b 的开/收两端都须严格内含
    return a["o"] < b["c"] and b["c"] < a["c"] and \
           a["o"] < b["o"] and b["o"] < a["c"]
