# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 DOJI_BODY_R/DOJI_VARIANT_TINY_R/LONG_SHADOW_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 墓碑十字线单根判别式
[POS]: patterns/gravestone-doji 第二层产物; 十字线家族"仅上影"变体, 是 shooting-star 小实体收缩为零的极致版; dragonfly-doji 的上下镜像
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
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
#  方向语义: 墓碑十字线的看跌意义只在"上涨行情/市场顶部之后"最强。
#            但测试体系先识别几何形态, signal 层再解释强弱; flat 视为
#            可归类但信号不足, down 背景仍拒, 避免和倒锤/底部长上影混淆。
# ============================================================================
def detect(bars, trend=None):
    """bars: 长度=1 的 OHLC dict 列表 (open/high/low/close)。
    trend: 'down' 明确拒绝; 'up'/'flat'/None 允许几何归类。"""
    if len(bars) != 1:
        return False
    k = candle(bars[0])

    # 趋势前提: 下跌背景下长上影十字不是顶部墓碑, flat 只作弱信号归类
    if trend == "down":
        return False

    # 退化保护: 无振幅的一字线不构成形态
    if k["rng"] <= 0:
        return False

    return (
        k["body_r"]  < DOJI_BODY_R                 # 1. 实体退化为横线 (开≈收)
        and k["lower_r"] <= DOJI_VARIANT_TINY_R    # 2. 下影线近无 (容真实日线微下影噪声)
        and k["upper_r"] > LONG_SHADOW_R           # 3. 超长上影线
    )
