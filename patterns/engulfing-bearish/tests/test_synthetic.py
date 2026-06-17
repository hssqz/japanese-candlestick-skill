# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: engulfing-bearish 第二层合成测试; 教科书典型 + 相似反例 + 阈值边界
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型): 上升趋势 + 白阳 + 黑阴实体完全吞没前一白实体
# ============================================================================
POS = [
    # 经典: a 阳[12->18], b 阴 开20 收10 (20>18 且 10<12, 完全包住)
    ("classic", [bar(12, 18.5, 11.5, 18), bar(20, 20.5, 9.5, 10)], "up"),
    # 强化形(纺锤+长实体): a 小阳[15->16], b 巨阴 开18 收10
    ("small_then_huge", [bar(15, 16.5, 14.5, 16), bar(18, 18.5, 9.5, 10)], "up"),
    # 光头光脚黑实体: a 阳[12->18], b 实心阴 开19 收11 无影
    ("b_marubozu", [bar(12, 18.4, 11.6, 18), bar(19, 19, 11, 11)], "up"),
    # 刚好完全吞没多一点: a[12->18], b 开18.1 收11.9 (>a.c 且 <a.o)
    ("just_engulf", [bar(12, 18.6, 11.4, 18), bar(18.1, 18.8, 11.5, 11.9)], "up"),
    # 影线未被吞没也成立(只论实体): a 长上影, b 实体仍包住 a 实体
    ("shadow_not_engulfed", [bar(12, 25, 11, 18), bar(19, 19.5, 10, 11)], "up"),
]

# ============================================================================
#  负例 (相似但不满足 / 随机)
# ============================================================================
NEG = [
    # 非上升趋势 (下降): 方向语义不符
    ("trend_down", [bar(12, 18.5, 11.5, 18), bar(20, 20.5, 9.5, 10)], "down"),
    # 趋势 flat
    ("trend_flat", [bar(12, 18.5, 11.5, 18), bar(20, 20.5, 9.5, 10)], "flat"),
    # 第二根是阳线 (颜色未相反)
    ("b_bullish", [bar(12, 18.5, 11.5, 18), bar(10, 21, 9.5, 20)], "up"),
    # 第一根是阴线 (a 非白)
    ("a_bearish", [bar(18, 18.5, 11.5, 12), bar(20, 20.5, 9.5, 10)], "up"),
    # b 开市未超过 a 收市 (b.o=17 < a.c=18, 未吞没上沿)
    ("b_open_low", [bar(12, 18.5, 11.5, 18), bar(17, 18, 9.5, 10)], "up"),
    # b 收市未低于 a 开市 (b.c=13 > a.o=12, 未吞没下沿) => 乌云感, 非吞没
    ("b_close_high", [bar(12, 18.5, 11.5, 18), bar(20, 20.5, 12.5, 13)], "up"),
    # 反向: b 被 a 吞没 (b 实体更小)
    ("b_inside_a", [bar(10, 20.5, 9.5, 20), bar(18, 18.5, 11.5, 12)], "up"),
    # 两根同向阳线
    ("both_bull", [bar(12, 18, 11, 17), bar(13, 22, 12, 21)], "up"),
    # 随机噪声
    ("random", [bar(50, 52, 48, 49), bar(49, 53, 47, 51)], "up"),
]

# ============================================================================
#  边界例 (刚好不满足阈值/严格不等号, 应判 False)
# ============================================================================
BOUND = [
    # b.o 刚好 = a.c (18), 非 >, 上沿仅相切未吞没, 应 False
    ("o_eq_close", [bar(12, 18.5, 11.5, 18), bar(18, 18.8, 9.5, 10)], "up"),
    # b.c 刚好 = a.o (12), 非 <, 下沿仅相切未吞没, 应 False
    ("c_eq_open", [bar(12, 18.5, 11.5, 18), bar(20, 20.5, 11.5, 12)], "up"),
    # 两端都相切 (b.o=a.c 且 b.c=a.o), 严格不等号均不满足, 应 False
    ("both_touch", [bar(12, 18.5, 11.5, 18), bar(18, 18.6, 11.4, 12)], "up"),
    # b 是十字线 (开≈收), 既非阴也非阳吞没, 应 False
    ("b_doji", [bar(12, 18.5, 11.5, 18), bar(15, 20, 9, 15)], "up"),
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
