# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的 LONG_BODY_R/SMALL_BODY_R/NEAR_EQ
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别平头底部 (Tweezers Bottom)
[POS]: tweezers-bottom 的第二层判别式; 平头顶部(tweezers-top)的看涨镜像, 同族异向
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  平头底部 (Tweezers Bottom) — 底部看涨反转, 2 根 K 线
#  铁律(construction.md):
#    [前提] 下跌的市场 (底部反转语境)
#    [核心] 相邻两根最低点几乎相同 ("平头"本质): abs(a.l-b.l)/a.l < NEAR_EQ
#           --> 镊子腿平齐, 第一时段低点在第二时段成功经受向下试探
#    [理想] 前一根长实体 + 后一根小实体: 第一时段的看跌力量到第二时段被瓦解
#           --> a.body_r > LONG_BODY_R, b.body_r < SMALL_BODY_R
#
#  品味自省: 日线图上"仅相同低点没什么大不了"(原文 §时间框架), 必须同时具备
#  其他蜡烛图特征方可成立。故不裸判相同低点(否则真实日线误报爆炸), 而以
#  "长实体瓦解为小实体"作为最低限度的形态约束 — 这正是原文给出的理想组合,
#  也覆盖了"第二根为锤子线/刺透变体"这类看涨子形态(锤子=小实体)。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = candle(bars[0]), candle(bars[1])

    # [前提] 下降趋势 (带方向语义的形态必须吃 trend)
    if trend != "down":
        return False

    # [核心] 两根最低点几乎相同 (平头本质, 镊子腿平齐)
    if a["l"] <= 0 or abs(a["l"] - b["l"]) / a["l"] >= NEAR_EQ:
        return False

    # [理想] 第一根长实体 (推低至低点的看跌力量), 颜色非强制但典型为长阴
    if not (a["body_r"] > LONG_BODY_R):
        return False

    # [理想] 第二根小实体 (看跌力量被瓦解, 低点止步于前低)
    return b["body_r"] < SMALL_BODY_R
