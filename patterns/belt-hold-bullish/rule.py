# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的全部阈值常量
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 看涨捉腰带单根判别式
[POS]: patterns/belt-hold-bullish 第二层产物; "开盘光脚阳线"的下跌后看涨变体, 与 belt-hold-bearish(上涨后) 同形异位
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  看涨捉腰带 (Bullish Belt-hold / 开盘光脚阳线) — construction.md 要件具现
#  单根坚挺白线: 开市即最低(无下影), 一路上扬, 收市贴近最高(上影近无)。
#  唯一区别于看跌捉腰带: 必须紧接在下跌行情之后 (trend == 'down') → 看涨反转。
# ============================================================================
def detect(bars, trend=None):
    """bars: 长度=1 的 OHLC dict 列表 (open/high/low/close)。
    trend: 'down' 为看涨捉腰带硬性前提 (低价区域); 缺省视作满足(由调用方保证)。"""
    if len(bars) != 1:
        return False
    k = candle(bars[0])

    # 趋势前提: 看涨捉腰带须出现在低价区域/下跌之后 (construction.md 硬性前提)
    if trend is not None and trend != "down":
        return False

    # 退化保护: 无振幅的一字线不构成形态
    if k["rng"] <= 0 or k["body"] <= 0:
        return False

    return (
        k["bull"]                          # 1. 白色阳线 (收 > 开)
        and k["body_r"]  > LONG_BODY_R     # 2. 长实体 (越长越重要)
        and k["lower_r"] < TINY_SHADOW_R   # 3. 开市即最低: 无/极短下影 (光脚)
        and k["upper_r"] < TINY_SHADOW_R   # 4. 收市贴近最高: 上影近无
    )
