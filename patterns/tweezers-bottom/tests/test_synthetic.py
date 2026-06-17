# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: tweezers-bottom 第二层合成测试; 教科书典型 + 相似反例 + 阈值边界
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型): 下降趋势 + 第一根长实体 + 第二根小实体 + 两低点几乎相同
#  低点对齐取 10.0 (rng=10 时 NEAR_EQ=0.3% => 容差约 0.03)
# ============================================================================
POS = [
    # 经典: a 长阴[20->10] (body_r=1.0), b 小实体[10.5..11] 低点同为10
    ("classic", [bar(20, 20.2, 10, 10), bar(11, 11.5, 10, 10.5)], "down"),
    # 第二根为锤子线 (小实体+长下影, 低点同为10): 看涨子形态叠加, 原文图6.12
    ("b_hammer", [bar(20, 20, 10, 10), bar(13, 13.3, 10, 13)], "down"),
    # 第二根为十字线 (实体极小, 低点同10): 原文"既可由十字线构成"
    ("b_doji", [bar(20, 20.5, 10, 10), bar(12, 14, 10, 12.1)], "down"),
    # 第二根小阳线, 低点略高一丝仍在容差内 (10 vs 10.02, diff/10=0.2%<0.3%)
    ("near_eq_within", [bar(20, 20.3, 10, 10), bar(11, 12, 10.02, 11.5)], "down"),
    # 第二根小阴线 (颜色非强制), 低点同10
    #   a rng=10 (10..20) body=9.5(开19.5收10) body_r~0.95; b rng=4 body=0.5 body_r=0.125
    ("b_small_bear", [bar(19.5, 20, 10, 10), bar(12.5, 14, 10, 12)], "down"),
]

# ============================================================================
#  负例 (相似但不满足 / 随机)
# ============================================================================
NEG = [
    # 非下降趋势 (上升): 方向语义不符
    ("trend_up", [bar(20, 20.2, 10, 10), bar(11, 11.5, 10, 10.5)], "up"),
    # 趋势 flat
    ("trend_flat", [bar(20, 20.2, 10, 10), bar(11, 11.5, 10, 10.5)], "flat"),
    # 两低点差太多 (a.l=10, b.l=11, diff/10=10% >> 0.3%): 不平齐
    ("lows_apart", [bar(20, 20.2, 10, 10), bar(13, 13.5, 11, 12.5)], "down"),
    # 第一根非长实体 (小实体十字感): rng=10 body=2 body_r=0.2
    ("a_short_body", [bar(13, 20, 10, 11), bar(11, 11.5, 10, 10.5)], "down"),
    # 第二根非小实体 (大实体): 力量未被瓦解, 两根都是长实体
    ("b_long_body", [bar(20, 20.2, 10, 10), bar(18, 18.2, 10, 10.3)], "down"),
    # 两根锤子线低点近似但第一根非长实体 (原文图6.16 戴尔反例 -> 变体非常规)
    ("two_hammers", [bar(12, 12.5, 10, 11.5), bar(12, 12.4, 10, 11.6)], "down"),
    # 随机噪声: 低点不齐 + 趋势下
    ("random", [bar(50, 52, 45, 47), bar(46, 49, 41, 43)], "down"),
    # 低点齐但第一根小实体且第二根大实体 (全反)
    ("inverted", [bar(11, 12, 10, 10.5), bar(20, 20.2, 10, 10.1)], "down"),
]

# ============================================================================
#  边界例 (刚好不满足阈值, 应判 False)
# ============================================================================
BOUND = [
    # a.body_r 刚好 = LONG_BODY_R (0.60), 非 >, 应 False
    #   rng=10 (10..20), body=6 (开18->收12) => body_r=0.60 恰好不 >
    ("a_body_eq_thresh", [bar(18, 20, 10, 12), bar(11, 11.5, 10, 10.5)], "down"),
    # b.body_r 刚好 = SMALL_BODY_R (0.34), 非 <, 应 False
    #   b rng=10 (10..20), body=3.4 => body_r=0.34 恰好不 <
    ("b_body_eq_thresh", [bar(20, 20.2, 10, 10), bar(13.4, 20, 10, 10)], "down"),
    # 低点差刚过 NEAR_EQ (0.3%): a.l=10, b.l=10.031 => diff/10=0.0031 >= 0.003, 应 False
    ("low_diff_over_neareq", [bar(20, 20.2, 10, 10), bar(11, 12, 10.031, 11.5)], "down"),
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
