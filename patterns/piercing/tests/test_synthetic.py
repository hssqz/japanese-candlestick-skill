# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: piercing 第二层合成测试; 教科书典型 + 相似反例 + 阈值边界
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型): 下降趋势 + 长阴 + 阳线低开深刺过半未吞没
#  约定: a 为阴线 o>c, a.mid=(o+c)/2
# ============================================================================
POS = [
    # 经典: a 长阴[20->10] mid=15, b 低开9 收16 (刺过中点15, 低于a开20)
    ("classic", [bar(20, 20.2, 9.8, 10), bar(9, 16.5, 8.5, 16)], "down"),
    # 光头光脚版: a 实心[20->10] 无影, b 低开9 收18 (深刺接近a开)
    ("marubozu", [bar(20, 20, 10, 10), bar(9, 18, 9, 18)], "down"),
    # 刚好穿过中点一点点: a[20->10] mid=15, b 收 15.1
    ("just_above_mid", [bar(20, 20.1, 9.7, 10), bar(9.4, 16, 9, 15.1)], "down"),
    # 深刺几乎吞没但收市仍低于a开: a[20->10], b 收 19.5 (<a.o=20)
    ("deep_not_engulf", [bar(20, 20.3, 9.6, 10), bar(9, 19.8, 8.4, 19.5)], "down"),
]

# ============================================================================
#  负例 (相似但不满足 / 随机)
# ============================================================================
NEG = [
    # 非下降趋势 (上升): 方向语义不符
    ("trend_up", [bar(20, 20.2, 9.8, 10), bar(9, 16.5, 8.5, 16)], "up"),
    # 趋势 flat
    ("trend_flat", [bar(20, 20.2, 9.8, 10), bar(9, 16.5, 8.5, 16)], "flat"),
    # 第二根是阴线 (不是阳线)
    ("b_bearish", [bar(20, 20.2, 9.8, 10), bar(9, 10, 8, 8.5)], "down"),
    # 第二根未低开 (开在 a 最低价之上)
    ("no_gap_down", [bar(20, 20.2, 9.8, 10), bar(10.5, 16.5, 10, 16)], "down"),
    # 收市未穿过中点 (仅浅刺, b.c=14 < mid=15)
    ("shallow", [bar(20, 20.2, 9.8, 10), bar(9, 14.2, 8.5, 14)], "down"),
    # 完全吞没 a 实体 (b.c > a.o) => 看涨吞没, 非刺透
    ("full_engulf", [bar(20, 20.2, 9.8, 10), bar(9, 21.5, 8.5, 21)], "down"),
    # 第一根不是长阴 (小实体十字感)
    ("a_short", [bar(15, 20.2, 9.8, 14), bar(9, 16.5, 8.5, 16)], "down"),
    # 第一根是阳线
    ("a_bullish", [bar(10, 20.2, 9.8, 20), bar(9, 16.5, 8.5, 16)], "down"),
    # 随机噪声
    ("random", [bar(50, 52, 48, 51), bar(49, 53, 47, 49)], "down"),
]

# ============================================================================
#  边界例 (刚好不满足阈值, 应判 False)
# ============================================================================
BOUND = [
    # a.body_r 刚好 = LONG_BODY_R (0.60), 非 >, 应 False
    #   rng=10 (10..20), body=6 (18->12) => body_r=0.60 恰好不 >
    ("a_body_eq_thresh", [bar(18, 20, 10, 12), bar(9, 16.5, 8.5, 16)], "down"),
    # b.c 刚好 = a.mid (15), 非 >, 应 False
    ("c_eq_mid", [bar(20, 20.2, 9.8, 10), bar(9, 16, 8.5, 15)], "down"),
    # b.c 刚好 = a.o (20) 上界, 非 <, 完全吞没临界, 应 False
    ("c_eq_open", [bar(20, 20.2, 9.8, 10), bar(9, 20.5, 8.5, 20)], "down"),
    # b.o 刚好 = a.l (9.8), 非 <, 未真正跳空, 应 False
    ("o_eq_low", [bar(20, 20.2, 9.8, 10), bar(9.8, 16.5, 9, 16)], "down"),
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
