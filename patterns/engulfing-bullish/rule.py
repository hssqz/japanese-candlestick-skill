# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的常量 (DOJI_BODY_R 启用十字例外)
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别看涨吞没 (Bullish Engulfing)
[POS]: engulfing-bullish 的第二层判别式; 看跌吞没(engulfing-bearish)的看涨镜像, 同族异向
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  看涨吞没 (Bullish Engulfing) — 底部看涨反转, 2 根 K 线 (绰号"抱线形态")
#  铁律(construction.md):
#    [前提] 下降趋势之后 (底部反转的必要前提)
#    [a] 第一根阴(黑): a.bear           (例外: a 可为十字线, 见原书第3条)
#    [b] 第二根阳(白): b.bull, 颜色相反
#    [吞没] b 的实体完全覆盖 a 的实体: b.o < a.c 且 b.c > a.o
#           (只论实体, 不要求吞没上下影线)
#  与刺透线之别: 刺透是"日偏食"(仅穿过半), 吞没是"日全食"(实体全包)。
#  十字例外: a 退化为十字线(开≈收)时, o/c 近乎同点, 用 <= 让吞没关系自然包含。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = candle(bars[0]), candle(bars[1])

    # [前提] 下降趋势 (带方向语义的形态必须吃 trend)
    if trend != "down":
        return False

    # [a] 第一根: 黑色(阴)实体, 或十字线(原书第3条例外)
    if not (a["bear"] or a["body_r"] <= DOJI_BODY_R):
        return False

    # [b] 第二根: 白色(阳)实体 (与 a 颜色相反; 十字例外下 b 仍须坚挺阳线)
    if not b["bull"]:
        return False

    # [吞没] 第二根白色实体完全覆盖第一根实体:
    #   开市低于 a 收市 (b.o <= a.c) 且 收市高于 a 开市 (b.c >= a.o)
    #   <= 而非 < : 容纳 a 为十字线时 o≈c 的退化, 仍要求 b 实体严格大于 a
    return b["o"] <= a["c"] and b["c"] >= a["o"] and b["body"] > a["body"]
