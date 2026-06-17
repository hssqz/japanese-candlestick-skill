# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); sys.path 指向 hammer/
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: patterns/hammer/tests 第二层验证; 教科书典型 vs 相似不满足的可分性证明
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ── 正例: 教科书典型锤子线 (下跌后, 小实体居顶, 长下影, 上影近无) ──
POS = [
    # 白实体锤子: 实体 [10,11] 居顶, 下影 9 (=body 9倍), 无上影
    ("white hammer, no upper",      [bar(10.0, 11.0, 1.0, 10.9)]),
    # 黑实体锤子: 实体 [10.5,10] 居顶, 下影 8 (=body 16倍), 上影 0.1
    ("black hammer, tiny upper",    [bar(10.5, 10.6, 2.0, 10.0)]),
    # 下影恰好 2 倍实体 (边界达标): body=1, lower=2, 上影 0
    ("lower exactly 2x body",       [bar(11.0, 12.0, 9.0, 12.0)]),
    # 实体略大但仍 < SMALL_BODY_R(0.34): rng=10, body=3(0.3), lower=7, upper=0
    ("small-ish body within limit", [bar(13.0, 13.0, 3.0, 10.0)]),
    # 收于最高=力量线: 上影=0, 下影远超 2 倍
    ("close at high, power line",   [bar(20.2, 20.5, 15.0, 20.5)]),
]

# ── 负例: 随机 / 相似但不满足某一条 ──
NEG = [
    # 长实体大阳线 (body_r 过大, 非小实体)
    ("big bull body",        [bar(10.0, 20.0, 9.5, 19.5)]),
    # 流星形: 长上影线 + 小实体居底 (上影违反, 是倒锤/流星不是锤子)
    ("shooting-star shape",  [bar(10.1, 18.0, 10.0, 10.2)]),
    # 长上影 (upper_r 超 TINY_SHADOW_R): rng=10, upper=3
    ("long upper shadow",    [bar(10.5, 13.0, 3.0, 10.0)]),
    # 下影不足 2 倍实体: body=2, lower=3.9 (<4), 且 OHLC 合法
    ("short lower shadow",   [bar(10.0, 12.0, 6.1, 12.0)]),
    # 十字线 (doji): 几乎无实体, 上下影对称 (非锤子)
    ("symmetric doji",       [bar(10.0, 12.0, 8.0, 10.0)]),
    # 一字线退化 (无振幅)
    ("flat line",            [bar(10.0, 10.0, 10.0, 10.0)]),
    # 纺锤线: 小实体居中, 上下影均长 (上影违反 near-no-upper)
    ("spinning top",         [bar(10.0, 13.0, 7.0, 10.3)]),
    # 长度!=1 (多根输入)
    ("two bars",             [bar(10.0, 11.0, 1.0, 10.9), bar(10.0, 11.0, 1.0, 10.9)]),
]

# ── 边界例: 刚好不满足阈值, 必须判 False ──
BOUND = [
    # body_r 恰等于 SMALL_BODY_R(0.34) -> 严格小于, 不达标: rng=10 body=3.4
    ("body_r == 0.34 (not <)",   [bar(13.4, 13.4, 3.4, 10.0)]),
    # upper_r 恰等于 TINY_SHADOW_R(0.10) -> 严格小于, 不达标: rng=10 upper=1
    ("upper_r == 0.10 (not <)",  [bar(11.0, 12.0, 2.0, 11.0)]),
    # 下影 = 1.99 倍实体 (差一点不到 2 倍): body=1, lower=1.99
    ("lower 1.99x body",         [bar(11.0, 12.0, 9.01, 12.0)]),
    # 趋势前提违反: 几何是完美锤子但 trend='up' -> 该叫上吊线, detect 须拒
    ("perfect shape but up",     [bar(10.0, 11.0, 1.0, 10.9)], "up"),
]


def run():
    pos_hit = sum(1 for name, b in POS if detect(b, trend="down"))
    for name, b in POS:
        assert detect(b, trend="down"), f"POS miss: {name}"

    neg_fp = 0
    for name, b in NEG:
        if detect(b, trend="down"):
            neg_fp += 1
            print(f"  NEG false-positive: {name}")
    assert neg_fp == 0, "NEG has false positives"

    bound_fp = 0
    for item in BOUND:
        name, b = item[0], item[1]
        tr = item[2] if len(item) > 2 else "down"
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
