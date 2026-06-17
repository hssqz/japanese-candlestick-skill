# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../formations 的 swing_highs/swing_lows/near/arc_curvature, 依赖 ../candle 的 candle/trend_before,
         依赖 ../thresholds 的 TB_* 阈值组
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool, 判定一段长窗口内是否成形「底部 V 形反转」
[POS]: tower-bottom 的第二层产物(图形相); 非峰计数型, 用「实体长度轮廓 + 碗形谷底」底座表达
       「左塔长黑 - 中段小实体洼地 - 右塔长白」, 顶部 V 形反转的镜像; 区别于固定 N 根蜡烛 rule
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from formations import swing_highs, swing_lows, near, arc_curvature
from candle import candle, trend_before
import thresholds as T


# ============================================================================
#  底部 V 形反转 = 顶部 V 形反转的镜像。图形相, 非固定根, 非峰计数。判别落在「实体轮廓」层面:
#    1) 前期下跌    : 窗口处于下行/低价区 (底部反转语境前提)
#    2) 左塔长黑    : 窗口左半须有一根「长黑实体」(空方最后倾泻, 筑左塔)
#    3) 右塔强长白  : 左塔之后须有一根「强长白实体」, 且靠近窗口末端 (多方夺权, 完成形态)
#       右塔收盘须收回左塔收盘位, 否则只是弱反弹, 非底部反转完成。
#       右塔高点不能贴近整窗最高点, 否则更像低位起涨后的末端冲高。
#       完成后若收盘重新跌回右塔开盘附近, 则右塔被否决, 非已完成反转
#    4) 中段洼地    : 两塔之间 >= TB_BASIN_MIN 根小实体 (缓和看跌气氛, 多空胶着)
#    5) 中间凹陷    : 中段最低价低于两塔实体低点 + 整窗收盘碗形曲率为正 (双塔凹底轮廓)
#  「长」= 相对全幅(body_r) 与相对窗口中位数(abs) 双判, 排除整体小幅震荡误判长塔。
#  诚实: 图形识别是启发式, 不追求蜡烛级精确; 「不需跳空」是塔形与平底锅的区别,
#        此处不强制跳空亦不禁止, 由碗形/实体轮廓承担鉴别, 跳空与否交 signal 层语义。
# ============================================================================
def _down_into(closes, left_i, trend):
    """左塔之前是否为可辨下跌 (底部反转语境前提)。
    显式 trend 优先; 否则测「左塔前一段」的斜率, 而非整窗 —— 使判别不随窗口长度漂移。"""
    if trend == "down":
        return True
    if trend in ("up", "flat"):
        return False
    if left_i < T.TB_LEAD_MIN:
        return False
    # 取左塔前最多 TREND_N 根作引导段, 末点定在左塔处
    return trend_before(closes, left_i, n=min(T.TREND_N, left_i), slope_th=T.TREND_SLOPE) == "down"


def _median(xs):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return 0.0
    m = n // 2
    return s[m] if n % 2 else (s[m - 1] + s[m]) / 2.0


def _long_black(cd, body_med):
    """长黑塔身: 阴线 + 实体占全幅显著 + 实体绝对量显著高于窗口中位。"""
    return (cd["bear"]
            and cd["body_r"] >= T.TB_LONG_BODY_R
            and cd["body"] >= body_med * T.TB_LONG_ABS_K
            and cd["body"] >= max(cd["o"], cd["c"]) * T.TB_LONG_PRICE_R)


def _long_white(cd, body_med):
    """长白塔身: 阳线 + 实体占全幅显著 + 实体绝对量显著高于窗口中位。"""
    return (cd["bull"]
            and cd["body_r"] >= T.TB_LONG_BODY_R
            and cd["body"] >= body_med * T.TB_LONG_ABS_K
            and cd["body"] >= max(cd["o"], cd["c"]) * T.TB_LONG_PRICE_R)


def _right_tower_white(cd, body_med):
    """右塔确认: 完成反转的一侧必须是强长白, 比泛化长塔更严格。"""
    return _long_white(cd, body_med) and cd["body_r"] >= T.TB_RIGHT_BODY_R


def detect(bars, trend=None):
    """bars: 一段较长窗口(30~60 根 OHLC dict)。判定窗口内是否成形底部 V 形反转(末端完成)。"""
    n = len(bars)
    if n < T.TB_MIN_BARS:
        return False

    cds = [candle(b) for b in bars]
    body_med = _median([c["body"] for c in cds])
    if body_med <= 0:
        return False
    closes = [c["c"] for c in cds]

    # —— 锚: 右塔长白, 靠近窗口末端 = 形态在末端完成 (尾部留白不超过窗口的 1/4) ——
    right_i = None
    for i in range(n - 1, T.TB_LEAD_MIN, -1):
        if (n - 1 - i) > n // 4:
            continue
        if _right_tower_white(cds[i], body_med):
            right_i = i
            break
    if right_i is None:
        return False
    if cds[right_i]["h"] >= max(c["h"] for c in cds) * (1 - T.TB_RIGHT_HIGH_HEADROOM_R):
        return False

    # —— 左塔长黑: 仅在右塔之前「洼地跨度内」搜索 (形态须局部化, 不跨整窗) ——
    lo_bound = max(0, right_i - 1 - T.TB_BASIN_MAX)
    left_i = None
    for i in range(right_i - 1 - T.TB_BASIN_MIN, lo_bound - 1, -1):
        if _long_black(cds[i], body_med):
            left_i = i
            break
    if left_i is None:
        return False

    # —— 要件1: 左塔之前为可辨下跌 (底部反转语境前提) ——
    if not _down_into(closes, left_i, trend):
        return False

    # —— 要件3a: 右塔须收复左塔收盘位, 否则只是洼地中的弱反弹 ——
    if cds[right_i]["c"] <= cds[left_i]["c"] * (1 + T.TB_RIGHT_RECLAIM_R):
        return False

    # —— 要件4: 中段洼地 = 两塔之间 >= TB_BASIN_MIN 根小实体, 且不混入新长塔 ——
    mid = cds[left_i + 1:right_i]
    if not (T.TB_BASIN_MIN <= len(mid) <= T.TB_BASIN_MAX):
        return False
    small = [c for c in mid if c["body_r"] <= T.TB_SMALL_BODY_R]
    if len(small) < T.TB_BASIN_MIN:
        return False
    # 中段不得混入新的长塔 (否则是多塔/下跌中继, 非单一双塔洼地)
    if any(_long_black(c, body_med) or _long_white(c, body_med) for c in mid):
        return False

    # —— 要件5a: 中间凹陷 — 中段不得高踞于两塔实体底之上 (洼地须坐落塔基附近或更低) ——
    #   底部 V 形反转: 左长黑收在底、右长白开在底, 中段小实体在此塔基水平胶着 => 中段低点 <= 塔基(容差内).
    #   反例(basin_not_concave): 小实体悬在塔身高处 => 中段低点远高于塔基 => 拒。
    mid_low = min(c["l"] for c in mid)
    left_body_low = min(cds[left_i]["o"], cds[left_i]["c"])
    right_body_low = min(cds[right_i]["o"], cds[right_i]["c"])
    tower_body_low = min(left_body_low, right_body_low)
    if mid_low > tower_body_low * (1 + T.TB_VALLEY_TOL):
        return False

    # —— 要件5b: 塔形区收盘碗形 (中部低于两端 = 凹底双塔轮廓) ——
    #   只测「左塔→右塔」形态区, 不含下跌引导段; 否则长引导段把整窗压成单调下行,
    #   碗形被引导段淹没 (引导段是语境前提, 已由 _down_into 单独承担)。
    span = bars[left_i:right_i + 1]
    if arc_curvature(span) < T.TB_ARC_MIN:
        return False

    # —— 要件3': 右塔确认上行 — 右塔收市须抬离中段洼地 (多方夺权, 完成反转) ——
    if cds[right_i]["c"] <= mid_low:
        return False
    post = cds[right_i + 1:]
    if post and min(c["c"] for c in post) <= cds[right_i]["o"] * (1 + T.TB_POST_HOLD_R):
        return False

    return True
