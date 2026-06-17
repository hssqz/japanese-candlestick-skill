# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造 OHLC 4 元组
[OUTPUT]: 合成正/负/边界/趋势门控例的 assert 套件; __main__ 打印结构化结果与全绿状态
[POS]: in-neck 第二层验证合成层
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  基准构件 (切入线典型骨架)
#  a: 长阴 o=110 c=100 h=110.5 l=99.5 → rng=11 body=10 body_r=0.909 > 0.60 ✓ (bear)
#     黑实体 [a.c=100, a.o=110]; a.mid=105; a.body=10
#  刺入分数 f = (b.c - a.c) / a.body; in-neck 要求 0 < f <= 0.30
# ============================================================================
A = bar(110, 110.5, 99.5, 100)


# ============================================================================
#  正例 POS — trend="down" → 必须命中
# ============================================================================
POS = [
    # 1) 教科书典型: 小白低开, 收市稍入黑实体 (f=0.10, 远低中点)
    #    b o=98 c=101 h=106 l=97 → rng=9 body=3 body_r=0.333<=0.34 (small) ✓ bull ✓
    #    b.o=98 < a.l=99.5 (低开) ✓ ; f=(101-100)/10=0.10 ∈(0,0.30] ✓
    [A, bar(98, 106, 97, 101)],

    # 2) 刺入更浅一点 (f=0.05): b o=98 c=100.5 h=105 l=96.5
    #    rng=8.5 body=2.5 body_r=0.294<=0.34 ✓ ; f=(100.5-100)/10=0.05 ✓
    [A, bar(98, 105, 96.5, 100.5)],

    # 3) 刺入接近上界 (f=0.20, 仍远低中点, 严格 < THRUSTING_MIN_PEN=0.25): b o=98 c=102 h=110 l=96
    #    rng=14 body=4 body_r=0.286<=0.34 ✓ ; f=(102-100)/10=0.20 ∈(0,0.25) ✓ ; b.o<99.5 ✓
    [A, bar(98, 110, 96, 102)],
]


# ============================================================================
#  负例 NEG — trend="down" → 全部必须拒绝 (各违反单一要件)
# ============================================================================
NEG = [
    # 1) on-neck: 收市≈a.l, 未进黑实体 (f<0): b o=98 c=99.5 h=104 l=97
    #    rng=7 body=1.5 body_r=0.214 ✓small bull低开 ✓ ; f=(99.5-100)/10=-0.05<=0 → 拒
    [A, bar(98, 104, 97, 99.5)],

    # 2) piercing: 收市过中点 (f>0.5): b o=98 c=106 h=108 l=97
    #    f=(106-100)/10=0.60 > 0.30 → 拒 (升格刺透)
    [A, bar(98, 108, 97, 106)],

    # 3) thrusting: 深入但不及中点, f>=0.25: b o=98 c=104 h=107 l=97
    #    f=(104-100)/10=0.40 >= 0.25 → 拒 (升格插入)
    [A, bar(98, 107, 97, 104)],

    # 4) 第二根非小白 (实体过大): b o=97 c=102 h=104 l=96.5
    #    rng=7.5 body=5 body_r=0.667>0.34 → 拒 (f=(102-100)/10=0.20 在界内, 仅违实体大小)
    [A, bar(97, 104, 96.5, 102)],

    # 5) 第二根为黑线 (非白): b o=101 c=100.5 h=104 l=97 → bear → 拒
    [A, bar(101, 104, 97, 100.5)],

    # 6) 第二根未低开 (b.o=100.5 >= a.l=99.5): b o=100.5 c=101.5 h=105 l=100
    #    rng=5 body=1 body_r=0.2 ✓small bull, f=0.15界内, 但未跌破 a.l → 拒
    [A, bar(100.5, 105, 100, 101.5)],

    # 7) 第一根非长阴 (body_r 不足): a' o=104 c=100 h=110.5 l=99.5
    #    rng=11 body=4 body_r=0.364<0.60 → 拒
    [bar(104, 110.5, 99.5, 100), bar(98, 106, 97, 101)],

    # 8) 第一根为阳线 (非黑): a' o=100 c=110 h=110.5 l=99.5 → bull → 拒
    [bar(100, 110.5, 99.5, 110), bar(98, 106, 97, 101)],

    # 9) 噪声: 两根十字星 → 无结构 → 拒
    [bar(100, 101, 99, 100.1), bar(100.1, 101.1, 99.1, 100.2)],
]


# ============================================================================
#  边界例 BOUNDARY — 恰好越界一格 → 全部拒绝
# ============================================================================
BOUNDARY = [
    # 1) f 恰好 = 0 (收正好贴 a.c, 未进实体): b o=98 c=100 h=104 l=97
    #    f=(100-100)/10=0.0, 规则要求严格 >0 → 拒 (与 on-neck 分界)
    [A, bar(98, 104, 97, 100)],

    # 2) f 恰好 = THRUSTING_MIN_PEN=0.25 (界让给 thrusting): b o=98 c=102.5 h=110 l=96
    #    rng=14 body=4.5 body_r=0.321<=0.34 ✓small, 但 f=(102.5-100)/10=0.25, 规则要求严格 <0.25 → 拒
    [A, bar(98, 110, 96, 102.5)],

    # 3) 第二根 body_r 恰好 > 0.34 一格: b o=98 c=101 h=104.7 l=96.9
    #    rng=7.8 body=3 body_r=0.3846>0.34 → 拒 (f=0.10界内, 仅实体越界)
    [A, bar(98, 104.7, 96.9, 101)],

    # 4) 第二根开市价恰好 = a.l (未严格低开): b o=99.5 c=101 h=105 l=99
    #    b.o=99.5 == a.l=99.5, 规则要求 b.o < a.l → 拒
    [A, bar(99.5, 105, 99, 101)],
]


# ============================================================================
#  趋势门控 TREND — 几何完美但趋势非 down → 全部拒绝
# ============================================================================
TREND_CASES = [
    (POS[0], "up"),
    (POS[0], "flat"),
    (POS[0], None),
]


def run():
    pos_results   = [detect(b, trend="down") for b in POS]
    neg_results   = [detect(b, trend="down") for b in NEG]
    bnd_results   = [detect(b, trend="down") for b in BOUNDARY]
    trend_results = [detect(b, trend=t) for b, t in TREND_CASES]

    pos_hit    = sum(pos_results)
    neg_miss   = sum(neg_results)
    bnd_miss   = sum(bnd_results)
    trend_miss = sum(trend_results)

    for i, r in enumerate(pos_results):
        assert r, f"POS[{i}] 漏报 (应命中)"
    for i, r in enumerate(neg_results):
        assert not r, f"NEG[{i}] 误报 (不应命中)"
    for i, r in enumerate(bnd_results):
        assert not r, f"BOUNDARY[{i}] 误报 (阈值边界应拒)"
    for i, ((b, t), r) in enumerate(zip(TREND_CASES, trend_results)):
        assert not r, f"TREND[{i}] trend={t!r} 应被拒, 却命中"

    trend_ok = trend_miss == 0
    all_green = (pos_hit == len(POS)
                 and neg_miss == 0
                 and bnd_miss == 0
                 and trend_ok)

    print(f"POS {pos_hit}/{len(POS)} NEG {len(NEG) - neg_miss}/{len(NEG)} "
          f"BOUNDARY {len(BOUNDARY) - bnd_miss}/{len(BOUNDARY)} "
          f"TREND {len(TREND_CASES) - trend_miss}/{len(TREND_CASES)}")
    print("ALL GREEN" if all_green else "FAILED")
    return all_green


if __name__ == "__main__":
    ok = run()
    sys.exit(0 if ok else 1)
