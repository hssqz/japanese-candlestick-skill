# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect; 纯合成 OHLC 序列, 无外部数据
[OUTPUT]: 序列级正反例断言 + __main__ 打印 "POS x/x NEG y/y" 与 "ALL GREEN"
[POS]: pan-bottom 第二层合成验证; 全绿 exit 0 为 l2_pass 的合成侧前置条件
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


# ── 合成原语: 由 (close 序列) 造 OHLC, 给定小幅影线 ──
def bar(c, o=None, spread=0.4):
    """围绕收盘价造一根温和 K 线; o 默认贴近 c。"""
    o = c if o is None else o
    hi = max(o, c) + spread
    lo = min(o, c) - spread
    return {"open": o, "high": hi, "low": lo, "close": c}


def seq(closes, spread=0.4):
    return [bar(c, spread=spread) for c in closes]


def bowl_closes(start, bottom, end, n):
    """生成 n 点碗形(二次凹)收盘序列: 两端高、中部低。"""
    out = []
    for i in range(n):
        t = i / (n - 1)               # 0..1
        # 抛物线: 顶点在中部=bottom, 两端按 start/end 抬升
        # 用对称二次: base + amp*(2t-1)^2, 左右端不同则线性叠加
        u = (2 * t - 1) ** 2          # 端=1, 中=0
        left = start * (1 - t)
        right = end * t
        edge = left + right           # 两端权重混合
        out.append(bottom + (edge - bottom) * u)
    return out


def gap_up_tail(closes, gap=3.0, spread=0.4):
    """把序列尾部接一根'向上跳空'的 K 线: 其 low > 前一根 high。"""
    bars = seq(closes, spread=spread)
    prev = bars[-1]
    c = prev["high"] + gap + spread + 0.5      # 收在更高处
    o = prev["high"] + gap + 0.2               # 开市已在缺口上方
    lo = prev["high"] + gap                     # low 严格 > 前根 high
    hi = c + spread
    bars.append({"open": o, "high": hi, "low": lo, "close": c})
    return bars


# ============================================================================
#  正例 (序列级): 含完整平底锅底图形
# ============================================================================
def pos_canonical():
    # 30 点碗形: 100 跌到 70, 回升到 ~88, 末尾向上跳空确认
    closes = bowl_closes(100.0, 70.0, 88.0, 30)
    return gap_up_tail(closes, gap=3.0)


def pos_deeper_bowl():
    # 更深的碗 + 更长窗口
    closes = bowl_closes(120.0, 80.0, 100.0, 40)
    return gap_up_tail(closes, gap=2.0)


def pos_tiny_gap():
    # 书: 跳空多小都算 —— 极小跳空仍须 low > prev.high
    closes = bowl_closes(100.0, 72.0, 90.0, 32)
    return gap_up_tail(closes, gap=0.3, spread=0.2)


def pos_symmetric_recover():
    # 回到接近起点 (对称碗)
    closes = bowl_closes(110.0, 78.0, 108.0, 36)
    return gap_up_tail(closes, gap=2.5)


# ============================================================================
#  负例 (序列级)
# ============================================================================
def neg_monotonic_down():
    # 单调下跌, 无碗无跳空
    closes = [100.0 - i * 1.0 for i in range(35)]
    return seq(closes)


def neg_monotonic_up():
    # 单调上涨
    closes = [60.0 + i * 1.2 for i in range(35)]
    return seq(closes)


def neg_random_flat():
    # 围绕水平线小幅震荡, 无趋势无碗 (确定性伪随机)
    base = 100.0
    vals = []
    s = 12345
    for i in range(36):
        s = (s * 1103515245 + 12345) & 0x7FFFFFFF
        vals.append(base + ((s % 200) - 100) / 50.0)   # +-2
    return seq(vals)


def neg_bowl_no_gap():
    # 完美碗形, 但收尾无向上跳空 (= 西方圆形底, 不升级为平底锅底)
    closes = bowl_closes(100.0, 70.0, 88.0, 30)
    # 尾部平接, low 不高于前根 high
    bars = seq(closes)
    prev = bars[-1]
    c = prev["close"] + 0.5
    bars.append(bar(c))
    return bars


def neg_v_shape_gap():
    # V 形急跌急反 (非圆弧) + 跳空: 曲率仍可能为正但靠急转, 应被圆弧/谷序列拦
    down = [100.0 - i * 3.0 for i in range(12)]    # 急跌
    up = [down[-1] + i * 3.0 for i in range(1, 13)] # 急反
    closes = down + up
    return gap_up_tail(closes, gap=3.0)


def neg_flat_then_gap():
    # 全程横盘(无碗无前置下跌) + 末尾跳空: 缺圆弧 + 缺下降前提
    closes = [100.0 + ((i % 3) - 1) * 0.3 for i in range(30)]
    return gap_up_tail(closes, gap=3.0)


def neg_too_short():
    # 窗口太短 (< PB_MIN_BARS) 即便有碗+跳空也不成形
    closes = bowl_closes(100.0, 80.0, 92.0, 12)
    return gap_up_tail(closes, gap=2.0)


def neg_no_pretrend_bowl():
    # "碗"很浅, 前置下跌不足 5% (起点 100 -> 谷底 98), 但有跳空
    closes = bowl_closes(100.0, 98.0, 99.5, 30)
    return gap_up_tail(closes, gap=3.0)


POS = [
    ("canonical", pos_canonical),
    ("deeper_bowl", pos_deeper_bowl),
    ("tiny_gap", pos_tiny_gap),
    ("symmetric_recover", pos_symmetric_recover),
]

NEG = [
    ("monotonic_down", neg_monotonic_down),
    ("monotonic_up", neg_monotonic_up),
    ("random_flat", neg_random_flat),
    ("bowl_no_gap", neg_bowl_no_gap),
    ("v_shape_gap", neg_v_shape_gap),
    ("flat_then_gap", neg_flat_then_gap),
    ("too_short", neg_too_short),
    ("no_pretrend_bowl", neg_no_pretrend_bowl),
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
