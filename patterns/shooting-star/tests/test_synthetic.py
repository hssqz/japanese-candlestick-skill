# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); sys.path 指向 shooting-star/
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: patterns/shooting-star/tests 第二层验证; 教科书典型 vs 相似不满足的可分性证明
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ── 正例: 教科书典型流星线 (上冲后, 小实体居底, 长上影, 下影近无) ──
# 几何 = 上吊线上下翻转: 实体贴近最低价, 高高的上影是失败上攻被排斥的痕迹。
POS = [
    # 白实体流星: 实体 [1,1.1] 居底, 上影 9.9 (远超 body 2倍), 下影 0
    ("white shooting-star, no lower",   [bar(1.0, 11.0, 1.0, 1.1)]),
    # 黑实体流星: 实体 [2.5,2] 居底, 上影 ~8 (=body 16倍), 下影 0.1 极短
    ("black shooting-star, tiny lower", [bar(2.5, 10.6, 1.9, 2.0)]),
    # 上影恰好 2 倍实体 (边界达标): body=1, upper=2, 下影 0
    ("upper exactly 2x body",           [bar(3.0, 5.0, 2.0, 2.0)]),
    # 实体略大但仍 < SMALL_BODY_R(0.34): rng=10, body=3(0.3), upper=7, lower=0
    ("small-ish body within limit",     [bar(3.0, 13.0, 3.0, 6.0)]),
    # 收于最低=极弱线: 下影=0, 上影远超 2 倍, 实体贴底
    ("close at low, weak line",         [bar(15.5, 20.5, 15.0, 15.0)]),
]

# ── 负例: 随机 / 相似但不满足某一条 ──
NEG = [
    # 长实体大阳线 (body_r 过大, 非小实体)
    ("big bull body",        [bar(10.0, 20.0, 9.5, 19.5)]),
    # 上吊/锤子形: 长下影线 + 小实体居顶 (下影违反 near-no-lower, 上影不足)
    ("hanging-man shape",    [bar(10.0, 11.0, 1.0, 10.9)]),
    # 长下影 (lower_r 超 TINY_SHADOW_R): rng=10, lower=3
    ("long lower shadow",    [bar(13.0, 13.0, 3.0, 10.0)]),
    # 上影不足 2 倍实体: body=2, upper=1
    ("short upper shadow",   [bar(10.0, 13.0, 9.0, 12.0)]),
    # 十字线 (doji): 几乎无实体, 上下影对称 (非流星)
    ("symmetric doji",       [bar(10.0, 12.0, 8.0, 10.0)]),
    # 一字线退化 (无振幅)
    ("flat line",            [bar(10.0, 10.0, 10.0, 10.0)]),
    # 纺锤线: 小实体居中, 上下影均长 (下影违反 near-no-lower)
    ("spinning top",         [bar(10.0, 13.0, 7.0, 10.3)]),
    # 长度!=1 (多根输入)
    ("two bars",             [bar(1.0, 11.0, 1.0, 1.1), bar(1.0, 11.0, 1.0, 1.1)]),
]

# ── 边界例: 刚好不满足阈值, 必须判 False ──
BOUND = [
    # body_r 恰等于 SMALL_BODY_R(0.34) -> 严格小于, 不达标: rng=10 body=3.4
    ("body_r == 0.34 (not <)",   [bar(3.0, 13.0, 3.0, 6.4)]),
    # lower_r 恰等于 TINY_SHADOW_R(0.10) -> 严格小于, 不达标: rng=10 lower=1
    ("lower_r == 0.10 (not <)",  [bar(2.0, 11.0, 1.0, 2.5)]),
    # 上影 = 1.99 倍实体 (差一点不到 2 倍): body=1, upper=1.99
    ("upper 1.99x body",         [bar(2.0, 4.99, 2.0, 3.0)]),
    # 趋势前提违反: 几何是完美流星但 trend='down' -> 该叫倒锤子线, detect 须拒
    ("perfect shape but down",   [bar(1.0, 11.0, 1.0, 1.1)], "down"),
    # 趋势前提违反: 完美几何但 trend='flat' (无上冲行情) -> 须拒
    ("perfect shape but flat",   [bar(1.0, 11.0, 1.0, 1.1)], "flat"),
]


def run():
    pos_hit = sum(1 for name, b in POS if detect(b, trend="up"))
    for name, b in POS:
        assert detect(b, trend="up"), f"POS miss: {name}"

    neg_fp = 0
    for name, b in NEG:
        if detect(b, trend="up"):
            neg_fp += 1
            print(f"  NEG false-positive: {name}")
    assert neg_fp == 0, "NEG has false positives"

    bound_fp = 0
    for item in BOUND:
        name, b = item[0], item[1]
        tr = item[2] if len(item) > 2 else "up"
        if detect(b, trend=tr):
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
