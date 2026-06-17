# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(); 依赖 ../thresholds 的 LONG_BODY_R/SMALL_BODY_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 判定看涨孕线 (Bullish Harami)
[POS]: harami-bullish 的第二层判别式; 吞没(母包子)的反义形态, 与 harami-bearish 镜像
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  看涨孕线 (Bullish Harami) — 下降趋势 + 长黑母线 + 小实体子线被母线实体包纳
#  唯一硬性条件: 子线实体 [min(o,c),max(o,c)] 全含于母线实体区间 (影线可超出)。
#  方向语义形态: 必须吃 trend (下降趋势才具看涨反转含义)。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    if trend != "down":                       # 方向门控: 仅下降趋势底部成立
        return False

    a = candle(bars[0])                        # 母线
    b = candle(bars[1])                        # 子线

    # ── 母线: 长黑实体 (反映沉重抛压) ──
    if not (a["bear"] and a["body_r"] >= LONG_BODY_R):
        return False

    # ── 子线: 小实体 (任意色) ──
    if b["body_r"] > SMALL_BODY_R:
        return False

    # ── 核心: 子线实体完全含于母线实体区间 (母包子, 吞没反义) ──
    a_lo, a_hi = min(a["o"], a["c"]), max(a["o"], a["c"])
    b_lo, b_hi = min(b["o"], b["c"]), max(b["o"], b["c"])
    return a_lo <= b_lo and b_hi <= a_hi
