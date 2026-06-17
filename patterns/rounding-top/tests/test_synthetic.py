# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect; 纯合成 OHLC 序列, 无外部数据
[OUTPUT]: 序列级正反例断言 + __main__ 打印 "POS x/x NEG y/y" 与 "ALL GREEN"
[POS]: rounding-top 第二层合成验证; 全绿 exit 0 为 l2_pass 的合成侧前置条件
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


# ── 合成原语: 由 (close 序列) 造 OHLC, 给定小幅影线 ──
def bar(c, o=None, spread=0.4):
    """围绕收盘价造一根温和 K 线; o 默认贴近 c (= 小实体)。"""
    o = c if o is None else o
    hi = max(o, c) + spread
    lo = min(o, c) - spread
    return {"open": o, "high": hi, "low": lo, "close": c}


def seq(closes, spread=0.4):
    return [bar(c, spread=spread) for c in closes]


def dome_closes(start, top, end, n):
    """生成 n 点拱形(二次凸)收盘序列: 两端低、中部高。pan-bottom 碗形的上下镜像。"""
    out = []
    for i in range(n):
        t = i / (n - 1)               # 0..1
        u = (2 * t - 1) ** 2          # 端=1, 中=0
        left = start * (1 - t)
        right = end * t
        edge = left + right           # 两端权重混合
        out.append(top - (top - edge) * u)   # 中部=top, 端按 start/end 下压
    return out


def gap_down_tail(closes, gap=3.0, spread=0.4):
    """把序列尾部接一根'向下跳空'的 K 线: 其 high < 前一根 low。"""
    bars = seq(closes, spread=spread)
    prev = bars[-1]
    hi = prev["low"] - gap                       # high 严格 < 前根 low
    o = prev["low"] - gap - 0.2                   # 开市已在缺口下方
    c = prev["low"] - gap - spread - 0.5          # 收在更低处
    lo = c - spread
    bars.append({"open": o, "high": hi, "low": lo, "close": c})
    return bars


# ============================================================================
#  正例 (序列级): 含完整圆形顶图形 (拱形 + 多小实体 + 收尾向下跳空)
# ============================================================================
def pos_canonical():
    # 30 点拱形: 100 涨到 130, 回落到 ~112, 末尾向下跳空确认
    closes = dome_closes(100.0, 130.0, 112.0, 30)
    return gap_down_tail(closes, gap=3.0)


def pos_taller_dome():
    # 更高的拱 + 更长窗口
    closes = dome_closes(80.0, 120.0, 100.0, 40)
    return gap_down_tail(closes, gap=2.0)


def pos_tiny_gap():
    # 书: 跳空多小都算 —— 极小跳空仍须 high < prev.low
    closes = dome_closes(100.0, 128.0, 110.0, 32)
    return gap_down_tail(closes, gap=0.3, spread=0.2)


def pos_symmetric_fall():
    # 回到接近起点 (对称拱)
    closes = dome_closes(90.0, 122.0, 92.0, 36)
    return gap_down_tail(closes, gap=2.5)


# ============================================================================
#  负例 (序列级)
# ============================================================================
def neg_monotonic_up():
    # 单调上涨, 无拱无跳空
    closes = [100.0 + i * 1.0 for i in range(35)]
    return seq(closes)


def neg_monotonic_down():
    # 单调下跌
    closes = [140.0 - i * 1.2 for i in range(35)]
    return seq(closes)


def neg_random_flat():
    # 围绕水平线小幅震荡, 无趋势无拱 (确定性伪随机)
    base = 100.0
    vals = []
    s = 12345
    for i in range(36):
        s = (s * 1103515245 + 12345) & 0x7FFFFFFF
        vals.append(base + ((s % 200) - 100) / 50.0)   # +-2
    return seq(vals)


def neg_dome_no_gap():
    # 完美拱形, 但收尾无向下跳空 (= 西方圆形顶, 不升级为日本圆形顶)
    closes = dome_closes(100.0, 130.0, 112.0, 30)
    bars = seq(closes)
    prev = bars[-1]
    c = prev["close"] - 0.5
    bars.append(bar(c))
    return bars


def neg_inverted_v_gap():
    # 倒 V 形急涨急跌 (非圆弧) + 跳空: 曲率为负但靠急转, 缺"小实体多"轮廓
    up = [100.0 + i * 3.0 for i in range(12)]       # 急涨 (大实体)
    down = [up[-1] - i * 3.0 for i in range(1, 13)]  # 急跌
    closes = up + down
    # 急涨急跌每根实体大 -> 小实体占比不足, 应被拦
    bars = []
    for i, c in enumerate(closes):
        o = closes[i - 1] if i > 0 else c
        bars.append(bar(c, o=o, spread=0.4))
    prev = bars[-1]
    hi = prev["low"] - 3.0
    bars.append({"open": hi - 0.2, "high": hi, "low": hi - 3.0, "close": hi - 2.5})
    return bars


def neg_flat_then_gap():
    # 全程横盘(无拱无前置上涨) + 末尾跳空: 缺圆弧 + 缺上升前提
    closes = [100.0 + ((i % 3) - 1) * 0.3 for i in range(30)]
    return gap_down_tail(closes, gap=3.0)


def neg_too_short():
    # 窗口太短 (< RT_MIN_BARS) 即便有拱+跳空也不成形
    closes = dome_closes(100.0, 120.0, 108.0, 12)
    return gap_down_tail(closes, gap=2.0)


def neg_no_pretrend_dome():
    # "拱"很浅, 前置上涨不足 5% (起点 100 -> 顶 102), 但有跳空
    closes = dome_closes(100.0, 102.0, 100.5, 30)
    return gap_down_tail(closes, gap=3.0)


def neg_big_bodies_dome():
    # 拱形 + 跳空, 但弧身全是大实体 (每根 o 远离 c) -> 缺"多小实体"
    raw = dome_closes(100.0, 130.0, 112.0, 30)
    bars = []
    for i, c in enumerate(raw):
        o = raw[i - 1] if i > 0 else c - 5    # 大实体: 开收差大
        hi = max(o, c) + 0.2
        lo = min(o, c) - 0.2
        bars.append({"open": o, "high": hi, "low": lo, "close": c})
    prev = bars[-1]
    hi = prev["low"] - 3.0
    bars.append({"open": hi - 0.2, "high": hi, "low": hi - 3.0, "close": hi - 2.5})
    return bars


POS = [
    ("canonical", pos_canonical),
    ("taller_dome", pos_taller_dome),
    ("tiny_gap", pos_tiny_gap),
    ("symmetric_fall", pos_symmetric_fall),
]

NEG = [
    ("monotonic_up", neg_monotonic_up),
    ("monotonic_down", neg_monotonic_down),
    ("random_flat", neg_random_flat),
    ("dome_no_gap", neg_dome_no_gap),
    ("inverted_v_gap", neg_inverted_v_gap),
    ("flat_then_gap", neg_flat_then_gap),
    ("too_short", neg_too_short),
    ("no_pretrend_dome", neg_no_pretrend_dome),
    ("big_bodies_dome", neg_big_bodies_dome),
]


def main():
    pos_hit = 0
    for name, fn in POS:
        got = detect(fn())
        assert got is True, f"[POS] {name} expected True got {got}"
        pos_hit += 1

    neg_ok = 0
    for name, fn in NEG:
        got = detect(fn())
        assert got is False, f"[NEG] {name} expected False got {got}"
        neg_ok += 1

    print(f"POS {pos_hit}/{len(POS)} NEG {neg_ok}/{len(NEG)}")
    print("ALL GREEN")
    return 0


if __name__ == "__main__":
    sys.exit(main())
