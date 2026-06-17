# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的 LONG_BODY_R/SMALL_BODY_R/NEAR_EQ
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别平头顶部 (Tweezers Top)
[POS]: tweezers-top 的第二层判别式; 平头底部(tweezers-bottom)的看跌镜像, 同族异向
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  平头顶部 (Tweezers Top) — 顶部看跌反转, 2 根 K 线
#  铁律(construction.md):
#    [前提] 上升的市场 (顶部反转语境)
#    [核心] 相邻两根最高点几乎相同 ("平头"本质): abs(a.h-b.h)/a.h < NEAR_EQ
#    [理想] 前一根长实体 + 后一根小实体: 第一时段的力量到第二时段被瓦解
#           --> a.body_r > LONG_BODY_R, b.body_r < SMALL_BODY_R
#
#  品味自省: 日线图上"仅相同高点没什么大不了"(原文 §时间框架), 必须同时具备
#  其他蜡烛图特征方可成立。故不裸判相同高点(否则真实日线误报爆炸), 而以
#  "长实体瓦解为小实体"作为最低限度的形态约束 — 这正是原文给出的理想组合。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = candle(bars[0]), candle(bars[1])

    # [前提] 上升趋势 (带方向语义的形态必须吃 trend)
    if trend != "up":
        return False

    # [核心] 两根最高点几乎相同 (平头本质, 镊子腿平齐)
    if a["h"] <= 0 or abs(a["h"] - b["h"]) / a["h"] >= NEAR_EQ:
        return False

    # [理想] 第一根长实体 (推升至高点的力量), 颜色非强制但典型为长阳
    if not (a["body_r"] > LONG_BODY_R):
        return False

    # [理想] 第二根小实体 (力量被瓦解, 高点止步于前高)
    return b["body_r"] < SMALL_BODY_R
