# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 LONG_BODY_R/DOJI_BODY_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别十字孕线(强化反转, 2 根 K 线)
[POS]: harami-cross 的第二层判别式具现; 孕线(harami)的十字极端特例, 比常规孕线更强
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  十字孕线 (Harami Cross) — 强化反转, 连续 2 根 K 线
#  决定性因素 (construction.md §构造要件):
#    1. 既有趋势之后出现 (方向语义 → 必须吃 trend='up' 顶部 / 'down' 底部)
#    2. a: 一根"很长的"趋势实体, 颜色随趋势:
#         up   → 高高的长白(阳)实体; down → 长黑(阴)实体  → body_r >= LONG_BODY_R
#    3. b: 第二根缩为十字线 (开≈收) → body_r < DOJI_BODY_R
#    4. 实体包含: b 的实体整体居于 a 的实体内部 (孕线核心要件)。
#         影线可越界 (即使 b 高/低点超出 a 也无妨), 唯一要求是实体被包进去。
#  与十字星(doji-star)的根本区别:
#    doji-star 是十字实体"跳空"于 a 之外; harami-cross 是十字实体"含纳"于 a 之内。
#    二者方向语义相同(吃 trend), 但相对位置正相反 → 此处判 contain, 非 gap。
#  颜色: 十字开收同价, 实体近乎无色, 不参与判别 (construction §颜色)。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = (candle(x) for x in bars)

    if trend not in ("up", "down"):                         # 方向语义: 无趋势无反转含义
        return False

    long_body = a["body_r"] >= LONG_BODY_R                   # a: 很长的趋势实体
    color_ok  = a["bull"] if trend == "up" else a["bear"]   # a 颜色随趋势 (涨长白/跌长黑)
    is_doji   = b["body_r"] < DOJI_BODY_R                    # b: 缩为十字 (开≈收, 颜色不限)

    a_top, a_bot = max(a["o"], a["c"]), min(a["o"], a["c"])  # a 实体上下沿
    b_top, b_bot = max(b["o"], b["c"]), min(b["o"], b["c"])  # b 实体上下沿
    contain = b_top <= a_top and b_bot >= a_bot              # b 实体含于 a 实体内 (孕线核心)

    return long_body and color_ok and is_doji and contain
