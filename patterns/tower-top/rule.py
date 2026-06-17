# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../formations 的 swing_highs/swing_lows/near/arc_curvature, 依赖 ../candle 的 candle/trend_before,
         依赖 ../thresholds 的 TT_* 阈值组
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 判定一段长窗口内是否成形「顶部 V 形反转」
[POS]: tower-top 的第二层产物(图形相); 非峰计数型, 用「实体长度轮廓 + 拱形峰顶」底座表达
       「左塔长白 - 中段小实体过渡区 - 右塔长黑」, 底部 V 形反转的上下镜像; 区别于固定 N 根蜡烛 rule
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from formations import swing_highs, swing_lows, near, arc_curvature
from candle import candle, trend_before
import thresholds as T


# ============================================================================
#  顶部 V 形反转 = 底部 V 形反转的上下镜像。图形相, 非固定根, 非峰计数。判别落在「实体轮廓」层面:
#    1) 前期上涨    : 左塔之前为可辨上涨 (顶部反转语境前提)
#    2) 左塔长白    : 窗口左半须有一根「长白实体」(多方最后冲锋, 筑左塔)
#    3) 右塔长黑    : 左塔之后须有一根「长黑实体」, 且靠近窗口末端 (空方夺权, 完成形态)
#       完成后若收盘重新收回到右塔开盘附近, 则右塔被否决, 非已完成反转
#    4) 中段过渡    : 两塔之间 >= TT_BASIN_MIN 根小实体 (放缓上涨步调, 多空胶着)
#    5) 中间凸起    : 中段不低踞于两塔实体高之下 + 整窗收盘拱形曲率为负 (双塔凸顶轮廓)
#  「长」= 相对全幅(body_r) 与相对窗口中位数(abs) 双判, 排除整体小幅震荡误判长塔。
#  诚实: 图形识别是启发式, 不追求蜡烛级精确; 「不需跳空」是塔形与圆形顶的区别,
#        此处不强制跳空亦不禁止, 由拱形/实体轮廓承担鉴别, 跳空与否交 signal 层语义。
# ============================================================================
def _up_into(closes, left_i, trend):
    """左塔之前是否为可辨上涨 (顶部反转语境前提)。
    显式 trend 优先; 否则测「左塔前一段」的斜率, 而非整窗 —— 使判别不随窗口长度漂移。"""
    if trend == "up":
        return True
    if trend in ("down", "flat"):
        return False
    if left_i < T.TT_LEAD_MIN:
        return False
    # 取左塔前最多 TREND_N 根作引导段, 末点定在左塔处
    return trend_before(closes, left_i, n=min(T.TREND_N, left_i), slope_th=T.TREND_SLOPE) == "up"


def _median(xs):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return 0.0
    m = n // 2
    return s[m] if n % 2 else (s[m - 1] + s[m]) / 2.0


def _long_white(cd, body_med):
    """长白塔身: 阳线 + 实体占全幅显著 + 实体绝对量显著高于窗口中位。"""
    return (cd["bull"]
            and cd["body_r"] >= T.TT_LONG_BODY_R
            and cd["body"] >= body_med * T.TT_LONG_ABS_K
            and cd["body"] >= max(cd["o"], cd["c"]) * T.TT_LONG_PRICE_R)


def _long_black(cd, body_med):
    """长黑塔身: 阴线 + 实体占全幅显著 + 实体绝对量显著高于窗口中位。"""
    return (cd["bear"]
            and cd["body_r"] >= T.TT_LONG_BODY_R
            and cd["body"] >= body_med * T.TT_LONG_ABS_K
            and cd["body"] >= max(cd["o"], cd["c"]) * T.TT_LONG_PRICE_R)


def detect(bars, trend=None):
    """bars: 一段较长窗口(30~60 根 OHLC dict)。判定窗口内是否成形顶部 V 形反转(末端完成)。"""
    n = len(bars)
    if n < T.TT_MIN_BARS:
        return False

    cds = [candle(b) for b in bars]
    body_med = _median([c["body"] for c in cds])
    if body_med <= 0:
        return False
    closes = [c["c"] for c in cds]

    # —— 锚: 右塔长黑, 靠近窗口末端 = 形态在末端完成 (尾部留白不超过窗口的 1/4) ——
    right_i = None
    for i in range(n - 1, T.TT_LEAD_MIN, -1):
        if (n - 1 - i) > n // 4:
            continue
        if _long_black(cds[i], body_med):
            right_i = i
            break
    if right_i is None:
        return False

    # —— 左塔长白: 仅在右塔之前「过渡区跨度内」搜索 (形态须局部化, 不跨整窗) ——
    lo_bound = max(0, right_i - 1 - T.TT_BASIN_MAX)
    left_i = None
    for i in range(right_i - 1 - T.TT_BASIN_MIN, lo_bound - 1, -1):
        if _long_white(cds[i], body_med):
            left_i = i
            break
    if left_i is None:
        return False

    # —— 要件1: 左塔之前为可辨上涨 (顶部反转语境前提) ——
    if not _up_into(closes, left_i, trend):
        return False

    # —— 要件4: 中段过渡 = 两塔之间 >= TT_BASIN_MIN 根小实体, 且不混入新长塔 ——
    mid = cds[left_i + 1:right_i]
    if not (T.TT_BASIN_MIN <= len(mid) <= T.TT_BASIN_MAX):
        return False
    small = [c for c in mid if c["body_r"] <= T.TT_SMALL_BODY_R]
    if len(small) < T.TT_BASIN_MIN:
        return False
    # 中段不得混入新的长塔 (否则是多塔/上涨中继, 非单一双塔凸顶)
    if any(_long_white(c, body_med) or _long_black(c, body_med) for c in mid):
        return False

    # —— 要件5a: 中间凸起 — 中段不得低踞于两塔实体顶之下 (峰顶须坐落塔顶附近或更高) ——
    #   顶部 V 形反转: 左长白收在顶、右长黑开在顶, 中段小实体在此塔顶水平胶着 => 中段高点 >= 塔顶(容差内).
    #   反例(basin_not_convex): 小实体悬在塔身低处 => 中段高点远低于塔顶 => 拒。
    mid_high = max(c["h"] for c in mid)
    left_body_high = max(cds[left_i]["o"], cds[left_i]["c"])
    right_body_high = max(cds[right_i]["o"], cds[right_i]["c"])
    tower_body_high = max(left_body_high, right_body_high)
    if mid_high < tower_body_high * (1 - T.TT_PEAK_TOL):
        return False

    # —— 要件5b: 塔形区收盘拱形 (中部高于两端 = 凸顶双塔轮廓) ——
    #   只测「左塔→右塔」形态区, 不含上涨引导段; 否则长引导段把整窗压成单调上行,
    #   拱形被引导段淹没 (引导段是语境前提, 已由 _up_into 单独承担)。
    #   arc_curvature: >0 碗形(底), <0 拱形(顶); 顶部 V 形反转须 <= -TT_ARC_MIN。
    span = bars[left_i:right_i + 1]
    if arc_curvature(span) > -T.TT_ARC_MIN:
        return False

    # —— 要件3': 右塔确认下行 — 右塔收市须跌离中段凸顶 (空方夺权, 完成反转) ——
    if cds[right_i]["c"] >= mid_high:
        return False
    post = cds[right_i + 1:]
    if post and max(c["c"] for c in post) >= cds[right_i]["o"] * (1 - T.TT_POST_RECLAIM_TOL):
        return False

    return True
