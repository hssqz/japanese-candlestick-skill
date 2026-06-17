# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的全部阈值常量
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 流星线单根判别式
[POS]: patterns/shooting-star 第二层产物; 与 inverted_hammer 同形异趋势 (流星=上涨后看跌, 倒锤=下跌后看涨); 是 hanging_man 的上下镜像
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  流星线 (Shooting Star) — construction.md 构造要件的代码具现
#  几何与倒锤子线完全相同: 小实体居价格区间下端, 长上影如失败上攻的尾巴, 下影近无。
#  唯一区别于倒锤子线: 必须紧接在上冲行情之后 (trend == 'up') → 看跌顶部反转。
#  内在含义: 开市于最低点附近, 强烈上冲后回落, 收市于开市价附近 (上影 = 被排斥的高价)。
# ============================================================================
def detect(bars, trend=None):
    """bars: 长度=1 的 OHLC dict 列表 (open/high/low/close)。
    trend: 'up' 为流星线硬性前提; 缺省视作满足趋势上下文(由调用方保证)。"""
    if len(bars) != 1:
        return False
    k = candle(bars[0])

    # 趋势前提: 流星线只能紧接在上冲行情之后 (construction.md 硬性前提)
    # 同几何若出现在下跌后则是倒锤子线 (底部反转), 故 trend != up 必拒
    if trend is not None and trend != "up":
        return False

    # 退化保护: 无振幅的一字线不构成形态
    if k["rng"] <= 0 or k["body"] <= 0:
        return False

    return (
        k["body_r"]  < SMALL_BODY_R                 # 1. 小实体
        and k["upper"] >= SHADOW_MULT * k["body"]   # 2. 上影线 >= 实体 2 倍 (实体居底端)
        and k["lower_r"] < TINY_SHADOW_R            # 3. 下影线近无
    )
