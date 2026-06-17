# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../formations 的 swing_highs/swing_lows/near/arc_curvature, ../candle 的 candle/trend_before, ../thresholds 的 RT_* 常量
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别圆形顶 (Rounding Top / 饺子顶)
[POS]: rounding-top 的第二层判别式; 长周期"图形相"顶部反转, 底部镜像为 pan-bottom
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from formations import swing_highs, swing_lows, near, arc_curvature
from candle import candle, trend_before
from thresholds import (
    RT_MIN_BARS, RT_ARC_MIN, RT_SMALL_BODY_R, RT_SMALL_FRAC,
    RT_GAP_MIN, RT_PRETREND_R,
)

# ============================================================================
#  圆形顶 (Rounding Top / 饺子顶) — 长周期"图形相", 非固定 N 根 (construction.md §二)
#
#  铁律(construction.md 构造要件表):
#    [前提] 上升行情中 —— 左段起点到圆弧最高收盘有可辨上涨 (涨幅 >= RT_PRETREND_R)。
#    [核心1 圆弧] 收盘价整体呈"向上凸起的拱形" —— arc_curvature(close) <= -RT_ARC_MIN。
#                 (中部均价显著高于两端均价 = 凸; 高点从更高→相同→更低, 上升节奏松弛。)
#    [核心2 小实体] 圆弧主体多由"较小的实体"构成 —— 小实体占比 >= RT_SMALL_FRAC。
#    [核心3 跳空] 收尾必须出现"向下的窗口" —— 末根最高 < 前根最低 (last.h < prev.l),
#                 影线互不重叠的真窗口。书: 跳空多小都算, 故只验"有无"不验幅度。
#                 这是日本圆形顶相对西方"圆形顶"的唯一附加项, 缺则不成立。
#
#  品味自省: 主干 = 前置上涨 + 拱形曲率 + 多小实体 + 收尾跳空, 各一行布尔, 无嵌套。
#    与 pan-bottom 严格上下镜像: 凹↔凸 / 向上跳空↔向下跳空 / 先跌↔先涨。
#    图形识别本是启发式, 不追蜡烛级精确; 跳空那一根是唯一硬"事件", 余皆轮廓判据。
#    复权敏感(跳空会被后复权抹平), 取数已强制 qfq。
# ============================================================================
def detect(bars, trend=None):
    n = len(bars)
    if n < RT_MIN_BARS:                        # 图形跨度大, 窗口太短无从成弧
        return False

    cs = candle(bars[-1])                       # 末根
    cp = candle(bars[-2])                       # 倒数第二根

    # ── [核心3] 收尾向下跳空: 末根最高 严格低于 前根最低 (真窗口) ──
    if not (cs["h"] < cp["l"]):
        return False
    gap = (cp["l"] - cs["h"]) / cp["l"] if cp["l"] else 0.0
    if gap < RT_GAP_MIN:                        # 缺口须 > 0 (书: 不论多小, 但须确有窗口)
        return False

    # ── 圆弧只取跳空之前的弧身 (末根是确认跳空, 不计入弧形拟合) ──
    arc_bars = bars[:-1]

    # ── [核心1] 圆弧: 收盘价整体拱形 (中部高于两端) ──
    if arc_curvature(arc_bars, key="close") > -RT_ARC_MIN:
        return False

    # ── [核心2] 弧身多由小实体构成 ──
    small = sum(1 for b in arc_bars if candle(b)["body_r"] <= RT_SMALL_BODY_R)
    if small < RT_SMALL_FRAC * len(arc_bars):
        return False

    # ── [前提] 上升末段: 左段起点 → 弧身最高收盘 的涨幅显著 ──
    closes = [candle(b)["c"] for b in arc_bars]
    start = closes[0]
    top = max(closes)
    if start <= 0:
        return False
    rise = (top - start) / start
    if rise < RT_PRETREND_R:                    # 没先涨 = 不是顶部反转
        return False

    return True
