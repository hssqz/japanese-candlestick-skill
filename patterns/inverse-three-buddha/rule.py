# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../formations 的 swing_lows/swing_highs/near, ../thresholds 的 ITB_*
[OUTPUT]: 对外提供 detect(bars, trend=None) -> bool — 头肩底图形识别
[POS]: inverse-three-buddha 的第二层判别式; 图形相(峰谷底座), 是 three-buddha-top 的上下镜像
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from formations import swing_highs, swing_lows, near, arc_curvature  # noqa: E402
from candle import candle, trend_before                              # noqa: E402
import thresholds as T                                               # noqa: E402


# ============================================================================
#  头肩底 (Head-and-Shoulders Bottom; 原书名 Inverse Three Buddha Bottom)
#  图形相, 非固定 N 根: 三个摆动低点 = 左肩 / 头 / 右肩。
#    要件1  恰能取到 >=3 个显著 swing_low, 取相邻三谷为候选
#    要件2  中谷(头)最低 且 显著低于两肩 (ITB_HEAD_MARGIN)
#    要件3  两肩彼此近似等高 (near, ITB_SHOULDER_TOL)
#    要件4  前置下降: 第一肩前已有可辨跌幅, 使其成为底部反转而非顶部/横盘噪声
#    要件5  头部必须是整窗最低谷锚点, 右肩不得显著高过左肩
#    要件6  颈线突破: 窗口末端收市站上颈线(两肩间两反弹高点的较低者)
#  诚实: 图形识别是启发式, 不追求蜡烛级精确; 三谷取"中谷最低的相邻三连"作候选。
# ============================================================================
def _closes(bars):
    out = []
    for b in bars:
        if isinstance(b, (int, float)):
            out.append(float(b))
        else:
            out.append(candle(b)["c"])
    return out


def _pick_triple(lows):
    """从 swing_lows 候选里挑出"中谷最低"的相邻三连 (idx,price)。无则 None。"""
    best = None
    for i in range(1, len(lows) - 1):
        l, h, r = lows[i - 1], lows[i], lows[i + 1]
        # 头(中谷)须是三者最低
        if h[1] < l[1] and h[1] < r[1]:
            depth = min(l[1], r[1]) - h[1]      # 头比浅肩低多少, 越大越像
            if best is None or depth > best[0]:
                best = (depth, l, h, r)
    return None if best is None else best[1:]


def _neckline(bars, left_idx, right_idx):
    """颈线 = 两肩谷之间两段反弹的高点的较低者。取左肩→头、头→右肩各段最高 high。"""
    highs = []
    for b in bars[left_idx:right_idx + 1]:
        highs.append(candle(b)["h"] if not isinstance(b, (int, float)) else float(b))
    if not highs:
        return None
    # 颈线取这段区间内的最高反弹高点 (头肩底颈线 = 两肩间反弹峰连线; 保守取最高峰为突破门槛)
    return max(highs)


def _down_into(bars, left_idx, left_price, trend):
    """左肩之前是否已有可辨下降。显式 trend 优先, 否则测左肩前局部高点到左肩的跌幅。"""
    if trend == "down":
        return True
    if trend in ("up", "flat"):
        return False
    closes = _closes(bars)
    if left_idx < T.ITB_SWING_K:
        return False
    prior_high = max(closes[:left_idx + 1])
    if prior_high <= 0:
        return False
    return (prior_high - left_price) / prior_high >= T.ITB_PRETREND_R


def detect(bars, trend=None):
    """bars: 一段较长窗口 (30~60 根 OHLC dict)。判定头肩底是否在窗口末端完成。"""
    n = len(bars)
    if n < 12:
        return False

    lows = swing_lows(bars, k=T.ITB_SWING_K)
    if len(lows) < 3:
        return False

    triple = _pick_triple(lows)
    if triple is None:
        return False
    left, head, right = triple

    # 要件2: 头显著低于两肩中较低者
    if head[1] > min(left[1], right[1]) * (1 - T.ITB_HEAD_MARGIN):
        return False

    # 要件3: 两肩彼此近似等高
    if not near(left[1], right[1], tol=T.ITB_SHOULDER_TOL):
        return False
    if right[1] > left[1] * (1 + T.ITB_RIGHT_SHOULDER_RISE_MAX):
        return False

    # 要件4: 前置下降 — 头肩底是底部反转, 必须先跌入左肩
    if not _down_into(bars, left[0], left[1], trend):
        return False

    # 要件5: 头部须是整窗最低谷锚点; 否则是更早破底后的反弹噪声
    window_low = min(candle(b)["l"] if not isinstance(b, (int, float)) else float(b) for b in bars)
    if head[1] > window_low * (1 + T.ITB_HEAD_GLOBAL_TOL):
        return False

    # 要件6: 颈线突破 — 窗口末端收市站上颈线 (两肩区间反弹高点)
    neck = _neckline(bars, left[0], right[0])
    if neck is None:
        return False
    last_close = _closes(bars)[-1]
    if last_close < neck * (1 + T.ITB_NECK_CONFIRM):
        return False

    return True
