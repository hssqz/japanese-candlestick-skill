# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的 LONG_BODY_R/SMALL_BODY_R/ON_NECK_TOL
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别待入线形态 (On-Neck Line)
[POS]: on-neck 的第二层判别式; 刺透家族最弱变体, 与 in-neck/thrusting/piercing 同族, 区别仅在白线收市的刺入深度
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  待入线 (On-Neck Line) — 看跌延续 (失败的底部反转), 2 根 K 线
#  铁律(construction.md): 刺透家族最弱变体, 白线收市仅"贴"在 a 最低价附近, 几乎未刺入 a 实体。
#    [前提] 下降趋势之后 (带方向语义, 必须吃 trend)
#    [a] 长阴: a.bear 且 a.body_r > LONG_BODY_R (顺延并加强下降趋势)
#    [b] 小白: b.bull 且 b.body_r <= SMALL_BODY_R ("外形通常比较小")
#    [b] 低开: b.o < a.l (与全家族一致, 阳线在 a 最低价下方开市)
#    [b] 收市"贴颈": b.c ≈ a.l, 落在 a.l 的 ±ON_NECK_TOL 相对带内, 且不得进入 a 黑实体
#        刺入深度梯度的最浅档 —— 收在 a 最低价附近, 不进入实体; in-neck 才"稍入实体"
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = candle(bars[0]), candle(bars[1])

    # [前提] 下降趋势
    if trend != "down":
        return False

    # [a] 第一根: 长阴
    if not (a["bear"] and a["body_r"] > LONG_BODY_R):
        return False

    # [b] 第二根: 小白阳线
    if not (b["bull"] and b["body_r"] <= SMALL_BODY_R):
        return False

    # [b] 向下跳空低开, 开市价跌破第一天最低价 (家族共性)
    if not (b["o"] < a["l"]):
        return False

    # [b] 收市"贴颈": 收在 a 最低价附近 (±ON_NECK_TOL 相对带), 但不得进入黑实体。
    #     a 阴线实体下沿是 a.c; 一旦 b.c > a.c, 就已经"稍稍进入实体", 应归 in-neck。
    band = a["l"] * ON_NECK_TOL
    return b["c"] <= a["c"] and abs(b["c"] - a["l"]) <= band
