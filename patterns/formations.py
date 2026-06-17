# -*- coding: utf-8 -*-
"""
[INPUT]: 无外部依赖, 纯函数 (接受 OHLC dict 序列或价格列表)
[OUTPUT]: 长周期图形的峰谷检测原语 — pivots()/swing_highs()/swing_lows()/near()/arc_curvature()
[POS]: patterns 的"图形相"几何真相源, 被 formation 类 <slug>/rule.py 共享; 区别于 candle.py(固定窗口蜡烛原语)
       Tier-2 长形态(三山/三尊/三川/圆形/塔形等)是多根主观波峰大形态, 固定 N 根判别式验不了,
       故另立此峰谷检测底座, 在"摆动点(swing point)"层面表达规则。
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""


def _series(bars, key):
    """从 OHLC dict 序列或纯数字列表取一列。key: 'high'/'low'/'close'。"""
    out = []
    for b in bars:
        if isinstance(b, (int, float)):
            out.append(float(b))
        elif isinstance(b, dict):
            out.append(float(b[key] if key in b else b.get(key[0], b.get("close"))))
        else:
            out.append(float(getattr(b, key)))
    return out


# ============================================================================
#  摆动点检测 (swing points)
#  一个摆动高点 = 比左右各 k 根都高的局部极大; 摆动低点对称。
#  k 越大越严(只留显著波峰), 是形态"几座山/几条河"的计数基础。
# ============================================================================
def swing_highs(bars, k=3, key="high"):
    """返回 [(idx, price), ...] 局部高点 (两侧各 k 根均不高于它)。"""
    v = _series(bars, key)
    n = len(v)
    out = []
    for i in range(k, n - k):
        seg = v[i - k:i + k + 1]
        if v[i] == max(seg) and seg.count(v[i]) == 1:
            out.append((i, v[i]))
    return out


def swing_lows(bars, k=3, key="low"):
    """返回 [(idx, price), ...] 局部低点 (两侧各 k 根均不低于它)。"""
    v = _series(bars, key)
    n = len(v)
    out = []
    for i in range(k, n - k):
        seg = v[i - k:i + k + 1]
        if v[i] == min(seg) and seg.count(v[i]) == 1:
            out.append((i, v[i]))
    return out


def near(a, b, tol=0.03):
    """两价位是否"基本相同": 相对差 <= tol。三山/三川的"同一水平"判据。"""
    m = max(abs(a), abs(b), 1e-9)
    return abs(a - b) / m <= tol


# ============================================================================
#  圆弧度 (arc curvature) — 圆形顶/底、平底锅的"圆弧状"判据
#  取一段收盘价, 拟合其相对二次曲率符号: 顶部应先升后降(凸, 曲率<0),
#  底部先降后升(凹, 曲率>0)。返回归一化曲率 (正=凹/碗形, 负=凸/拱形)。
# ============================================================================
def arc_curvature(bars, key="close"):
    v = _series(bars, key)
    n = len(v)
    if n < 3:
        return 0.0
    x = list(range(n))
    mx = sum(x) / n
    my = sum(v) / n
    # 二次项系数 a (最小二乘, 仅取符号与相对量级)
    sxx = sum((xi - mx) ** 2 for xi in x)
    # 用首尾均值 vs 中部均值近似曲率方向 (稳健, 不依赖完整二次拟合)
    third = max(1, n // 3)
    edge = (sum(v[:third]) + sum(v[-third:])) / (2 * third)
    mid = sum(v[third:n - third]) / max(1, n - 2 * third)
    rng = max(v) - min(v) or 1e-9
    return (edge - mid) / rng        # >0: 中部低于两端=碗形(底); <0: 中部高于两端=拱形(顶)
