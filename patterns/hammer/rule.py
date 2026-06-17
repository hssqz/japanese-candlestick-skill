# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的全部阈值常量
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 锤子线单根判别式
[POS]: patterns/hammer 第二层产物; 伞形线家族的"下跌后"看涨变体, 与 hanging_man(上涨后) 同形异位
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  锤子线 (Hammer) — construction.md 三条识别标准的代码具现
#  伞形线: 长下影线如伞柄, 小实体如伞面, 实体居顶端, 上影线近无。
#  唯一区别于上吊线: 必须紧接在下跌行情之后 (trend == 'down') → 看涨反转。
# ============================================================================
def detect(bars, trend=None):
    """bars: 长度=1 的 OHLC dict 列表 (open/high/low/close)。
    trend: 'down' 为锤子线硬性前提; 缺省视作满足趋势上下文(由调用方保证)。"""
    if len(bars) != 1:
        return False
    k = candle(bars[0])

    # 趋势前提: 锤子线只能紧接在下跌行情之后 (construction.md 硬性前提)
    if trend is not None and trend != "down":
        return False

    # 退化保护: 无振幅的一字线不构成形态
    if k["rng"] <= 0 or k["body"] <= 0:
        return False

    return (
        k["body_r"]  < SMALL_BODY_R              # 1. 小实体
        and k["lower"] >= SHADOW_MULT * k["body"]  # 2. 下影线 >= 实体 2 倍 (实体居顶端)
        and k["upper_r"] < TINY_SHADOW_R           # 3. 上影线近无
    )
