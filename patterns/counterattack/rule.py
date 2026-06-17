# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../candle 的 candle()/trend_before(), ../thresholds 的 LONG_BODY_R/NEAR_EQ
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别反击线形态 (Counterattack Lines)
[POS]: counterattack 的第二层判别式; 看涨(下降市)与看跌(上升市)同族异向, 由 trend 分流
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from candle import candle, trend_before
from thresholds import *

# ============================================================================
#  反击线形态 (Counterattack Lines / 约会线) — 反转形态, 2 根 K 线
#  铁律(construction.md):
#    [核心] 两根颜色相反 + 两根收市价"几乎相等" abs(a.c-b.c)/a.c < NEAR_EQ
#    [前提] 方向由 trend 决定:
#      看涨(trend=down): a 长黑 → b 白; b 急剧低开(跳空 b.o<a.l)后反攻回到 a.c
#      看跌(trend=up):   a 长白 → b 黑; b 强劲高开(跳空 b.o>a.h)后反击回到 a.c
#    [辨析] 第二根仅"回到前收"而非穿入前一实体 —— 这正是它弱于刺透/乌云之处:
#      看涨: b.c ≈ a.c, 不深刺入 a 黑实体 (否则成刺透)
#      看跌: b.c ≈ a.c, 不下穿入 a 白实体 (否则成乌云盖顶)
#      由"收市价≈前收"这一硬约束天然保证, 无需额外分支。
#
#  品味自省: 看涨/看跌唯一差异是 (颜色顺序, 跳空方向), 两者关于 trend 镜像。
#  用一张 (need_a_bull, gap) 表把两个方向折成同一条判别链, 消除 if/else 双写。
# ============================================================================

# trend → (第一根应为阳线?, 第二根开市相对第一根的跳空方向)
#   down → 看涨: a 阴(need_a_bull=False), b 向下跳空(gap=-1, 要求 b.o<a.l)
#   up   → 看跌: a 阳(need_a_bull=True),  b 向上跳空(gap=+1, 要求 b.o>a.h)
_DIR = {"down": (False, -1), "up": (True, +1)}


def detect(bars, trend=None):
    if len(bars) != 2:
        return False
    a, b = candle(bars[0]), candle(bars[1])

    spec = _DIR.get(trend)
    if spec is None:                       # flat / None: 反转形态无语境, 不成立
        return False
    need_a_bull, gap = spec

    # [a] 第一根长实体, 颜色顺应既有趋势 (下降市长黑 / 上升市长白)
    if a["body_r"] <= LONG_BODY_R:
        return False
    if a["bull"] != need_a_bull:
        return False

    # [b] 第二根颜色必须与第一根相反 (反击 = 颜色对调, 定义硬条件)
    if b["bull"] == a["bull"]:
        return False

    # [b] 开市急剧跳空: 看涨向下跌破 a.l, 看跌向上越过 a.h
    if gap < 0 and not (b["o"] < a["l"]):
        return False
    if gap > 0 and not (b["o"] > a["h"]):
        return False

    # [核心] 两根收市价几乎相等 (反攻/反击恰好回到前一收市价)
    if a["c"] <= 0:
        return False
    return abs(a["c"] - b["c"]) / a["c"] < NEAR_EQ
