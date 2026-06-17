# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: tweezers-top 第二层合成测试; 教科书典型 + 相似反例 + 阈值边界
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型): 上升趋势 + 长阳 + 后一根小实体 + 两高点几乎相同
#  a.h ~= b.h (容差 < NEAR_EQ=0.3%)
# ============================================================================
POS = [
    # 经典: a 长阳[10->19.8] 高点20.0, b 小实体 高点20.0 平齐
    ("classic", [bar(10, 20.0, 9.8, 19.8), bar(19.0, 20.0, 18.6, 18.9)], "up"),
    # 第二根十字线(极小实体), 上影到达同一高点
    ("second_doji", [bar(10, 20.0, 9.8, 19.7), bar(18.5, 20.0, 18.4, 18.52)], "up"),
    # 第二根小阴线(颜色非强制), 高点 20.02 与 20.0 偏差 0.1% < 0.3%
    ("second_small_bear", [bar(10, 20.0, 9.7, 19.8), bar(19.5, 20.02, 19.2, 19.3)], "up"),
    # 高点偏差恰在容差内: a.h=20, b.h=20.05 => 0.25% < 0.3%
    ("near_eq_inside", [bar(10, 20.0, 9.9, 19.8), bar(19.3, 20.05, 19.1, 19.2)], "up"),
    # 第二根高点来自上影线(实体小, 长上影顶到前高), 流星感
    ("upper_shadow_match", [bar(10, 20.0, 9.8, 19.9), bar(18.0, 20.0, 17.9, 18.3)], "up"),
]

# ============================================================================
#  负例 (相似但不满足 / 随机)
# ============================================================================
NEG = [
    # 非上升趋势 (下降): 方向语义不符 -> 那是平头底部语境
    ("trend_down", [bar(10, 20.0, 9.8, 19.8), bar(19.0, 20.0, 18.6, 18.9)], "down"),
    # 趋势 flat
    ("trend_flat", [bar(10, 20.0, 9.8, 19.8), bar(19.0, 20.0, 18.6, 18.9)], "flat"),
    # 高点不相同 (b.h=21 比 a.h=20 高 5% >> 0.3%)
    ("high_diff", [bar(10, 20.0, 9.8, 19.8), bar(19.0, 21.0, 18.6, 18.9)], "up"),
    # 第一根不是长实体 (小实体, body_r < LONG_BODY_R)
    ("a_short_body", [bar(15, 20.0, 9.8, 16), bar(19.0, 20.0, 18.6, 18.9)], "up"),
    # 第二根是长实体 (body_r >= SMALL_BODY_R), 力量未被瓦解
    ("b_long_body", [bar(10, 20.0, 9.8, 19.8), bar(19.5, 20.0, 12.0, 12.5)], "up"),
    # 两根都长实体且高点同 -> 不构成"瓦解"的小实体收束
    ("both_long", [bar(10, 20.0, 9.8, 19.8), bar(19.8, 20.0, 11.0, 11.5)], "up"),
    # 高点相同但低点结构随机 + 第一根阴线小实体
    ("noise_short", [bar(19, 20.0, 18.5, 18.6), bar(18.7, 20.0, 18.3, 18.5)], "up"),
    # 纯随机噪声 (高点不一致)
    ("random", [bar(50, 52, 48, 49), bar(49, 53, 47, 51)], "up"),
]

# ============================================================================
#  边界例 (刚好不满足阈值, 应判 False)
# ============================================================================
BOUND = [
    # 高点偏差恰 = NEAR_EQ (0.3%): a.h=1000, b.h=1003 => 3/1000=0.003 精确, 非 <, 应 False
    #   (用整数比值规避浮点减法损失: 20.06-20.0 会算成 0.0599..872, 数值不干净)
    ("high_eq_neareq", [bar(900, 1000.0, 890, 998), bar(995, 1003.0, 992, 996)], "up"),
    # a.body_r 刚好 = LONG_BODY_R(0.60), 非 >, 应 False
    #   rng=10 (10..20), body=6 (12->18) => body_r=0.60
    ("a_body_eq_thresh", [bar(12, 20.0, 10.0, 18.0), bar(19.0, 20.0, 18.6, 18.9)], "up"),
    # b.body_r 刚好 = SMALL_BODY_R(0.34), 非 <, 应 False
    #   用整数比值: b rng=100 (900..1000), body=34 (940->974) => 0.34 精确
    #   (规避浮点: 19.34-18.66 会算成 0.6799..997 / 2 = 0.3399..986, 数值不干净)
    ("b_body_eq_thresh", [bar(900, 1000.0, 890, 998), bar(940, 1000.0, 900, 974)], "up"),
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
