# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 LONG_BODY_R/DOJI_BODY_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别十字黄昏星(顶部反转, 3 根 K 线)
[POS]: doji-evening-star 的第二层判别式具现; evening-star 的特例 (星线收缩为十字线)
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  十字黄昏星 (Doji Evening Star) — 顶部反转, 连续 3 根 K 线
#  黄昏星的特例: 中间星线收缩为十字线 (开≈收, 实体几乎为零)。
#  决定性因素 (construction.md §三根蜡烛线构造):
#    1. 上升趋势中出现 (方向语义 → 必须吃 trend='up')
#    2. a: 一根长长的阳线 (多头主宰)
#    3. b: 十字线 (body_r <= DOJI_BODY_R, 颜色无关), 向上跳空 (实体不接触 a 收盘)
#    4. c: 阴线, 显著深入 a 实体内部 (c.c < a.mid, 空头夺权)
#  与 evening-star 的唯一差别: 星线判据 small-body(< SMALL_BODY_R) 收紧为 doji(<= DOJI_BODY_R)。
#  容差: 与 a 之间允许实体重叠, "跳空"以实体低点高于 a 收盘衡量, 不苛求最高价分离。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 3:
        return False
    a, b, c = (candle(x) for x in bars)

    if trend != "up":                                      # 方向语义: 顶部反转只在涨势成立
        return False

    long_white = a["bull"] and a["body_r"] >= LONG_BODY_R   # a: 长阳
    star_doji  = b["body_r"] <= DOJI_BODY_R                 # b: 十字星线 (颜色不限, 实体≈0)
    gap_up     = min(b["o"], b["c"]) > a["c"]               # b 实体跳空于 a 收盘之上
    bear_close = c["bear"] and c["c"] < a["mid"]            # c: 阴线且收盘深入 a 实体中点之下

    return long_white and star_doji and gap_up and bear_close
