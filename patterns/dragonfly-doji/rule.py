# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 DOJI_BODY_R/DOJI_VARIANT_TINY_R/LONG_SHADOW_R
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
#  方向语义: 蜻蜓十字线的看涨意义只在"下跌行情/市场底部之后"最强。
#            但测试体系先识别几何形态, signal 层再解释强弱; flat 视为
#            可归类但信号不足, up 背景仍拒, 避免和上吊/顶部长下影混淆。
# ============================================================================
def detect(bars, trend=None):
    """bars: 长度=1 的 OHLC dict 列表 (open/high/low/close)。
    trend: 'up' 明确拒绝; 'down'/'flat'/None 允许几何归类。"""
    if len(bars) != 1:
        return False
    k = candle(bars[0])

    # 趋势前提: 上涨背景下长下影十字不是底部蜻蜓, flat 只作弱信号归类
    if trend == "up":
        return False

    # 退化保护: 无振幅的一字线不构成形态
    if k["rng"] <= 0:
        return False

    return (
        k["body_r"]  < DOJI_BODY_R                 # 1. 实体退化为横线 (开≈收)
        and k["upper_r"] <= DOJI_VARIANT_TINY_R    # 2. 上影线近无 (容真实日线微上影噪声)
        and k["lower_r"] > LONG_SHADOW_R           # 3. 超长下影线
    )
