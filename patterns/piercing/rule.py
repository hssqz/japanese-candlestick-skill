# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的 LONG_BODY_R
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别刺透形态 (Piercing Pattern)
[POS]: piercing 的第二层判别式; 乌云盖顶(dark-cloud-cover)的看涨镜像, 同族异向
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  刺透形态 (Piercing Pattern) — 底部看涨反转, 2 根 K 线
#  铁律(construction.md): 乌云盖顶的精确镜像 (吞没=日全食, 刺透=日偏食)
#    [前提] 下降趋势之后
#    [a] 疲弱长阴: a.bear 且 a.body_r > LONG_BODY_R
#    [b] 阳线低开深刺: b.bull, 低开 b.o < a.l, 收市深刺 a 实体过半 b.c > a.mid,
#        但未完全吞没 b.c < a.o (否则是看涨吞没 = 日全食, 而非刺透 = 日偏食)
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = candle(bars[0]), candle(bars[1])

    # [前提] 下降趋势 (带方向语义的形态必须吃 trend)
    if trend != "down":
        return False

    # [a] 第一根: 疲弱长阴
    if not (a["bear"] and a["body_r"] > LONG_BODY_R):
        return False

    # [b] 第二根: 阳线
    if not b["bull"]:
        return False

    # [b] 向下跳空低开, 开市价跌破第一天最低价
    if not (b["o"] < a["l"]):
        return False

    # [b] 收市深刺入 a 实体过半 (穿过 50% 中点), 但未完全吞没 a 实体
    #     a.mid < b.c < a.o: 下界要求穿透过半, 上界排除日全食(看涨吞没)
    return a["mid"] < b["c"] < a["o"]
