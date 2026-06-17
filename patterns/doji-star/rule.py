# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 DOJI_BODY_R/SMALL_BODY_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别十字星(警告级反转, 2 根 K 线)
[POS]: doji-star 的第二层判别式具现; evening/morning-star 三线形态的二线核; 颜色无关·方向看 trend
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  十字星 (Doji Star) — 警告级反转, 连续 2 根 K 线
#  决定性因素 (construction.md §构造要件):
#    1. 既有趋势之后出现 (方向语义 → 必须吃 trend='up' 顶部 / 'down' 底部)
#    2. a: 前一根"较大的蜡烛线", 须有真实体 (非十字) → body_r >= SMALL_BODY_R
#    3. b: 星线缩为十字线 (开≈收) → body_r < DOJI_BODY_R
#    4. b 实体与 a 实体跳空 (无重叠), 方向随趋势:
#         up   → 向上跳空: 十字实体整体高于 a 实体上沿 (顶部警告, 偏空)
#         down → 向下跳空: 十字实体整体低于 a 实体下沿 (底部警告, 偏多, 俗称"雨滴")
#  容差: "跳空"以十字实体 vs a 收盘衡量 (十字实体极小, o≈c), 不苛求影线分离 —
#        弃婴(影线亦不接触)是其更严的子集, 由 tri-star 体系另判, 此处不强求。
#  颜色: 十字开收同价, 实体近乎无色, 不参与判别 (construction §颜色)。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = (candle(x) for x in bars)

    if trend not in ("up", "down"):                         # 方向语义: 无趋势无反转含义
        return False

    big_body  = a["body_r"] >= SMALL_BODY_R                 # a: 较大的趋势蜡烛线 (非十字)
    is_doji   = b["body_r"] < DOJI_BODY_R                   # b: 星线缩为十字 (开≈收, 颜色不限)

    if trend == "up":
        gap = min(b["o"], b["c"]) > max(a["o"], a["c"])    # 顶部: 十字实体向上跳空于 a 实体上沿
    else:
        gap = max(b["o"], b["c"]) < min(a["o"], a["c"])    # 底部: 十字实体向下跳空于 a 实体下沿

    return big_body and is_doji and gap
