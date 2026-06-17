# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 DOJI_BODY_R/TINY_SHADOW_R/LONG_SHADOW_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 墓碑十字线单根判别式
[POS]: patterns/gravestone-doji 第二层产物; 十字线家族"仅上影"变体, 是 shooting-star 小实体收缩为零的极致版; dragonfly-doji 的上下镜像
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  墓碑十字线 (Gravestone Doji) — construction.md 构造要件的代码具现
#  开≈收≈最低: 实体退化为横线且贴在当日最低点, 仅余超长上影 → 当日大幅
#  上冲终被空方全数打回, 形如墓碑。是流星线 (长上影+小实体) 小实体收缩为
#  零的极致版本, 也是蜻蜓十字线 (仅下影) 的上下镜像。
#  方向语义: 墓碑十字线的看跌意义只在"上涨行情/市场顶部之后"成立
#            (construction.md 趋势前提), 故 trend != up 必拒 —— 与
#            hanging_man/shooting_star 一脉, 几何之外吃趋势。
# ============================================================================
def detect(bars, trend=None):
    """bars: 长度=1 的 OHLC dict 列表 (open/high/low/close)。
    trend: 'up' 为墓碑十字线硬性前提; 缺省视作满足趋势上下文(由调用方保证)。"""
    if len(bars) != 1:
        return False
    k = candle(bars[0])

    # 趋势前提: 墓碑十字线只在上涨后/顶部才有看跌反转意义 (construction.md 硬性前提)
    if trend is not None and trend != "up":
        return False

    # 退化保护: 无振幅的一字线不构成形态
    if k["rng"] <= 0:
        return False

    return (
        k["body_r"]  < DOJI_BODY_R                 # 1. 实体退化为横线 (开≈收)
        and k["lower_r"] < TINY_SHADOW_R           # 2. 下影线近无 (开/收贴最低点)
        and k["upper_r"] > LONG_SHADOW_R           # 3. 超长上影线
    )
