# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的 LONG_BODY_R/SMALL_BODY_R/THRUSTING_MIN_PEN
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别切入线形态 (In-Neck Line)
[POS]: in-neck 的第二层判别式; 刺透家族第二弱变体, 与 on-neck/thrusting/piercing 同族, 区别仅在白线收市的刺入深度
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  切入线 (In-Neck Line) — 看跌延续 (失败的底部反转), 2 根 K 线
#  铁律(construction.md): 刺透家族第二弱变体, 白线收市"稍稍"探入 a 黑实体, 远低于 a 实体中点。
#    黑色实体范围 = [a.c, a.o] (a 阴线: 收在底 a.c, 开在顶 a.o)。
#    [前提] 下降趋势之后 (带方向语义, 必须吃 trend)
#    [a] 长阴: a.bear 且 a.body_r > LONG_BODY_R (顺延并加强下降趋势)
#    [b] 小白: b.bull 且 b.body_r <= SMALL_BODY_R ("它也应当是较小的白色蜡烛线")
#    [b] 低开: b.o < a.l (家族共性, 阳线在 a 最低价下方开市)
#    [b] 收市"切入": b.c 落在 a 黑实体内且仅"稍稍" ——
#        刺入分数 f = (b.c - a.c) / a.body
#          f > 0                确进实体顶 a.c 之上 (与 on-neck"收≈a.l, 几乎不进实体"分界)
#          f < THRUSTING_MIN_PEN  仅"稍稍" (把 >=0.25 的更深刺入让给 thrusting, 互斥)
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

    # [b] 收市"切入": 稍进 a 黑实体, 远低于中点
    #     a 阴线 → 黑实体 [a.c, a.o], a.body = a.o - a.c
    if a["body"] <= 0:
        return False
    frac = (b["c"] - a["c"]) / a["body"]
    return 0.0 < frac < THRUSTING_MIN_PEN
