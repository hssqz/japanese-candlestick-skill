# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: separating-lines 第二层合成测试; 教科书典型(看涨/看跌) + 相似反例(混淆反击线) + 阈值边界
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型)
#   看涨(up):  a 黑[开20收10] → b 白[开20收28], 同开市价, b 看涨捉腰带(开=低/收=高)
#   看跌(down): a 白[开20收30] → b 黑[开20收12], 同开市价, b 看跌捉腰带(开=高/收=低)
# ============================================================================
POS = [
    # 看涨经典: 同开20, a 黑, b 白且开市即最低收市即最高(光脚白线)
    ("bull_classic", [bar(20, 20.3, 9.8, 10), bar(20, 28, 20, 28)], "up"),
    # 看涨变形: 开市价"几乎相同"(20 vs 20.04, 偏差0.2% < 0.3%), 仍成立
    ("bull_near_open", [bar(20, 20.2, 9.9, 10), bar(20.04, 28, 20.04, 28)], "up"),
    # 看涨 a 短实体小回调(不强求长实体): a 黑[开20收17], b 白光脚
    ("bull_short_a", [bar(20, 20.1, 16.8, 17), bar(20, 26, 20, 26)], "up"),
    # 看跌经典: 同开20, a 白, b 黑且开市即最高收市即最低(光头黑线)
    ("bear_classic", [bar(20, 30.2, 19.8, 30), bar(20, 20, 12, 12)], "down"),
    # 看跌变形: 开市价几乎相同(20 vs 19.96, 偏差0.2%), b 看跌捉腰带
    ("bear_near_open", [bar(20, 30, 19.9, 30), bar(19.96, 19.96, 11, 11)], "down"),
]

# ============================================================================
#  负例 (相似但不满足 / 随机)
# ============================================================================
NEG = [
    # 趋势 flat: 持续形态无语境
    ("trend_flat", [bar(20, 20.3, 9.8, 10), bar(20, 28, 20, 28)], "flat"),
    # 趋势 None
    ("trend_none", [bar(20, 20.3, 9.8, 10), bar(20, 28, 20, 28)], None),
    # 看涨但两根同色 (b 也是阴线, 非颜色相反)
    ("same_color", [bar(20, 20.3, 9.8, 10), bar(20, 20, 12, 12)], "up"),
    # 看涨但 b 颜色逆势(b 黑) —— 这是看跌捉腰带, 趋势 up 不匹配颜色
    ("b_wrong_color_up", [bar(20, 28.3, 19.8, 28), bar(20, 20, 12, 12)], "up"),
    # 同收市价而非同开市价 (这是反击线 counterattack, 不是分手线)
    #   a 黑[开20收10], b 白[开2收10]: 收市都=10, 开市20 vs 2 差很远
    ("counterattack_close", [bar(20, 20.3, 9.8, 10), bar(2, 11, 1.5, 10)], "up"),
    # 开市价差太远 (开20 vs 开22, 偏差10% >> 0.3%)
    ("open_far", [bar(20, 20.3, 9.8, 10), bar(22, 30, 22, 30)], "up"),
    # 看涨 b 白但有长上影 (收市远离最高, 非捉腰带)
    ("b_upper_shadow", [bar(20, 20.3, 9.8, 10), bar(20, 35, 20, 28)], "up"),
    # 看涨 b 白但有长下影 (开市非最低, 非捉腰带)
    ("b_lower_shadow", [bar(20, 28, 14, 10), bar(20, 28, 14, 28)], "up"),
    # 看跌 b 黑但颜色顺趋势错位: 趋势 down 却给阳线 b
    ("b_wrong_color_down", [bar(20, 20, 12, 12), bar(20, 30, 20, 30)], "down"),
    # 随机噪声 (两根十字感, 同开但都近十字)
    ("random", [bar(50, 52, 48, 49.5), bar(50, 52.5, 47, 51)], "up"),
]

# ============================================================================
#  边界例 (刚好不满足阈值, 应判 False)
# ============================================================================
BOUND = [
    # 开市价偏差刚好越过 NEAR_EQ(0.3%): a.o=20, b.o=20.07 => 0.07/20=0.35% >= 0.3% 应拒
    ("open_just_over_neareq", [bar(20, 20.2, 9.8, 10), bar(20.07, 28.07, 20.07, 28.07)], "up"),
    # b 上影 upper_r 刚好 = TINY_SHADOW_R(0.10): rng=10, upper=1
    #   b 白[开20收29], high=30 => upper=1, rng=10 => upper_r=0.10 恰好不 <
    ("b_upper_eq_tiny", [bar(20, 20.2, 9.8, 10), bar(20, 30, 20, 29)], "up"),
    # b 下影 lower_r 刚好 = TINY_SHADOW_R(0.10): rng=10, lower=1
    #   b 白[开21收29], low=20, high=30 => lower=1, rng=10 => lower_r=0.10 恰好不 <
    #   (开市价 21 vs a.o=20 偏差5% 也不满足, 双重不满足 → False)
    ("b_lower_eq_tiny", [bar(20, 20.2, 9.8, 10), bar(21, 30, 20, 29)], "up"),
    # 第一根 = 第二根同色临界: a 也是白线 (a.bull == b.bull) 应 False
    ("a_same_bull", [bar(20, 28, 20, 28), bar(20, 30, 20, 30)], "up"),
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
