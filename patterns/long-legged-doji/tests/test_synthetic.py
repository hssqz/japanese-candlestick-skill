# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); sys.path 指向 long-legged-doji/
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: patterns/long-legged-doji/tests 第二层验证; 双长影十字 vs 短影十字/单影退化的可分性证明
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ── 正例: 教科书典型长腿十字线 (黄包车夫线) ──
# 开≈收的横线居中, 上下影皆长 → 大幅震荡后收回原点, 失去方向感。
POS = [
    # 完美对称长腿十字: 开=收=5, 上影5 下影5 (各占全幅 0.5), body=0
    ("perfect symmetric LLD",      [bar(5.0, 10.0, 0.0, 5.0)]),
    # 开收差几个基本单位仍算十字: 开10 收10.05 (body_r≈0.005), 上影~5 下影~5
    ("near-equal open/close",      [bar(10.0, 15.05, 5.0, 10.05)]),
    # 实体略偏上但上下影仍皆长: rng=20 body=1(0.05) upper=9(0.45) lower=10(0.5)
    ("body high-ish, both legs",   [bar(15.0, 25.0, 5.0, 16.0)]),
    # 上影偏长下影刚过门槛: rng=10 upper=6(0.6) lower=3.5(0.35) body=0.5(0.05)
    ("upper long, lower just over", [bar(3.5, 10.0, 0.0, 4.0)]),
    # 黑实体微弱版: 开10.04 收10 (body_r≈0.004) 上影~5 下影~5
    ("tiny black doji, both legs", [bar(10.04, 15.0, 5.0, 10.0)]),
]

# ── 负例: 随机 / 相似但不满足某一条 ──
# 几何铁律: doji(开≈收) 时 upper+lower≈rng, 对称十字天然就是长腿。
# 故"非长腿的标准十字"必须至少一侧影线未越过 LONG_SHADOW_R, 由 doji 兜底。
NEG = [
    # 标准短影十字: body 占 0.4 腾不出双长影 (upper 0.3 不严格大于门槛, lower 0.3 同)
    # rng=10 body=4 upper=3 lower=3 → 上下影皆恰 0.30, 非"长长" → 非长腿
    ("standard short doji",   [bar(3.0, 10.0, 0.0, 7.0)]),
    # 蜻蜓十字 (dragonfly): 仅长下影, 上影近无 → 缺一条腿
    ("dragonfly (no upper)",  [bar(10.0, 10.1, 2.0, 10.0)]),
    # 墓碑十字 (gravestone): 仅长上影, 下影近无 → 缺一条腿
    ("gravestone (no lower)", [bar(10.0, 18.0, 9.9, 10.0)]),
    # 大风大浪线 (high-wave): 双长影但实体过大 (body_r 0.2 >= 0.10) → 非十字
    ("high-wave big body",    [bar(8.0, 18.0, 0.0, 12.0)]),
    # 长实体大阳线: body 占满全幅, 无影 → 完全不沾边
    ("big bull body",         [bar(2.0, 20.0, 1.5, 19.5)]),
    # 纺锤线: 小实体但实体偏大 (body_r 0.2 >= 0.10) → 非十字
    ("spinning top",          [bar(10.0, 13.0, 7.0, 11.0)]),
    # 一字线退化 (无振幅)
    ("flat line",             [bar(10.0, 10.0, 10.0, 10.0)]),
    # 长度!=1 (多根输入)
    ("two bars",              [bar(5.0, 10.0, 0.0, 5.0), bar(5.0, 10.0, 0.0, 5.0)]),
    # 锤子线: 长下影 + 小实体居顶, 上影近无 (只一条腿)
    ("hammer shape",          [bar(9.5, 10.0, 1.0, 9.8)]),
]

# ── 边界例: 刚好不满足阈值, 必须判 False ──
# 注: doji 开≈收时 upper+lower≈rng, 故"两影皆恰 0.30"几何不可达 (和必≈1.0);
#     可达的临界是单影卡在门槛, 由小实体腾出空间让另一影补足全幅。
BOUND = [
    # body_r 恰等于 DOJI_BODY_R(0.10) → 须严格小于, 不达标: rng=10 body=1 上下影各~4.5
    ("body_r == 0.10 (not <)",   [bar(5.0, 10.0, 0.0, 6.0)]),
    # upper_r 恰等于 LONG_SHADOW_R(0.30) → 须严格大于, 不达标: rng=10 upper=3 lower=6 body=1
    ("upper_r == 0.30 (not >)",  [bar(6.0, 10.0, 0.0, 7.0)]),
    # lower_r 恰等于 LONG_SHADOW_R(0.30) → 须严格大于, 不达标: rng=10 lower=3 upper=6 body=1
    ("lower_r == 0.30 (not >)",  [bar(3.0, 10.0, 0.0, 4.0)]),
]


def run():
    pos_hit = sum(1 for name, b in POS if detect(b))
    for name, b in POS:
        assert detect(b), f"POS miss: {name}"

    neg_fp = 0
    for name, b in NEG:
        if detect(b):
            neg_fp += 1
            print(f"  NEG false-positive: {name}")
    assert neg_fp == 0, "NEG has false positives"

    bound_fp = 0
    for item in BOUND:
        name, b = item[0], item[1]
        if detect(b):
            bound_fp += 1
            print(f"  BOUND false-positive: {name}")
    assert bound_fp == 0, "BOUND has false positives"

    total_neg = len(NEG) + len(BOUND)
    neg_pass = total_neg - neg_fp - bound_fp
    allgreen = (pos_hit == len(POS)) and (neg_pass == total_neg)
    print(f"POS {pos_hit}/{len(POS)} NEG {neg_pass}/{total_neg}")
    print("ALL GREEN" if allgreen else "FAILED")
    return allgreen


if __name__ == "__main__":
    ok = run()
    sys.exit(0 if ok else 1)
