# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); sys.path 指向 doji/
[OUTPUT]: 合成正/负/边界例断言; __main__ 打印 "POS x/x NEG y/y" 与全绿判定
[POS]: patterns/doji/tests 第二层验证; 标准十字线 vs 墓碑/蜻蜓/小实体/一字线的可分性证明
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ── 正例: 教科书典型标准十字线 (开≈收, 上下影皆存在) ──
POS = [
    # 完美十字线: 开=收=10, 上影 2 下影 2, body_r=0
    ("perfect symmetric doji",   [bar(10.0, 12.0, 8.0, 10.0)]),
    # 开收仅差几分 (灵活性): 开 10.00 收 10.02, rng=4 body_r=0.005
    ("near-equal open/close",    [bar(10.00, 12.00, 8.00, 10.02)]),
    # 偏上影长但下影仍存在: rng=10 上影 7 下影 3 body_r≈0
    ("longer upper, lower kept", [bar(10.0, 17.0, 7.0, 10.0)]),
    # 偏下影长但上影仍存在: rng=10 下影 7 上影 3 body_r≈0
    ("longer lower, upper kept", [bar(10.0, 13.0, 3.0, 10.0)]),
    # body_r 略小于 0.10 边界内: rng=10 body=0.9 上影/下影各约 4.5
    ("tiny body within limit",   [bar(10.0, 14.55, 4.65, 10.9)]),
]

# ── 负例: 随机 / 相似但不满足某一条 ──
NEG = [
    # 墓碑十字线: 仅上影, 下影近无 (违反"下影存在")
    ("gravestone (no lower)", [bar(10.0, 14.0, 9.95, 10.0)]),
    # 蜻蜓十字线: 仅下影, 上影近无 (违反"上影存在")
    ("dragonfly (no upper)",  [bar(10.0, 10.05, 6.0, 10.0)]),
    # 小实体纺锤线: body_r 超 DOJI_BODY_R (0.10) 但上下影齐 (非十字)
    ("spinning top body",     [bar(10.0, 13.0, 7.0, 11.5)]),
    # 长实体大阳线: body 占满 (非十字)
    ("big bull body",         [bar(10.0, 20.0, 9.5, 19.5)]),
    # 长实体大阴线
    ("big bear body",         [bar(19.5, 20.0, 9.5, 10.0)]),
    # 一字线退化 (无振幅, rng=0)
    ("flat line",             [bar(10.0, 10.0, 10.0, 10.0)]),
    # 锤子形: 小实体居顶 + 长下影 + 无上影 (上影违反, 是锤子/蜻蜓系)
    ("hammer shape",          [bar(10.7, 11.0, 1.0, 11.0)]),
    # 流星形: 小实体居底 + 长上影 + 无下影 (下影违反, 是流星/墓碑系)
    ("shooting-star shape",   [bar(10.0, 18.0, 9.9, 10.1)]),
    # 长度!=1 (多根输入)
    ("two bars",              [bar(10.0, 12.0, 8.0, 10.0), bar(10.0, 12.0, 8.0, 10.0)]),
]

# ── 边界例: 刚好不满足阈值, 必须判 False ──
BOUND = [
    # body_r 恰等于 DOJI_BODY_R(0.10) -> 严格小于, 不达标: rng=10 body=1.0
    ("body_r == 0.10 (not <)",   [bar(10.0, 14.5, 4.5, 11.0)]),
    # upper_r 恰等于 TINY_SHADOW_R(0.10) -> 须 >=, 这是达标边界(正向), 放正例旁验证
    # 下影 upper_r 恰小于 0.10 -> 上影几乎无, 视作墓碑系, 须 False: rng=10 上影 0.99
    ("upper_r 0.099 (no upper)", [bar(10.0, 10.99, 0.99, 10.0)]),
    # lower_r 恰小于 0.10 -> 下影几乎无, 蜻蜓系, 须 False: rng=10 下影 0.99
    ("lower_r 0.099 (no lower)", [bar(10.0, 19.01, 9.01, 10.0)]),
    # body_r=0.09 < 0.10 且双影各约 0.455 -> 正例边界内, 须 True (作可分性反衬)
    ("body_r 0.09 doji ok",      [bar(10.0, 15.45, 5.45, 10.9)], "flat", True),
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
        want = item[3] if len(item) > 3 else False
        got = detect(b, trend=tr)
        if got != want:
            bound_fp += 1
            print(f"  BOUND mismatch: {name} want={want} got={got}")
    assert bound_fp == 0, "BOUND has mismatches"

    # 负例总数 = NEG + BOUND 中 want=False 的项
    bound_neg = [it for it in BOUND if (it[3] if len(it) > 3 else False) is False]
    total_neg = len(NEG) + len(bound_neg)
    neg_pass = total_neg - neg_fp - bound_fp
    allgreen = (pos_hit == len(POS)) and (neg_pass == total_neg)
    print(f"POS {pos_hit}/{len(POS)} NEG {neg_pass}/{total_neg}")
    print("ALL GREEN" if allgreen else "FAILED")
    return allgreen


if __name__ == "__main__":
    ok = run()
    sys.exit(0 if ok else 1)
