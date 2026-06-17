# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: falling-window 第二层合成测试; 向下跳空教科书典型 + 影线重叠陷阱 + 阈值边界
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型) — trend=down, 影线之间存在向下缺口 b.h < a.l
#  颜色/实体大小无关, 故正例刻意混入阴/阳/大/小实体
# ============================================================================
POS = [
    # 经典: a[底100] 与 b[顶95] 之间留 5 点缺口, 两根皆阴
    ("classic_gap",      [bar(110, 112, 100, 102), bar(94, 95, 90, 92)], "down"),
    # 颜色无关: a 阳线 b 阳线, 仍因 b.h(95)<a.l(100) 成立
    ("both_bull_gap",    [bar(101, 112, 100, 110), bar(90, 95, 88, 94)], "down"),
    # 极小窗口(1 点): construction.md "不在乎尺寸大小", b.h=99 < a.l=100
    ("tiny_gap",         [bar(105, 110, 100, 103), bar(97, 99, 95, 96)], "down"),
    # 大窗口 + 长影线: a 下影到 100, b 上影到 95, 仍互不重叠
    ("big_gap_shadows",  [bar(108, 115, 100, 104), bar(80, 95, 75, 85)], "down"),
    # 一阴一阳混色, 缺口明确
    ("mixed_color_gap",  [bar(100, 113, 101, 112), bar(95, 99, 90, 98)], "down"),
]

# ============================================================================
#  负例 (相似但不满足 / 随机 / 趋势缺失)
# ============================================================================
NEG = [
    # 趋势 flat: 持续形态无下降语境
    ("trend_flat",       [bar(110, 112, 100, 102), bar(94, 95, 90, 92)], "flat"),
    # 趋势 None
    ("trend_none",       [bar(110, 112, 100, 102), bar(94, 95, 90, 92)], None),
    # 趋势 up: 方向相反, 上升市的向下跳空不算下降窗口
    ("trend_up",         [bar(110, 112, 100, 102), bar(94, 95, 90, 92)], "up"),
    # 影线重叠陷阱(construction.md 核心误区): 实体有缺口但 b.h(101)>a.l(100)
    ("body_gap_shadow_overlap",
                         [bar(110, 112, 100, 102), bar(98, 101, 90, 92)], "down"),
    # 实体相接但影线大幅重叠
    ("shadows_overlap",  [bar(108, 115, 95, 100), bar(96, 105, 90, 92)], "down"),
    # 向上跳空(应是上升窗口): b.l(115)>a.h(112), 方向错
    ("rising_window",    [bar(100, 112, 98, 110), bar(116, 120, 115, 118)], "down"),
    # 两根完全重叠区间
    ("full_overlap",     [bar(100, 110, 95, 105), bar(98, 108, 93, 100)], "down"),
    # 随机噪声(无缺口)
    ("random",           [bar(50, 52, 48, 51), bar(49, 53, 47, 49)], "down"),
]

# ============================================================================
#  边界例 (刚好不满足阈值, 应判 False) — 缺口判据是严格不等 b.h < a.l
# ============================================================================
BOUND = [
    # b.h 刚好 = a.l (100), 非 <, 影线相切不留真空, 应 False
    ("h_eq_l_touch",     [bar(110, 112, 100, 102), bar(96, 100, 90, 92)], "down"),
    # b.h 仅高出 a.l 一丝(100.01 > 100), 影线微重叠, 应 False
    ("h_just_above_l",   [bar(110, 112, 100, 102), bar(96, 100.01, 90, 92)], "down"),
    # 正确缺口形态但 trend 给成 flat (边界: 趋势守门), 应 False
    ("gap_but_flat",     [bar(110, 112, 100, 102), bar(94, 99.99, 90, 92)], "flat"),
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
