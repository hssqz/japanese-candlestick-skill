# -*- coding: utf-8 -*-
"""
[INPUT]: 无外部依赖, 纯函数 (接受 dict/Series-like 的 OHLC)
[OUTPUT]: candle() 单根 K 线原语; trend_before() 趋势上下文判定
[POS]: patterns 的几何真相源, 被所有 <slug>/rule.py 共享 import; 实现方案 §2/§3 的代码具现
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""

# ============================================================================
#  单根 K 线原语 (single-candle primitives)
#  不为每个形态写一套几何, 而是先归一出原语, 形态只是原语的布尔组合。
# ============================================================================
def _get(bar, *keys):
    for k in keys:
        if isinstance(bar, dict):
            if k in bar:
                return float(bar[k])
        elif hasattr(bar, k):
            return float(getattr(bar, k))
    raise KeyError(f"OHLC field not found among {keys}")


def candle(bar):
    """bar: dict 或带属性的对象, 需含 open/high/low/close (或 o/h/l/c)。"""
    o = _get(bar, "open", "o")
    h = _get(bar, "high", "h")
    l = _get(bar, "low", "l")
    c = _get(bar, "close", "c")
    rng = h - l
    body = abs(c - o)
    upper = h - max(o, c)
    lower = min(o, c) - l
    return {
        "o": o, "h": h, "l": l, "c": c,
        "rng": rng, "body": body, "upper": upper, "lower": lower,
        "bull": c > o,                 # 阳线(白)
        "bear": c < o,                 # 阴线(黑)
        "mid": (o + c) / 2.0,          # 实体中点 (刺透/乌云判定基准)
        # 归一化比值 (规避股价量级差异, 阈值方能跨股通用)
        "body_r":  body / rng if rng else 0.0,
        "upper_r": upper / rng if rng else 0.0,
        "lower_r": lower / rng if rng else 0.0,
    }


# ============================================================================
#  趋势上下文 (trend context)
#  锤子 vs 上吊、流星 vs 倒锤 构造同形, 唯一区别在出现位置 → 必须吃趋势。
# ============================================================================
def trend_before(closes, i, n=10, slope_th=0.02):
    """closes: 收盘价序列(list/Series); i: 当前 K 线下标。返回 'up'/'down'/'flat'。"""
    if i < n:
        return "flat"
    w = [float(x) for x in list(closes)[i - n:i]]
    half = n // 2
    first = sum(w[:half]) / half
    last = sum(w[half:]) / (n - half)
    if first == 0:
        return "flat"
    slope = (last - first) / first
    if slope > slope_th:
        return "up"
    if slope < -slope_th:
        return "down"
    return "flat"
