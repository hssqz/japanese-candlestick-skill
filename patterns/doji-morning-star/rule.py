# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 LONG_BODY_R/DOJI_BODY_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别十字启明星(底部反转, 3 根 K 线)
[POS]: doji-morning-star 的第二层判别式具现; morning-star 的十字变体 (星线由小实体收缩为十字线)
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  十字启明星 (Doji Morning Star) — 底部反转, 连续 3 根 K 线
#  construction.md §三根蜡烛线构造 / §与常规启明星的唯一差异:
#    1. 下降趋势中出现 (方向语义 → 必须吃 trend='down')
#    2. a: 一根长长的阴线 (空头主宰)
#    3. b: 十字线星线 (实体收缩为零/极小, body_r<DOJI_BODY_R; 颜色不重要),
#          向下跳空 (实体高点低于 a 收盘, 卖方失速僵持)
#    4. c: 阳线, 显著深入 a 实体内部 (c.c > a.mid, 多头夺权)
#  与启明星的唯一差异: b 的实体判据由"小实体(SMALL_BODY_R)"收紧为"十字(DOJI_BODY_R)"。
#  容差: b/c 与 a 之间允许实体重叠 (图5.15: c 与十字实体稍有重叠不损效力),
#        故"跳空"以实体高点低于 a 收盘衡量, 而非苛求最低价分离。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 3:
        return False
    a, b, c = (candle(x) for x in bars)

    if trend != "down":                                    # 方向语义: 底部反转只在跌势成立
        return False

    long_black = a["bear"] and a["body_r"] >= LONG_BODY_R  # a: 长阴
    star_doji  = b["body_r"] < DOJI_BODY_R                  # b: 十字星线 (实体≈0, 颜色不限)
    gap_down   = max(b["o"], b["c"]) < a["c"]              # b 实体跳空于 a 收盘之下
    bull_close = c["bull"] and c["c"] > a["mid"]           # c: 阳线且收盘深入 a 实体中点之上

    return long_black and star_doji and gap_down and bull_close
