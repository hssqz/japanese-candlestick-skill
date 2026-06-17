# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect()
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: thrusting 第二层合成测试; 教科书典型 + 相似反例(刺透家族邻档) + 阈值边界 + 趋势门控
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# 约定基准: a 长阴 [o=20 -> c=10], body=10, mid=15, a.c=10
#   thrusting 窗口: floor = a.c + 0.25*body = 12.5, ceiling = mid = 15 (不含)
#   合法 b.c ∈ [12.5, 15)
# ============================================================================
#  正例 (教科书典型): 下降 + 长阴 + 较长白阳刺入更深但未过中点
# ============================================================================
POS = [
    # 经典: a[20->10] mid=15, b 低开9 收 13.5 (窗口内, 比 in-neck 更深, 未过中点)
    ("classic", [bar(20, 20.2, 9.8, 10), bar(9, 14, 8.5, 13.5)], "down"),
    # 较长白阳, 收 14.5 (逼近中点但仍 <15)
    ("near_mid", [bar(20, 20.2, 9.8, 10), bar(8.5, 15, 8, 14.5)], "down"),
    # 收市恰在 floor 之上 12.6
    ("just_deep", [bar(20, 20.2, 9.8, 10), bar(9, 13.5, 8.5, 12.6)], "down"),
    # 不低开版 (开在 a 实体内 12 收 13.8): 家族"最好低开"非硬要件, 几何仍是插入线
    ("open_inside", [bar(20, 20.2, 9.8, 10), bar(12, 14.5, 11.5, 13.8)], "down"),
]

# ============================================================================
#  负例 (相似但违反单一要件 / 刺透家族邻档 / 随机)
# ============================================================================
NEG = [
    # 趋势非下降 (上升): 方向语义不符
    ("trend_up", [bar(20, 20.2, 9.8, 10), bar(9, 14, 8.5, 13.5)], "up"),
    # 趋势 flat
    ("trend_flat", [bar(20, 20.2, 9.8, 10), bar(9, 14, 8.5, 13.5)], "flat"),
    # piercing 邻档: 收过中点 (b.c=16 > mid=15) => 升级为刺透
    ("piercing", [bar(20, 20.2, 9.8, 10), bar(9, 16.5, 8.5, 16)], "down"),
    # on-neck 邻档: 收市贴 a.l (10.0 == a.c, 未刺入实体)
    ("on_neck", [bar(20, 20.2, 9.8, 10), bar(9, 11, 8.5, 10.0)], "down"),
    # in-neck 邻档: 仅稍入实体 (b.c=11.5 < floor 12.5)
    ("in_neck_shallow", [bar(20, 20.2, 9.8, 10), bar(9, 12, 8.5, 11.5)], "down"),
    # 第二根阴线 (非白)
    ("b_bearish", [bar(20, 20.2, 9.8, 10), bar(14, 14.5, 8, 13)], "down"),
    # 第二根只是十字/小实体: 即便收盘刺入较深, 也不是"较长白色实体"
    ("b_small_doji_like", [bar(20, 20.2, 9.8, 10), bar(12.6, 14.2, 10.8, 12.7)], "down"),
    # 第一根非长阴 (小实体)
    ("a_short", [bar(13, 20.2, 9.8, 12), bar(9, 14, 8.5, 13.5)], "down"),
    # 第一根阳线
    ("a_bullish", [bar(10, 20.2, 9.8, 20), bar(9, 14, 8.5, 13.5)], "down"),
    # 收市还在 a 实体下沿之下 (b.c=9.5 < a.c=10)
    ("below_body", [bar(20, 20.2, 9.8, 10), bar(8.5, 10, 8, 9.5)], "down"),
    # 随机噪声
    ("random", [bar(50, 52, 48, 51), bar(49, 53, 47, 49)], "down"),
]

# ============================================================================
#  边界例 (刚好在阈值临界, 应判 False)
# ============================================================================
BOUND = [
    # a.body_r 恰 = LONG_BODY_R(0.60), 非 >, 应 False
    #   rng=10(10..20), body=6(18->12) => body_r=0.60 恰好不 >
    ("a_body_eq_thresh", [bar(18, 20, 10, 12), bar(9, 14, 8.5, 13.5)], "down"),
    # b.c 恰 = a.mid(15) 上界, 非 <, 达中点即刺透, 应 False
    ("c_eq_mid", [bar(20, 20.2, 9.8, 10), bar(9, 15.5, 8.5, 15)], "down"),
    # b.c 恰 = floor(12.5) 下界, >= 成立, 应 True (临界正例)
    ("c_eq_floor", [bar(20, 20.2, 9.8, 10), bar(9, 13, 8.5, 12.5)], "down"),
    # b.c 略低于 floor(12.49), 应 False
    ("c_below_floor", [bar(20, 20.2, 9.8, 10), bar(9, 13, 8.5, 12.49)], "down"),
]


def run():
    # c_eq_floor 是临界正例, 单独并入正向期望
    pos_cases = POS + [c for c in BOUND if c[0] == "c_eq_floor"]
    neg_cases = NEG + [c for c in BOUND if c[0] != "c_eq_floor"]

    pos_hit = sum(detect(b, t) for _, b, t in pos_cases)
    neg_hit = sum(detect(b, t) for _, b, t in neg_cases)

    for name, b, t in pos_cases:
        assert detect(b, t), f"POS MISS: {name}"
    for name, b, t in neg_cases:
        assert not detect(b, t), f"NEG FALSE-POS: {name}"

    allgreen = (pos_hit == len(pos_cases)) and (neg_hit == 0)
    print(f"POS {pos_hit}/{len(pos_cases)} NEG {len(neg_cases) - neg_hit}/{len(neg_cases)}")
    print("ALL GREEN" if allgreen else "FAILED")
    return allgreen


if __name__ == "__main__":
    ok = run()
    sys.exit(0 if ok else 1)
