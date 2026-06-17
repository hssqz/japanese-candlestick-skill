# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: rising-window 第二层合成测试; 向上跳空教科书典型 + 影线重叠陷阱 + 阈值边界
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型) — trend=up, 影线之间存在向上缺口 b.l > a.h
#  颜色/实体大小无关, 故正例刻意混入阴/阳/大/小实体
# ============================================================================
POS = [
    # 经典: a[顶100] 与 b[底105] 之间留 5 点缺口, 两根皆阳
    ("classic_gap",      [bar(90, 100, 88, 98), bar(106, 115, 105, 113)], "up"),
    # 颜色无关: a 阴线 b 阴线, 仍因 b.l(105)>a.h(100) 成立
    ("both_bear_gap",    [bar(99, 100, 88, 90), bar(112, 113, 105, 106)], "up"),
    # 极小窗口(1 点): construction.md "不在乎尺寸大小", b.l=101 > a.h=100
    ("tiny_gap",         [bar(92, 100, 90, 97), bar(101, 105, 101, 104)], "up"),
    # 大窗口 + 长影线: a 上影到 100, b 下影到 105, 仍互不重叠
    ("big_gap_shadows",  [bar(86, 100, 80, 96), bar(120, 135, 105, 130)], "up"),
    # 一阳一阴混色, 缺口明确
    ("mixed_color_gap",  [bar(88, 100, 87, 99), bar(110, 115, 102, 103)], "up"),
]

# ============================================================================
#  负例 (相似但不满足 / 随机 / 趋势缺失)
# ============================================================================
NEG = [
    # 趋势 flat: 持续形态无上升语境
    ("trend_flat",       [bar(90, 100, 88, 98), bar(106, 115, 105, 113)], "flat"),
    # 趋势 None
    ("trend_none",       [bar(90, 100, 88, 98), bar(106, 115, 105, 113)], None),
    # 趋势 down: 方向相反, 下降市的向上跳空不算上升窗口
    ("trend_down",       [bar(90, 100, 88, 98), bar(106, 115, 105, 113)], "down"),
    # 影线重叠陷阱(construction.md 核心误区): 实体有缺口但 b.l(99)<a.h(100)
    ("body_gap_shadow_overlap",
                         [bar(90, 100, 88, 98), bar(102, 115, 99, 113)], "up"),
    # 实体相接但影线大幅重叠
    ("shadows_overlap",  [bar(92, 110, 90, 100), bar(104, 115, 95, 108)], "up"),
    # 向下跳空(应是下降窗口): b.h(95)<a.l(100), 方向错
    ("falling_window",   [bar(110, 120, 102, 118), bar(92, 95, 88, 90)], "up"),
    # 两根完全重叠区间
    ("full_overlap",     [bar(100, 110, 95, 105), bar(98, 108, 93, 100)], "up"),
    # 随机噪声(无缺口)
    ("random",           [bar(50, 52, 48, 51), bar(49, 53, 47, 49)], "up"),
]

# ============================================================================
#  边界例 (刚好不满足阈值, 应判 False) — 缺口判据是严格不等 b.l > a.h
# ============================================================================
BOUND = [
    # b.l 刚好 = a.h (100), 非 >, 影线相切不留真空, 应 False
    ("l_eq_h_touch",     [bar(90, 100, 88, 98), bar(104, 115, 100, 113)], "up"),
    # b.l 仅低于 a.h 一丝(99.99 < 100), 影线微重叠, 应 False
    ("l_just_below_h",   [bar(90, 100, 88, 98), bar(104, 115, 99.99, 113)], "up"),
    # 正确缺口形态但 trend 给成 flat (边界: 趋势守门), 应 False
    ("gap_but_flat",     [bar(90, 100, 88, 98), bar(104, 115, 100.01, 113)], "flat"),
]


def run():
    pos_hit = sum(detect(b, t) for _, b, t in POS)
    neg_hit = sum(detect(b, t) for _, b, t in NEG)
    bnd_hit = sum(detect(b, t) for _, b, t in BOUND)

    # 正例必须全中
    for name, b, t in POS:
        assert detect(b, t), f"POS MISS: {name}"
    # 负例 + 边界例必须全不中
    for name, b, t in NEG:
        assert not detect(b, t), f"NEG FALSE-POS: {name}"
    for name, b, t in BOUND:
        assert not detect(b, t), f"BOUND FALSE-POS: {name}"

    total_neg = len(NEG) + len(BOUND)
    neg_pass = (neg_hit + bnd_hit) == 0
    allgreen = (pos_hit == len(POS)) and neg_pass
    print(f"POS {pos_hit}/{len(POS)} NEG {total_neg - (neg_hit + bnd_hit)}/{total_neg}")
    print(f"  (neg detail: NEG {neg_hit} false-pos, BOUND {bnd_hit} false-pos)")
    print("ALL GREEN" if allgreen else "FAILED")
    return allgreen


if __name__ == "__main__":
    ok = run()
    sys.exit(0 if ok else 1)
