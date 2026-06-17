# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 DOJI_BODY_R/TINY_SHADOW_R/LONG_SHADOW_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 蜻蜓十字线单根判别式
[POS]: patterns/dragonfly-doji 第二层产物; 十字线家族"仅下影"变体, 是 hammer (长下影+小实体) 小实体收缩为零的极致版; gravestone-doji 的上下镜像
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  蜻蜓十字线 (Dragonfly Doji) — construction.md 构造要件的代码具现
#  开≈收≈最高: 实体退化为横线且贴在当日最高点, 仅余超长下影 → 当日大幅
#  下探终被多方全数收复, 收市回贴最高点。是锤子线 (长下影+小实体) 小实体
#  收缩为零的极致版本, 也是墓碑十字线 (仅上影) 的上下镜像。
#  方向语义: 蜻蜓十字线的看涨意义只在"下跌行情/市场底部之后"成立
#            (construction.md 趋势前提), 故 trend != down 必拒 —— 与
#            hammer 一脉, 几何之外吃趋势。trend 缺省视作满足上下文 (由
#            调用方保证), 以便合成测试只校验几何。
# ============================================================================
def detect(bars, trend=None):
    """bars: 长度=1 的 OHLC dict 列表 (open/high/low/close)。
    trend: 'down' 为蜻蜓十字线硬性前提; 缺省视作满足趋势上下文(由调用方保证)。"""
    if len(bars) != 1:
        return False
    k = candle(bars[0])

    # 趋势前提: 蜻蜓十字线只在下跌后/底部才有看涨反转意义 (construction.md 硬性前提)
    if trend is not None and trend != "down":
        return False

    # 退化保护: 无振幅的一字线不构成形态
    if k["rng"] <= 0:
        return False

    return (
        k["body_r"]  < DOJI_BODY_R                 # 1. 实体退化为横线 (开≈收)
        and k["upper_r"] < TINY_SHADOW_R           # 2. 上影线近无 (开/收贴最高点)
        and k["lower_r"] > LONG_SHADOW_R           # 3. 超长下影线
    )
