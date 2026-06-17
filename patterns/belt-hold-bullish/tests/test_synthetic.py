# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); sys.path 指向 belt-hold-bullish/
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: patterns/belt-hold-bullish/tests 第二层验证; 开盘光脚阳线 vs 相似不满足的可分性证明
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ── 正例: 教科书典型看涨捉腰带 (下跌后, 白长实体, 开=最低光脚, 收贴最高) ──
POS = [
    # 完美光脚阳线: 开=低, 收=高, 无上下影, body_r=1.0
    ("perfect bare-foot bull",   [bar(10.0, 20.0, 10.0, 20.0)]),
    # 极短下影 + 收=高: lower=0.05/10.05=0.005, upper=0, body_r=0.995
    ("tiny lower, close at high", [bar(10.0, 20.0, 9.95, 20.0)]),
    # 极短上影 + 开=低: upper=0.05/10.05=0.005, lower=0, body_r=0.995
    ("tiny upper, open at low",   [bar(10.0, 20.05, 10.0, 20.0)]),
    # 双侧极短影 + 长实体: rng=10, body=9.6(0.96), lower=0.2, upper=0.2
    ("both tiny shadows",        [bar(10.2, 20.0, 10.0, 19.8)]),
    # body_r 恰好高于 0.60 一线: rng=10, body=7(0.7), lower=0.5, upper=2.5? 不行 upper超
    # 改: rng=10 body=7 lower=0.5(0.05) upper=2.5(0.25)超界 -> 重构
    # 高价位力量线: 开=低收=高, body_r=1
    ("high-price power line",    [bar(99.0, 110.0, 99.0, 110.0)]),
]

# ── 负例: 随机 / 相似但违反某一条 ──
NEG = [
    # 阴线 (bear): 开高收低, 几何对称但颜色错 -> 应为看跌捉腰带不是看涨
    ("bear belt-hold shape",     [bar(20.0, 20.0, 10.0, 10.0)]),
    # 长下影 (lower_r 超界): rng=10 body=7(0.7) lower=3(0.3) upper=0 -> 非光脚
    ("long lower shadow",        [bar(13.0, 20.0, 10.0, 20.0)]),
    # 长上影 (upper_r 超界): rng=10 body=7(0.7) upper=3(0.3) lower=0 -> 收离最高远
    ("long upper shadow",        [bar(10.0, 20.0, 10.0, 17.0)]),
    # 短实体 (body_r 不足): rng=10 body=4(0.4) lower=0 upper=6 -> 非长实体且上影超
    ("short body",               [bar(10.0, 20.0, 10.0, 14.0)]),
    # 纺锤线: 小实体居中, 上下影均长
    ("spinning top",             [bar(13.0, 17.0, 10.0, 14.0)]),
    # 十字线: 几乎无实体
    ("doji",                     [bar(15.0, 18.0, 12.0, 15.05)]),
    # 一字线退化 (无振幅)
    ("flat line",                [bar(10.0, 10.0, 10.0, 10.0)]),
    # 长度!=1 (多根输入)
    ("two bars",                 [bar(10.0, 20.0, 10.0, 20.0), bar(10.0, 20.0, 10.0, 20.0)]),
]

# ── 边界例: 刚好不满足阈值, 必须判 False ──
BOUND = [
    # body_r 恰等于 LONG_BODY_R(0.60) -> 严格大于, 不达标: rng=10 body=6
    ("body_r == 0.60 (not >)",   [bar(10.0, 20.0, 10.0, 16.0)]),
    # lower_r 恰等于 TINY_SHADOW_R(0.10) -> 严格小于, 不达标: rng=10 lower=1 body=7
    ("lower_r == 0.10 (not <)",  [bar(11.0, 20.0, 10.0, 18.0)]),
    # upper_r 恰等于 TINY_SHADOW_R(0.10) -> 严格小于, 不达标: rng=10 upper=1 body=7
    ("upper_r == 0.10 (not <)",  [bar(10.0, 20.0, 10.0, 19.0)]),
    # 趋势前提违反: 几何完美光脚阳线但 trend='up' -> 该叫看跌捉腰带语境, detect 须拒
    ("perfect shape but up",     [bar(10.0, 20.0, 10.0, 20.0)], "up"),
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
