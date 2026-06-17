# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的全部阈值常量
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 倒锤子线单根判别式
[POS]: patterns/inverted-hammer 第二层产物; 与 shooting_star 同形异趋势 (倒锤=下跌后看涨, 流星=上涨后看跌); 是 hammer 的上下镜像
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  倒锤子线 (Inverted Hammer) — construction.md 构造要件的代码具现
#  几何与流星线完全相同: 小实体居价格区间下端, 长上影如失败上攻的痕迹, 下影近无。
#  唯一区别于流星线: 必须紧接在下跌行情之后 (trend == 'down') → 看涨底部反转。
#  与锤子线互为上下镜像: 锤子=长下影, 倒锤=长上影; 趋势前提同为 down。
# ============================================================================
def detect(bars, trend=None):
    """bars: 长度=1 的 OHLC dict 列表 (open/high/low/close)。
    trend: 'down' 为倒锤子线硬性前提; 缺省视作满足趋势上下文(由调用方保证)。"""
    if len(bars) != 1:
        return False
    k = candle(bars[0])

    # 趋势前提: 倒锤子线只能紧接在下跌行情之后 (construction.md 硬性前提)
    # 同几何若出现在上涨后则是流星线 (顶部反转), 故 trend != down 必拒
    if trend is not None and trend != "down":
        return False

    # 退化保护: 无振幅的一字线不构成形态
    if k["rng"] <= 0 or k["body"] <= 0:
        return False

    return (
        k["body_r"]  < SMALL_BODY_R               # 1. 小实体
        and k["upper"] >= SHADOW_MULT * k["body"]   # 2. 上影线 >= 实体 2 倍 (实体居底端)
        and k["lower_r"] < TINY_SHADOW_R            # 3. 下影线近无
    )
