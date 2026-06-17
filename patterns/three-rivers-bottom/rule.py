# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../formations 的 swing_highs/swing_lows/near, 依赖 ../candle 的 candle/trend_before,
         依赖 ../thresholds 的 TRB_* 阈值组
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 判定一段长窗口内是否成形「三川底部形态」
[POS]: three-rivers-bottom 的第二层产物(图形相); 区别于固定 N 根蜡烛 rule, 用峰谷底座表达
       「三度向下试探同一底部水平」= 恰 3 个近似等深 swing_lows + 前期下跌 + 末谷后反弹/突破倾向
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from formations import swing_highs, swing_lows, near, arc_curvature
from candle import candle, trend_before
import thresholds as T


# ============================================================================
#  三川底 = 三山顶的镜像底。图形相, 非固定根。判别落在「摆动谷」层面:
#    1) 前期下跌    : 窗口前段须处于下行/低价区 (底部反转的语境前提)
#    2) 恰三个谷    : 三度向下试探 → 显著 swing_lows 计数 == 3
#    3) 三谷近等深  : 三个谷价近似同一底部水平 (标准型; 容差 near)
#    4) 谷间有反弹  : 相邻谷之间须存在 swing_high (隔出三条"川", 而非一路阴跌)
#    5) 末端转强    : 第三谷 >= 整窗最深谷 (未创新低) 且窗口尾段已离开谷底 (向上突破倾向)
#  诚实: 图形识别是启发式, 不追求蜡烛级精确; 倒三尊变体(中谷最低)不在此 detect 收口,
#        本函数收口"标准三川底"(三谷近等深), 变体留作 signal 层语义。
# ============================================================================
def _is_downtrend_lead(bars, trend):
    """窗口前段是否处于下行/低位 (底部反转语境前提)。"""
    if trend in ("up", "flat"):
        return False
    if trend == "down":
        return True
    # trend 未给: 用前段 vs 后段重心, 或前段斜率推断
    closes = [candle(b)["c"] for b in bars]
    lead_end = max(T.TREND_N, len(closes) // 3)
    return trend_before(closes, lead_end, n=T.TREND_N, slope_th=T.TREND_SLOPE) == "down"


def detect(bars, trend=None):
    """bars: 一段较长窗口(30~60 根 OHLC dict)。判定窗口内是否成形三川底。"""
    n = len(bars)
    if n < T.TRB_MIN_BARS:
        return False

    lows = swing_lows(bars, k=T.TRB_SWING_K)
    highs = swing_highs(bars, k=T.TRB_SWING_K)

    # —— 要件2: 三度试探 → 恰三个显著谷 ——
    if len(lows) != 3:
        return False

    (i0, p0), (i1, p1), (i2, p2) = lows
    valley_prices = [p0, p1, p2]

    # —— 要件3: 三谷近似同一底部水平 (两两 near, 标准三川底) ——
    if not (near(p0, p1, T.TRB_LEVEL_TOL) and
            near(p1, p2, T.TRB_LEVEL_TOL) and
            near(p0, p2, T.TRB_LEVEL_TOL)):
        return False

    # —— 要件4: 谷间须有反弹隔出三条"川" (谷0-谷1 之间、谷1-谷2 之间各 >=1 个 swing_high) ——
    h_between_01 = any(i0 < hi < i1 for hi, _ in highs)
    h_between_12 = any(i1 < hi < i2 for hi, _ in highs)
    if not (h_between_01 and h_between_12):
        return False

    # —— 反弹幅度: 谷间高点须显著高于谷底, 否则只是抖动不算"试探-反弹" ——
    bench = min(valley_prices)
    rebound_ok = False
    for hi, hp in highs:
        if i0 < hi < i2 and (hp - bench) / max(bench, 1e-9) >= T.TRB_REBOUND_R:
            rebound_ok = True
            break
    if not rebound_ok:
        return False

    # —— 要件1: 前期下跌 / 低价区语境 ——
    if not _is_downtrend_lead(bars, trend):
        return False

    # —— 要件5: 末端转强 (第三谷之后尾段收盘须抬离底部水平, 向上突破倾向) ——
    tail_closes = [candle(b)["c"] for b in bars[i2 + 1:]]
    if not tail_closes:
        return False
    tail_max = max(tail_closes)
    if (tail_max - bench) / max(bench, 1e-9) < T.TRB_BREAKOUT_R:
        return False

    return True
