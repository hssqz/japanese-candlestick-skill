# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖本目录 ../rule 的 detect; 自造 OHLC 序列, 无外部数据
[OUTPUT]: __main__ 跑全部断言, 打印 "POS x/x NEG y/y" 与 "ALL GREEN", 全绿 exit 0
[POS]: three-buddha-top 第二层验证的合成正反例; 序列级(造完整价格序列)而非单根
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rule import detect  # noqa: E402


# ============================================================================
#  造序列工具: 把"关键点价位"用线性插值连成日线 OHLC 序列
#  每根 K 线小幅实体, high/low 贴着 close 上下浮动一点点 (不制造假波峰)。
# ============================================================================
def _bar(c, wig=0.4):
    o = c - 0.0
    return {"open": round(o, 3), "high": round(c + wig, 3),
            "low": round(c - wig, 3), "close": round(c, 3)}


def _ramp(a, b, n):
    """从 a 到 b 线性 n 根 (不含起点, 含终点)。"""
    return [a + (b - a) * (i + 1) / n for i in range(n)]


def seq_from_points(points, seg=6):
    """points: [价位...] 关键转折点; 段间各 seg 根线性过渡。返回 OHLC 序列。"""
    closes = [points[0]]
    for nxt in points[1:]:
        closes += _ramp(closes[-1], nxt, seg)
    return [_bar(c) for c in closes]


# ============================================================================
#  正例: 含"三尊顶"的价格序列 — 左肩(低) → 谷 → 头(最高) → 谷 → 右肩(低) → 跌破
#  起点远低于左肩(满足前置上升), 末端明显回落(满足末峰确认)。
# ============================================================================
def pos_textbook():
    # 起点 80 →左肩100 →谷 90 →头 112 →谷 90 →右肩 101 →末端 88
    return seq_from_points([80, 100, 90, 112, 90, 101, 88])


def pos_symmetric_shoulders():
    # 两肩严格等高 (100/100), 头 115, 干净头肩顶
    return seq_from_points([78, 100, 88, 115, 88, 100, 86])


def pos_shoulders_slightly_off():
    # 两肩 100 / 104 (相差 4% < 6% 容差), 头 118
    return seq_from_points([75, 100, 90, 118, 90, 104, 90])


# ============================================================================
#  负例
# ============================================================================
def neg_monotonic_up():
    # 单调上涨, 无波峰
    return seq_from_points([80, 90, 100, 110, 120, 130])


def neg_monotonic_down():
    return seq_from_points([130, 120, 110, 100, 90, 80])


def neg_flat_noise():
    # 平盘小幅锯齿, 无显著三峰结构
    import random
    random.seed(7)
    return [_bar(100 + random.uniform(-1, 1)) for _ in range(50)]


def neg_two_peaks():
    # 只有两个波峰 (双顶), 峰数不对
    return seq_from_points([80, 105, 92, 105, 85])


def neg_four_peaks():
    # 四个波峰, 峰数不对
    return seq_from_points([80, 100, 90, 110, 90, 108, 90, 102, 85])


def neg_three_equal_peaks():
    # 三峰近似等高 (= 三山顶, 中峰不最高) → 不该判成三尊顶
    return seq_from_points([80, 105, 92, 106, 92, 105, 88])


def neg_head_not_highest():
    # 中峰反而最低 (W 形/反三尊), 头不最高
    return seq_from_points([80, 110, 95, 100, 95, 110, 90])


def neg_shoulders_too_unequal():
    # 头最高且两肩高差 18% > 6% 容差 → 不对称, 非头肩顶
    return seq_from_points([70, 95, 85, 120, 85, 112, 88])


def neg_no_valley():
    # 三尖刺但峰间无回撤 (谷深 <1% 远不足 3% 阈值) → 平台, 非真三峰
    return seq_from_points([80, 110, 109.5, 112, 109.5, 110, 105])


def neg_no_pretrend():
    # 三尊顶形态但起点≈左肩 (无前置上升) → 不是顶部反转
    return seq_from_points([100, 101, 92, 112, 92, 101, 88])


def neg_no_pullback_end():
    # 三峰结构但末端仍在头附近 (未回落确认) → 形态未完成
    return seq_from_points([80, 100, 90, 112, 90, 101, 111])


# ============================================================================
#  跑测
# ============================================================================
POS = [
    ("textbook", pos_textbook),
    ("symmetric_shoulders", pos_symmetric_shoulders),
    ("shoulders_slightly_off", pos_shoulders_slightly_off),
]

NEG = [
    ("monotonic_up", neg_monotonic_up),
    ("monotonic_down", neg_monotonic_down),
    ("flat_noise", neg_flat_noise),
    ("two_peaks", neg_two_peaks),
    ("four_peaks", neg_four_peaks),
    ("three_equal_peaks", neg_three_equal_peaks),
    ("head_not_highest", neg_head_not_highest),
    ("shoulders_too_unequal", neg_shoulders_too_unequal),
    ("no_valley", neg_no_valley),
    ("no_pretrend", neg_no_pretrend),
    ("no_pullback_end", neg_no_pullback_end),
]


def main():
    pos_hit = 0
    for name, fn in POS:
        ok = detect(fn())
        print(f"  POS[{name}] -> {ok}")
        if ok:
            pos_hit += 1
        assert ok, f"positive case '{name}' should detect True"

    neg_ok = 0
    for name, fn in NEG:
        ok = detect(fn())
        print(f"  NEG[{name}] -> {ok}")
        if not ok:
            neg_ok += 1
        assert not ok, f"negative case '{name}' should detect False"

    print(f"POS {pos_hit}/{len(POS)} NEG {neg_ok}/{len(NEG)}")
    print("ALL GREEN")
    return 0


if __name__ == "__main__":
    sys.exit(main())
