# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), 依赖 ../thresholds 的 DOJI_BODY_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别三星(极罕见反转, 3 根十字线)
[POS]: tri-star 的第二层判别式具现; doji-star 的三线极致版 (三连十字 + 中峰/中谷)
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  三星 (Tri-star) — 极其罕见的反转, 连续 3 根十字线
#  决定性因素 (construction.md §构造要件):
#    1. 既有趋势之后出现 (方向语义 → up 顶部 / down 底部, 互为镜像)
#    2. 三根**全为十字线** (开≈收) → 三者 body_r 均 < DOJI_BODY_R
#    3. 中间一根相对突出, 类比头肩顶之"头":
#         up   顶部 → 中间十字位于新高: 中峰高于左右两肩
#         down 底部 → 中间十字位于新低: 中谷低于左右两肩
#  位置基准: 用十字实体中心 (candle.mid=(o+c)/2)。十字 o≈c, mid 即那根
#            "十字横线"的价格水平, 是衡量高低最稳的标尺 (影线易受噪声干扰)。
#  颜色: 十字开收同价, 实体近乎无色, 不参与判别 (construction §颜色)。
#  容差: 原文只定性"中间高于前后", 无量化高出幅度 → 用严格 > 即可,
#        三连十字本就极罕见, 无须再叠加魔数收窄。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 3:
        return False
    a, b, c = (candle(x) for x in bars)

    if trend not in ("up", "down"):                         # 方向语义: 无趋势无反转含义
        return False

    all_doji = (a["body_r"] < DOJI_BODY_R
                and b["body_r"] < DOJI_BODY_R
                and c["body_r"] < DOJI_BODY_R)              # 三根全十字
    if not all_doji:
        return False

    if trend == "up":                                       # 顶部: 中峰 (头高于双肩)
        return b["mid"] > a["mid"] and b["mid"] > c["mid"]
    else:                                                   # 底部: 中谷 (镜像)
        return b["mid"] < a["mid"] and b["mid"] < c["mid"]
