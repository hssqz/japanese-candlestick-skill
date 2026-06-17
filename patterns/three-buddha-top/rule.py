# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../formations 的 swing_highs/swing_lows/near/arc_curvature, 依赖 ../candle 的 candle/trend_before,
         依赖 ../thresholds 的 TBT_* / TM_* 阈值
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 判定长窗口内是否成形"三尊顶"图形
[POS]: three-buddha-top 的第二层判别式 (图形相, 峰谷底座); 是 three-mountains 的特例 (+ 中峰最高/头肩约束),
       与兄弟 inverse-three-buddha (倒三尊底) 上下对称
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from formations import swing_highs, swing_lows, near, arc_curvature  # noqa: E402
from candle import candle, trend_before                              # noqa: E402
from thresholds import (                                             # noqa: E402
    TBT_SWING_K, TBT_SHOULDER_TOL, TBT_HEAD_MARGIN,
    TM_VALLEY_DROP, TM_PRETREND_R, TM_CONFIRM_R,
)


# ============================================================================
#  三尊顶 (Three Buddha Top) = 三山顶 + "中峰最高"
#  图形相: 不数固定 N 根蜡烛, 在 swing point 层面表达。
#  硬要件 (construction.md §二):
#    1. 恰 3 个显著波峰 (左肩 / 头 / 右肩)
#    2. 中峰(头)显著高于两肩      ← 区分三尊顶 vs 三山顶(三峰等高) 的唯一硬指标
#    3. 两肩彼此近似 (头肩对称)
#    4. 峰间有真回撤 (颈线波谷)    ← 排除平台三尖刺
#    5. 坐落于前置上升趋势之后     ← 顶部反转过程
#    6. 末峰后已回落 (看跌确认代理) ← 形态在窗口末端完成
# ============================================================================
def detect(bars, trend=None):
    if not bars or len(bars) < 5 * TBT_SWING_K:
        return False

    highs = swing_highs(bars, k=TBT_SWING_K)
    lows = swing_lows(bars, k=TBT_SWING_K)

    # 要件1: 恰 3 个显著波峰 (图形相核心, 不多不少)
    if len(highs) != 3:
        return False

    (i1, p1), (i2, p2), (i3, p3) = highs  # 左肩 / 头 / 右肩 (按下标升序)
    left_sh, head, right_sh = p1, p2, p3

    # 要件2: 头显著高于两肩 (中峰最高) —— 三尊顶之魂
    higher_shoulder = max(left_sh, right_sh)
    if head < higher_shoulder * (1.0 + TBT_HEAD_MARGIN):
        return False

    # 要件3: 两肩彼此近似 (头肩对称)
    if not near(left_sh, right_sh, tol=TBT_SHOULDER_TOL):
        return False

    # 要件4: 峰间有真回撤 (颈线波谷) —— 两段相邻峰之间各须有一个明显低谷
    if not _valley_between(lows, bars, i1, i2):
        return False
    if not _valley_between(lows, bars, i2, i3):
        return False

    # 要件5: 前置上升趋势 (顶部反转过程)。trend 显式传入则尊重之, 否则自测。
    if trend is not None:
        if trend != "up":
            return False
    else:
        closes = [candle(b)["c"] for b in bars]
        start = min(closes[:i1 + 1])
        if start <= 0 or (left_sh - start) / start < TM_PRETREND_R:
            return False

    # 要件6: 末峰后已回落 (看跌确认代理, 形态在窗口末端完成)
    last_close = candle(bars[-1])["c"]
    if (head - last_close) / head < TM_CONFIRM_R:
        return False

    return True


# ----------------------------------------------------------------------------
#  相邻两峰之间是否存在"真回撤"低谷: 谷价 <= 两峰均值 * (1 - TM_VALLEY_DROP)
#  优先用 swing_lows 的显著谷; 退化时(谷不显著未被 k 捕获)用区间最低价兜底。
# ----------------------------------------------------------------------------
def _valley_between(lows, bars, ia, ib):
    peak_avg = (candle(bars[ia])["h"] + candle(bars[ib])["h"]) / 2.0
    inner = [pr for (idx, pr) in lows if ia < idx < ib]
    if not inner:
        seg = [candle(b)["l"] for b in bars[ia + 1:ib]]
        if not seg:
            return False
        inner = [min(seg)]
    return min(inner) <= peak_avg * (1.0 - TM_VALLEY_DROP)


if __name__ == "__main__":
    print("three-buddha-top rule.py — import detect(bars, trend=None) -> bool")
