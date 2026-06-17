# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的常量 (NEAR_EQ 留作微调)
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别看跌吞没 (Bearish Engulfing)
[POS]: engulfing-bearish 的第二层判别式; 看涨吞没(engulfing-bullish)的看跌镜像, 同族异向
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  看跌吞没 (Bearish Engulfing) — 顶部看跌反转, 2 根 K 线 (绰号"抱线形态")
#  铁律(construction.md):
#    [前提] 上升趋势之后 (顶部反转的必要前提)
#    [a] 第一根白(阳): a.bull
#    [b] 第二根黑(阴): b.bear, 颜色相反
#    [吞没] b 的实体完全覆盖 a 的实体: b.o > a.c 且 b.c < a.o
#           (只论实体, 不要求吞没上下影线)
#  与乌云盖顶之别: 乌云是"日偏食"(只穿过半), 吞没是"日全食"(实体全包)。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = candle(bars[0]), candle(bars[1])

    # [前提] 上升趋势 (带方向语义的形态必须吃 trend)
    if trend != "up":
        return False

    # [a] 第一根: 白色(阳)实体
    if not a["bull"]:
        return False

    # [b] 第二根: 黑色(阴)实体, 与 a 颜色相反
    if not b["bear"]:
        return False

    # [吞没] 第二根黑色实体完全覆盖第一根白色实体的实体:
    #   开市高于 a 收市 (b.o > a.c) 且 收市低于 a 开市 (b.c < a.o)
    return b["o"] > a["c"] and b["c"] < a["o"]
