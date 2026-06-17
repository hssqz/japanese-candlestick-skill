# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../formations 的 swing_lows/arc_curvature/near, ../candle 的 candle/trend_before, ../thresholds 的 PB_* 常量
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 识别平底锅底部 (Pan Bottom / 圆形底 + 向上跳空)
[POS]: pan-bottom 的第二层判别式; 长周期"图形相"底部反转, 顶部镜像为 rounding-top
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from formations import swing_highs, swing_lows, near, arc_curvature
from candle import candle, trend_before
from thresholds import (
    PB_MIN_BARS, PB_SWING_K, PB_ARC_MIN, PB_PRETREND_R,
    PB_BASIN_BAND, PB_BASIN_FRAC,
)

# ============================================================================
#  平底锅底部 (Pan Bottom / 圆形底部 + 向上跳空) — 长周期"图形相", 非固定 N 根
#
#  铁律(construction.md §三/§四):
#    [前提] 下降行情末段 —— 左段起点到圆弧谷底有可辨下跌 (跌幅 >= PB_PRETREND_R)。
#    [核心1 圆弧] 收盘价整体呈"向下凹进的碗形" —— arc_curvature(close) >= PB_ARC_MIN。
#                 (中部均价显著低于两端均价 = 凹; 这是区别于 V 形急跌急反的灵魂。)
#    [核心2 跳空] 收尾必须出现"向上的窗口" —— 末根最低 > 前根最高 (last.l > prev.h),
#                 影线互不重叠的真窗口。书: 跳空多小都算, 故只验"有无"不验幅度。
#                 这是平底锅底相对西方"圆形底"的唯一附加项, 缺则不成立。
#    [辅助] 谷序列非 V: 用 swing_lows 佐证最低谷不孤悬于窗口首尾 (碗底在中段)。
#
#  品味自省: 三条主干 = 前置下跌 + 碗形曲率 + 收尾跳空, 各一行布尔, 无嵌套分支。
#    图形识别本是启发式, 不追蜡烛级精确; 跳空那一根是唯一硬"事件", 其余皆轮廓判据。
#    复权敏感(跳空会被后复权抹平), 取数已强制 qfq。
# ============================================================================
def detect(bars, trend=None):
    n = len(bars)
    if n < PB_MIN_BARS:                       # 图形跨度大, 窗口太短无从成弧
        return False

    cs = candle(bars[-1])                      # 末根
    cp = candle(bars[-2])                      # 倒数第二根

    # ── [核心2] 收尾向上跳空: 末根最低 严格高于 前根最高 (真窗口) ──
    if not (cs["l"] > cp["h"]):
        return False

    # ── [核心1] 圆弧: 收盘价整体碗形 (中部低于两端) ──
    #   圆弧只取跳空之前的弧身 (末根是确认跳空, 不计入弧形拟合)。
    arc_bars = bars[:-1]
    if arc_curvature(arc_bars, key="close") < PB_ARC_MIN:
        return False

    # ── [前提] 下降末段: 左段起点 → 弧身最低收盘 的跌幅显著 ──
    closes = [candle(b)["c"] for b in arc_bars]
    start = closes[0]
    bottom = min(closes)
    if start <= 0:
        return False
    drop = (start - bottom) / start
    if drop < PB_PRETREND_R:                   # 没先跌 = 不是底部反转
        return False

    # ── [核心1b 碗 vs V] 碗底须平展: 多根收盘贴底, 而非单点尖底 ──
    #   圆弧的灵魂是"向下凹进的碗", V 形急跌急反不算。碗底平 → 多根贴底带,
    #   V 形尖底只 1 点贴底。用贴底蜡烛占比把两者分开 (曲率符号相同, 无法靠曲率区分)。
    rng = max(closes) - bottom
    if rng <= 0:
        return False
    band = bottom + PB_BASIN_BAND * rng
    basin = sum(1 for c in closes if c <= band)
    if basin / len(closes) < PB_BASIN_FRAC:    # 尖底(V) 贴底蜡烛太少
        return False

    return True
