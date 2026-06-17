# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: counterattack 第二层合成测试; 看涨/看跌教科书典型 + 相似反例(刺透/乌云) + 阈值边界
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型)
#  看涨(trend=down): a 长黑 → b 白低开跳空后收回前收
#  看跌(trend=up):   a 长白 → b 黑高开跳空后收回前收
#  收市价容差 NEAR_EQ=0.3%
# ============================================================================
POS = [
    # 看涨经典: a 长黑[112->100] body_r=1.0, b 白 低开95(<a.l=99) 收100.0(=a.c)
    ("bull_classic", [bar(112, 112, 99, 100), bar(95, 100.2, 94, 100)], "down"),
    # 看涨容差内: b 收 100.2 (偏离 a.c=100 仅 0.2% < 0.3%)
    ("bull_near_eq", [bar(113, 113, 99, 100), bar(94, 100.5, 93, 100.2)], "down"),
    # 看跌经典: a 长白[100->112] body_r=1.0, b 黑 高开118(>a.h=113) 收112(=a.c)
    ("bear_classic", [bar(100, 113, 100, 112), bar(118, 119, 111.8, 112)], "up"),
    # 看跌容差内: b 收 111.8 (偏离 a.c=112 约 0.18% < 0.3%)
    ("bear_near_eq", [bar(99, 114, 99, 112), bar(120, 121, 111.6, 111.8)], "up"),
]

# ============================================================================
#  负例 (相似但不满足 / 随机 / 近邻形态)
# ============================================================================
NEG = [
    # 趋势 flat: 反转形态无语境
    ("trend_flat", [bar(112, 112, 99, 100), bar(95, 100.2, 94, 100)], "flat"),
    # 趋势 None
    ("trend_none", [bar(112, 112, 99, 100), bar(95, 100.2, 94, 100)], None),
    # 方向错配: 看涨构造却给 up 趋势 (a 是黑线, up 要求 a 白)
    ("bull_shape_up_trend", [bar(112, 112, 99, 100), bar(95, 100.2, 94, 100)], "up"),
    # 颜色未相反: a 黑 b 也黑 (收<开)
    ("same_color", [bar(112, 112, 99, 100), bar(95, 100.5, 94, 92)], "down"),
    # 收市价相差过大: b 收 105 (偏离 a.c=100 达 5%)
    ("close_far", [bar(112, 112, 99, 100), bar(95, 106, 94, 105)], "down"),
    # 刺透形态(非反击): b 深刺入 a 黑实体 mid 之上(b.c=107 > a.mid=106), 远离 a.c
    ("piercing_not_ca", [bar(112, 112, 100, 100), bar(95, 108, 94, 107)], "down"),
    # 看跌侧"乌云盖顶"(非反击): b 下穿入 a 白实体, 收市远离 a.c (b.c=105)
    ("darkcloud_not_ca", [bar(100, 113, 100, 112), bar(118, 119, 104, 105)], "up"),
    # 第二根未跳空(看涨却高开): b.o=101 > a.l=99, 无急剧低开
    ("no_gap_down", [bar(112, 112, 99, 100), bar(101, 102, 99.5, 100)], "down"),
    # 第一根非长实体: a body_r 小 (102->100, rng 大, 小实体)
    ("a_short_body", [bar(102, 113, 99, 100), bar(95, 100.5, 94, 100)], "down"),
    # 随机噪声
    ("random", [bar(50, 52, 48, 51), bar(49, 53, 47, 49)], "down"),
]

# ============================================================================
#  边界例 (刚好不满足阈值, 应判 False)
# ============================================================================
BOUND = [
    # a.body_r 刚好 = LONG_BODY_R(0.60), 非 >, 应 False
    #   rng=20 (100..120), body=12 (118->106) => body_r=0.60 恰好不 >
    ("a_body_eq_thresh", [bar(118, 120, 100, 106), bar(95, 106.2, 94, 106)], "down"),
    # 收市价偏离刚好 = NEAR_EQ(0.3%), 非 <, 应 False
    #   a.c=1000, b.c=1003 => 偏离恰好 0.003 (无浮点歧义), 不 <
    ("close_eq_tol", [bar(1120, 1120, 990, 1000), bar(950, 1004, 940, 1003)], "down"),
    # b.o 刚好 = a.l (99), 非 <, 未真正跳空, 应 False
    ("o_eq_low", [bar(112, 112, 99, 100), bar(99, 100.2, 98, 100)], "down"),
    # 看跌侧 b.o 刚好 = a.h (113), 非 >, 未真正跳空, 应 False
    ("o_eq_high_bear", [bar(100, 113, 100, 112), bar(113, 114, 111.8, 112)], "up"),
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
