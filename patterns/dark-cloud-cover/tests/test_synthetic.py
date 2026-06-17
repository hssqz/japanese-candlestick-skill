# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: dark-cloud-cover 第二层合成测试; 教科书典型 + 相似反例 + 阈值边界
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型): 上升趋势 + 长阳 + 阴线高开深扎过半未吞没
# ============================================================================
POS = [
    # 经典: a 长阳[10->20], b 高开21 收14 (扎入中点15以下, 高于a开10)
    ("classic", [bar(10, 20.5, 9.8, 20), bar(21, 21.5, 13.5, 14)], "up"),
    # 光头光脚版: a 实心[10->20] 无影, b 高开21 收12 (深扎接近a开)
    ("marubozu", [bar(10, 20, 10, 20), bar(21, 21, 12, 12)], "up"),
    # 刚好穿过中点一点点: a[10->20] mid=15, b 收 14.9
    ("just_below_mid", [bar(10, 20.3, 9.9, 20), bar(20.6, 21, 14.5, 14.9)], "up"),
    # 深扎几乎吞没但收市仍高于a开: a[10->20], b 收 10.5 (>a.o=10)
    ("deep_not_engulf", [bar(10, 20.4, 9.7, 20), bar(21, 21.6, 10.2, 10.5)], "up"),
]

# ============================================================================
#  负例 (相似但不满足 / 随机)
# ============================================================================
NEG = [
    # 非上升趋势 (下降): 方向语义不符
    ("trend_down", [bar(10, 20.5, 9.8, 20), bar(21, 21.5, 13.5, 14)], "down"),
    # 趋势 flat
    ("trend_flat", [bar(10, 20.5, 9.8, 20), bar(21, 21.5, 13.5, 14)], "flat"),
    # 第二根是阳线 (不是阴线)
    ("b_bullish", [bar(10, 20.5, 9.8, 20), bar(21, 22, 13, 21.5)], "up"),
    # 第二根未高开 (开在 a 最高价之下)
    ("no_gap_up", [bar(10, 20.5, 9.8, 20), bar(19.5, 20, 13.5, 14)], "up"),
    # 收市未穿过中点 (仅浅扎, b.c=16 > mid=15)
    ("shallow", [bar(10, 20.5, 9.8, 20), bar(21, 21.5, 15.8, 16)], "up"),
    # 完全吞没 a 实体 (b.c < a.o) => 看跌吞没, 非乌云
    ("full_engulf", [bar(10, 20.5, 9.8, 20), bar(21, 21.5, 8.5, 9)], "up"),
    # 第一根不是长阳 (小实体十字感)
    ("a_short", [bar(14, 20.5, 9.8, 15), bar(21, 21.5, 13.5, 14)], "up"),
    # 第一根是阴线
    ("a_bearish", [bar(20, 20.5, 9.8, 10), bar(21, 21.5, 13.5, 14)], "up"),
    # 随机噪声
    ("random", [bar(50, 52, 48, 49), bar(49, 53, 47, 51)], "up"),
]

# ============================================================================
#  边界例 (刚好不满足阈值, 应判 False)
# ============================================================================
BOUND = [
    # a.body_r 刚好 = LONG_BODY_R (0.60), 非 >, 应 False
    #   rng=10 (10..20), body=6 (12->18) => body_r=0.60 恰好不 >
    ("a_body_eq_thresh", [bar(12, 20, 10, 18), bar(21, 21.5, 13.5, 14)], "up"),
    # b.c 刚好 = a.mid (15), 非 <, 应 False
    ("c_eq_mid", [bar(10, 20.5, 9.8, 20), bar(21, 21.5, 14.8, 15)], "up"),
    # b.c 刚好 = a.o (10) 下界, 非 >, 完全吞没临界, 应 False
    ("c_eq_open", [bar(10, 20.5, 9.8, 20), bar(21, 21.5, 9.5, 10)], "up"),
    # b.o 刚好 = a.h (20.5), 非 >, 未真正跳空, 应 False
    ("o_eq_high", [bar(10, 20.5, 9.8, 20), bar(20.5, 21, 13.5, 14)], "up"),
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
