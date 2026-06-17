# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 DOJI_BODY_R/LONG_SHADOW_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 长腿十字线单根判别式
[POS]: patterns/long-legged-doji 第二层产物; 十字线家族的"双长影"变体 (黄包车夫线), 与 doji(双短影)/gravestone(仅上影)/dragonfly(仅下影) 同源异貌
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  长腿十字线 (Long-legged Doji) — construction.md 构造要件的代码具现
#  实体退化为横线 (开≈收) + 上下影线"皆长" → 市场剧烈震荡却收回原点,
#  "失去了方向感"。诨名"黄包车夫线"。
#  与标准十字线的唯一几何分野: doji 要求两影皆 < LONG_SHADOW_R (不极端),
#  long-legged 正是其补集 —— 两影皆 >= LONG_SHADOW_R (皆极长)。
#  方向语义: 十字线本身中性 (北方/南方仅是趋势位置命名, 颜色无关),
#            几何不吃 trend; trend 仅作上下文保留, 由调用方判定北/南含义。
# ============================================================================
def detect(bars, trend=None):
    """bars: 长度=1 的 OHLC dict 列表 (open/high/low/close)。
    trend: 仅作上下文 (北方/南方命名), 十字线几何中性, 不据此过滤。"""
    if len(bars) != 1:
        return False
    k = candle(bars[0])

    # 退化保护: 无振幅的一字线不构成形态
    if k["rng"] <= 0:
        return False

    return (
        k["body_r"]  < DOJI_BODY_R                 # 1. 实体退化为横线 (开≈收)
        and k["upper_r"] > LONG_SHADOW_R           # 2. 长长的上影线
        and k["lower_r"] > LONG_SHADOW_R           # 3. 长长的下影线
    )
