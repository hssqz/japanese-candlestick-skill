# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: harami-bearish 第二层合成测试; 教科书典型 + 相似反例 + 阈值/相切边界
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例 (教科书典型): 上升趋势 + 长白母线 + 小实体子线含于母线实体内
#  母线 a 取 阳[10 -> 20] (body_r=1.0, 远超 LONG_BODY_R=0.60)
# ============================================================================
POS = [
    # 经典: a 长白[10->20], b 小阴纺锤 开16 收14, 长上下影 (16,14 均在 (10,20) 内)
    ("classic_black_child", [bar(10, 20.5, 9.5, 20), bar(16, 18.5, 11.5, 14)], "up"),
    # 子线同向(白): a 长白[10->20], b 小阳纺锤 开14 收16 (颜色不强制相反)
    ("white_child", [bar(10, 20.5, 9.5, 20), bar(14, 18.5, 11.5, 16)], "up"),
    # 十字孕线: b 缩成十字 开=15.05 收=14.95 (body_r 极小, 均内含)
    ("cross_child", [bar(10, 20.5, 9.5, 20), bar(15.05, 18, 13, 14.95)], "up"),
    # 子线上影超越母线高点仍成立 (只论实体): b 实体[16->14], 上影窜到 24
    ("child_upper_shadow_out", [bar(10, 20.4, 9.6, 20), bar(16, 24, 13, 14)], "up"),
    # 子线小实体贴近母线收市端: b 开18.5 收17.5, 影线撑出小 body_r (仍在 (10,20) 内)
    ("small_near_top", [bar(10, 20.6, 9.4, 20), bar(18.5, 19.5, 15.5, 17.5)], "up"),
]

# ============================================================================
#  负例 (相似但违反单一要件)
# ============================================================================
NEG = [
    # 趋势=下降: 方向语义不符
    ("trend_down", [bar(10, 20.5, 9.5, 20), bar(18, 18.8, 11.5, 12)], "down"),
    # 趋势=flat
    ("trend_flat", [bar(10, 20.5, 9.5, 20), bar(18, 18.8, 11.5, 12)], "flat"),
    # 母线非白(阴): a 阴[20->10]
    ("a_bearish", [bar(20, 20.5, 9.5, 10), bar(18, 18.8, 11.5, 12)], "up"),
    # 母线非长实体: a 阳但 body_r=0.5 < 0.60 (开14 收16 全幅4)
    ("a_not_long", [bar(14, 18, 14, 16), bar(15.3, 15.8, 14.7, 14.8)], "up"),
    # 子线非小实体: b 也是长实体 body_r 高 (开18 收12 全幅~6.4, body_r~0.94)
    ("b_not_small", [bar(10, 20.5, 9.5, 20), bar(18, 18.2, 11.8, 12)], "up"),
    # 子线实体未内含(下沿越界): b 收市 8 < a 开市 10
    ("b_close_below", [bar(10, 20.5, 9.5, 20), bar(15, 16, 7.5, 8)], "up"),
    # 子线实体未内含(上沿越界): b 开市 22 > a 收市 20
    ("b_open_above", [bar(10, 20.5, 9.5, 20), bar(22, 22.5, 19, 21)], "up"),
    # 吞没格局(后长前短长包小): 与孕线前后颠倒, 不该命中孕线
    ("engulfing_shape", [bar(15, 16.5, 14.5, 16), bar(18, 18.5, 9.5, 10)], "up"),
    # 随机噪声
    ("random", [bar(50, 52, 48, 49), bar(49, 53, 47, 51)], "up"),
]

# ============================================================================
#  边界例 (相切/临界, 严格内含 → 应判 False)
# ============================================================================
BOUND = [
    # b.o 刚好 = a.c (20): 上沿相切非内含, 应 False
    ("o_eq_top", [bar(10, 20.5, 9.5, 20), bar(20, 20.2, 13, 14)], "up"),
    # b.c 刚好 = a.o (10): 下沿相切非内含, 应 False
    ("c_eq_bottom", [bar(10, 20.5, 9.5, 20), bar(16, 16.5, 9.8, 10)], "up"),
    # 子线实体恰等于母线实体 (b.o=10 b.c=20): 等于不算内含, 应 False (且 body 也不小)
    ("equal_body", [bar(10, 20.5, 9.5, 20), bar(10, 20.5, 9.5, 20)], "up"),
    # 母线 body_r 恰在阈值边缘下方: body_r 略 < 0.60 应 False
    #   开13 收17 全幅 (9->20.3)=11.3 -> body_r ~0.354 < 0.60
    ("a_body_below_th", [bar(13, 20.3, 9, 17), bar(15, 16, 14, 14.5)], "up"),
]


def run():
    pos_hit = sum(detect(b, t) for _, b, t in POS)
    neg_hit = sum(detect(b, t) for _, b, t in NEG)
    bnd_hit = sum(detect(b, t) for _, b, t in BOUND)

    for name, b, t in POS:
        assert detect(b, t), f"POS MISS: {name}"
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
