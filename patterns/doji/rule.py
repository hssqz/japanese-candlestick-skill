# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 DOJI_BODY_R/TINY_SHADOW_R/LONG_SHADOW_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 标准十字线单根判别式
[POS]: patterns/doji 第二层产物; 十字线家族的"标准"基型, 与 gravestone(无下影)/dragonfly(无上影)/long-legged(双长影) 同源异貌
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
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
#  与 long-legged 的边界: 长腿十字是"双影皆长"的更具体子型。标准十字线
#  是十字线家族的兜底基型, 只在没有落入长腿/墓碑/蜻蜓等更具体形态时命中。
#  这里用"至少一侧影线不长"排除长腿十字, 保持单日形态互斥。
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

    dragonfly_like = (
        trend != "up"
        and k["upper_r"] <= DOJI_VARIANT_TINY_R
        and k["lower_r"] > LONG_SHADOW_R
    )
    gravestone_like = (
        trend != "down"
        and k["lower_r"] <= DOJI_VARIANT_TINY_R
        and k["upper_r"] > LONG_SHADOW_R
    )

    return (
        k["body_r"]  < DOJI_BODY_R                 # 1. 实体退化为横线 (开≈收)
        and k["upper_r"] >= TINY_SHADOW_R          # 2. 上影线存在 (非墓碑)
        and k["lower_r"] >= TINY_SHADOW_R          # 3. 下影线存在 (非蜻蜓)
        and not dragonfly_like                     # 4. flat/down 的长下影十字归蜻蜓
        and not gravestone_like                    # 5. flat/up 的长上影十字归墓碑
        and not (
            k["upper_r"] > LONG_SHADOW_R
            and k["lower_r"] > LONG_SHADOW_R
        )                                          # 6. 双影皆长则归 long-legged-doji
    )
