# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds (本形态不需阈值常量, 仅遵约定 import)
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别上升窗口 (Rising Window)
[POS]: rising-window 的第二层判别式; 持续形态, 下降市镜像版为 falling-window
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  上升窗口 (Rising Window / 向上的窗口) — 持续形态, 2 根 K 线
#  铁律(construction.md):
#    [核心] 影线之间存在向上缺口: b 的最低点 > a 的最高点 (b.l > a.h)。
#           判据落在影线(high/low)而非实体 —— 实体缺口再大, 影线一旦重叠即不成立。
#    [前提] 持续性信号, 必须出现在上升趋势中 (trend=up)。
#    [无关项] 颜色/实体大小/窗口尺寸 一律不作要求 —— 窗口本身才是唯一信息源。
#
#  品味自省: 整个形态坍缩成一条不等式 b.l > a.h, 无特殊分支。
#    趋势前提是唯一守门, 复权敏感(缺口会被后复权抹平), 取数已强制 qfq。
# ============================================================================
def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    if trend != "up":                      # 持续形态: 脱离上升语境则缺口无意义
        return False
    a, b = candle(bars[0]), candle(bars[1])
    # [核心] 影线互不重叠的向上跳空: 后一根最低 严格高于 前一根最高
    return b["l"] > a["h"]
