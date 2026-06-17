# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../formations 的 swing_highs/swing_lows/near/arc_curvature, 依赖 ../candle 的 candle/trend_before, 依赖 ../thresholds 的 TM_* 常量
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 在长窗口内识别三山顶 (Three Mountains Top)
[POS]: three-mountains 的第二层判别式具现; 图形相形态, 用峰谷底座(formations), 非 candle.py 固定窗口
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from formations import swing_highs, swing_lows, near, arc_curvature
from candle import candle, trend_before
from thresholds import *


# ============================================================================
#  三山顶 (Three Mountains Top) — 长周期顶部反转图形 (construction.md §二)
#  这是"图形相"而非固定 N 根蜡烛: 用摆动高点(swing_high)做底座, 表达"三座山"。
#
#  决定性要件 (construction.md 构造要件表):
#    1. 趋势前提: 长期上升后形成于高价位 (顶部反转)
#         → 窗口起点到第一峰须有可辨上涨 (TM_PRETREND_R)
#    2. 峰数: 恰 3 个显著波峰 (三座"山") → swing_highs(k=TM_SWING_K) 恰 3 个
#    3. 峰高关系: 三峰大致同一水平, 不严求等高 (TM_LEVEL_TOL)
#       但三峰都必须位于窗口高价区, 避免把大顶后的 lower-high 反弹误作三山
#    4. 峰间回撤: 三次"从高价位回落"→ 相邻峰间须有真山谷 (TM_VALLEY_DROP)
#    5. 末峰确认: 最后一座山顶出现看跌信号 → 代理为窗口末端自第三峰回落
#         (TM_CONFIRM_R); 诚实: 不强求具体看跌蜡烛形态, 以"实际回落"量化确认
#
#  诚实声明: 图形识别是启发式, 不追求蜡烛级精确。swing 计数对 k 敏感,
#            "大致同高"是主观判断, 此处以相对容差落地, 边界处必有取舍。
# ============================================================================
def detect(bars, trend=None):
    n = len(bars)
    if n < 2 * TM_SWING_K + 3:                  # 窗口太短装不下三峰两谷
        return False

    highs = swing_highs(bars, k=TM_SWING_K)     # [(idx, price), ...]

    # ── 要件 2: 恰三座山 (三个显著波峰) ──
    if len(highs) != 3:
        return False

    (i1, p1), (i2, p2), (i3, p3) = highs
    peaks = [p1, p2, p3]
    peak_avg = sum(peaks) / 3.0

    # ── 要件 3: 三峰大致同一水平 (任意两峰相对差 <= TM_LEVEL_TOL) ──
    level_ok = (near(p1, p2, TM_LEVEL_TOL)
                and near(p2, p3, TM_LEVEL_TOL)
                and near(p1, p3, TM_LEVEL_TOL))
    if not level_ok:
        return False

    # ── 要件 3b: 三峰必须都在窗口高价区, 才是"同一高价位"的三次失败 ──
    window_high = max(_series_high(bars))
    high_floor = window_high * (1.0 - TM_HIGH_ZONE_R)
    if min(peaks) < high_floor:
        return False

    # ── 要件 4: 峰间须有真回撤 (两道山谷, 各 <= 峰均值*(1-drop)) ──
    lows = _series_low(bars)
    valley12 = min(lows[i1:i2 + 1])
    valley23 = min(lows[i2:i3 + 1])
    floor = peak_avg * (1.0 - TM_VALLEY_DROP)
    if not (valley12 <= floor and valley23 <= floor):
        return False

    # ── 要件 1: 长期上升后 (窗口起点 -> 第一峰 有可辨上涨) ──
    start_low = min(lows[:i1 + 1])
    if start_low <= 0:
        return False
    pretrend = (p1 - start_low) / start_low
    if pretrend < TM_PRETREND_R:
        return False

    # ── 要件 5: 末峰看跌确认 (窗口末端收市自第三峰回落 >= TM_CONFIRM_R) ──
    last_close = candle(bars[-1])["c"]
    fall_from_peak3 = (p3 - last_close) / p3
    if fall_from_peak3 < TM_CONFIRM_R:
        return False

    return True


def _series_low(bars):
    """取 low 列 (兼容 dict / 数字 / 对象), 与 formations._series 同源逻辑。"""
    out = []
    for b in bars:
        if isinstance(b, (int, float)):
            out.append(float(b))
        elif isinstance(b, dict):
            out.append(float(b.get("low", b.get("l", b.get("close")))))
        else:
            out.append(float(getattr(b, "low")))
    return out


def _series_high(bars):
    """取 high 列 (兼容 dict / 数字 / 对象), 与 _series_low 对称。"""
    out = []
    for b in bars:
        if isinstance(b, (int, float)):
            out.append(float(b))
        elif isinstance(b, dict):
            out.append(float(b.get("high", b.get("h", b.get("close")))))
        else:
            out.append(float(getattr(b, "high")))
    return out
