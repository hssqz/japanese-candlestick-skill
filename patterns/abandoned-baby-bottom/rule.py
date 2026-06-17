# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 LONG_BODY_R/DOJI_BODY_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别弃婴底部(底部反转, 3 根 K 线)
[POS]: abandoned-baby-bottom 的第二层判别式具现; abandoned-baby-top 的镜像兄弟 (弃婴底看涨)
       是 doji-morning-star 的极端特例: 把"实体跳空"收紧为"全幅(含影线)孤立跳空"
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  弃婴底部 (Abandoned Baby Bottom) — 底部反转, 连续 3 根 K 线
#  决定性因素 (construction.md):
#    1. 下降趋势中出现 (方向语义 → 必须吃 trend='down')
#    2. a: 一根长长的阴线 (承接跌势, 空头主宰)
#    3. b: 一根十字线 (实体缩为一线), 且【全幅(含影线)向下孤立跳空】:
#         b.h < a.l  且  b.h < c.l  → 上影线既不碰 a 也不碰 c → "弃婴"孤岛
#    4. c: 一根白色实体, 向上跳空 (c.o > b.h), 完成反转
#  与启明星(morning star)的分水岭:
#    启明星只要求"实体跳空"且容许影线重叠; 弃婴要求"全幅跳空"——
#    十字孤岛的最高价低于左右两根的最低价, 这是本形态极罕见的根因。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 3:
        return False
    a, b, c = (candle(x) for x in bars)

    if trend != "down":                                    # 方向语义: 底部反转只在跌势成立
        return False

    long_black  = a["bear"] and a["body_r"] >= LONG_BODY_R  # a: 长阴
    doji_star   = b["body_r"] <= DOJI_BODY_R                # b: 十字(开≈收, 实体一线)
    island_down = b["h"] < a["l"] and b["h"] < c["l"]      # b 全幅孤立下跳 (含影线不接触左右)
    bull_gap_up = c["bull"] and c["o"] > b["h"]            # c: 白实体且向上跳空 (开市高于孤岛全幅)

    return long_black and doji_star and island_down and bull_gap_up
