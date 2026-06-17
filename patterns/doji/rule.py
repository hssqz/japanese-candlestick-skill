# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 DOJI_BODY_R/TINY_SHADOW_R/LONG_SHADOW_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 标准十字线单根判别式
[POS]: patterns/doji 第二层产物; 十字线家族的"标准"基型, 与 gravestone(无下影)/dragonfly(无上影)/long-legged(双长影) 同源异貌
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  标准十字线 (Doji) — construction.md 构造要件的代码具现
#  实体退化为一条横线 (开≈收) → 多空完全平衡的犹疑。
#  "标准"基型: 上下影线皆存在, 以此区别于两类单边退化变体 —
#    gravestone : 仅上影, 下影近无 (墓碑)
#    dragonfly  : 仅下影, 上影近无 (蜻蜓)
#  与 long-legged 的边界本质是"影线绝对长度/邻线相对量级", 单根归一比值
#  (upper_r+lower_r+body_r==1) 无法表达, 故标准十字线只守住"双影皆存在",
#  长腿是其超长子集, 由 long-legged-doji 另判, 此处不强行用比值上限切割。
#  方向语义: 十字线本身中性 (北方/南方仅是趋势位置的命名), 几何不吃 trend;
#            trend 作上下文保留, 由调用方判定北/南含义, 不参与形状判别。
# ============================================================================
def detect(bars, trend=None):
    """bars: 长度=1 的 OHLC dict 列表 (open/high/low/close)。
    trend: 仅作上下文 (北方/南方命名), 标准十字线几何中性, 不据此过滤。"""
    if len(bars) != 1:
        return False
    k = candle(bars[0])

    # 退化保护: 无振幅的一字线不构成形态
    if k["rng"] <= 0:
        return False

    return (
        k["body_r"]  < DOJI_BODY_R                 # 1. 实体退化为横线 (开≈收)
        and k["upper_r"] >= TINY_SHADOW_R          # 2. 上影线存在 (非墓碑)
        and k["lower_r"] >= TINY_SHADOW_R          # 3. 下影线存在 (非蜻蜓)
    )
