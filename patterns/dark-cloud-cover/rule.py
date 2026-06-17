# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的 LONG_BODY_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别乌云盖顶 (Dark Cloud Cover)
[POS]: dark-cloud-cover 的第二层判别式; 刺透形态(piercing)的看跌镜像, 同族异向
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  乌云盖顶 (Dark Cloud Cover) — 顶部看跌反转, 2 根 K 线
#  铁律(construction.md):
#    [前提] 上升趋势之后
#    [a] 坚挺长阳: a.bull 且 a.body_r > LONG_BODY_R
#    [b] 阴线高开深扎: b.bear, 高开 b.o > a.h, 收市深入 a 实体过半 b.c < a.mid,
#        但未完全吞没 b.c > a.o (否则是看跌吞没 = 日全食, 而非乌云 = 日偏食)
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = candle(bars[0]), candle(bars[1])

    # [前提] 上升趋势 (带方向语义的形态必须吃 trend)
    if trend != "up":
        return False

    # [a] 第一根: 坚挺长阳
    if not (a["bull"] and a["body_r"] > LONG_BODY_R):
        return False

    # [b] 第二根: 阴线
    if not b["bear"]:
        return False

    # [b] 向上跳空高开, 开市价超过第一天最高价
    if not (b["o"] > a["h"]):
        return False

    # [b] 收市深扎入 a 实体过半 (穿过 50% 中点), 但未完全吞没 a 实体
    #     a.o < b.c < a.mid: 下界排除日全食(看跌吞没), 上界要求穿透过半
    return a["o"] < b["c"] < a["mid"]
