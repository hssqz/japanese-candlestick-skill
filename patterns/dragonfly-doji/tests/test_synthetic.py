# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自造 OHLC 字典, 不触网
[OUTPUT]: __main__ 跑合成正反例断言, 打印 "POS x/x NEG y/y" 与全绿标志
[POS]: patterns/dragonfly-doji 第二层产物; 蜻蜓十字线判别式的合成验证集
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例: 教科书典型蜻蜓十字 (开≈收≈最高, 超长下影, 下跌/横盘之后)
#  全幅=10。body_r/upper_r/lower_r 三比值需满足: <0.10 / <=0.20 / >0.30
# ============================================================================
POS = [
    # 完美蜻蜓: 开=收=最高=20, 低=10。body=0, upper=0, lower=10/10=1.0
    ("perfect",        bar(20.00, 20.00, 10.00, 20.00)),
    # 微实体微上影: o=19.95,c=20.00,h=20.05,l=10。body_r=0.005,upper_r=0.005,lower_r≈0.995
    ("tiny-body",      bar(19.95, 20.05, 10.00, 20.00)),
    # 阴线方向的蜻蜓(收略低于开仍贴顶): body_r=0.06,upper_r=0,lower_r=0.94
    ("bear-dragon",    bar(20.00, 20.00, 10.00, 19.40)),
    # 下影占 70%, 上影 0, 实体 0: body_r=0,upper_r=0,lower_r=0.70 (>0.30)
    ("lower-70",       bar(17.00, 17.00, 10.00, 17.00)),
    # 高价位蜻蜓(量级无关性): 开=收=160,高=160,低=100。比值同 perfect
    ("high-price",     bar(160.0, 160.0, 100.0, 160.0)),
    # flat 背景 + 20% 微上影: 形状仍优先归蜻蜓, 只是 signal 强度较弱
    ("flat-soft-upper", bar(10.00, 12.00, 2.00, 10.00), "flat"),
]

# ============================================================================
#  负例: 随机 / 相似但不满足某一要件
# ============================================================================
NEG = [
    # 墓碑十字(镜像): 仅上影无下影 → lower_r=0 不满足超长下影
    ("gravestone",     bar(10.00, 20.00, 10.00, 10.00)),
    # 标准十字: 上下影皆有且对称 → upper_r=0.5 不满足"上影近无"
    ("std-doji",       bar(15.00, 20.00, 10.00, 15.00)),
    # 锤子线(非doji): 长下影但实体偏大 → body_r=0.25 不满足 doji
    ("hammer",         bar(20.00, 20.00, 10.00, 17.50)),
    # 长腿十字: 上下影皆长 → upper_r=0.4 不满足"上影近无"
    ("long-legged",    bar(14.00, 20.00,  6.00, 14.00)),
    # 大阴线: 实体超大无影 → body_r=1.0
    ("big-bear",       bar(20.00, 20.00, 10.00, 10.00)),
    # 锤同形但上涨后(趋势不符): 几何像蜻蜓, 但 trend=up → 拒
    ("dragon-but-up",  bar(20.00, 20.00, 10.00, 20.00), "up"),
    # 一字线(零振幅): rng=0 退化保护
    ("flat-line",      bar(10.00, 10.00, 10.00, 10.00)),
    # 随机普通K线: 实体居中带双影
    ("random-1",       bar(12.30, 15.80, 11.20, 14.10)),
    ("random-2",       bar(50.00, 51.20, 48.50, 49.10)),
]

# ============================================================================
#  边界例: 刚好踩在阈值错误一侧, 必须判否 (DOJI_BODY_R=.10/TINY=.10/LONG=.30)
# ============================================================================
BORDER = [
    # 实体恰好=DOJI_BODY_R(0.10): body_r==0.10 非 <0.10 → 拒
    #   高20低10开20收19 → body=1,upper=0,lower=9,rng=10 → body_r=0.10 (拒)
    ("body-eq-doji",   bar(20.00, 20.00, 10.00, 19.00)),
    # 上影刚超 DOJI_VARIANT_TINY_R(0.20): upper_r=0.21 → 拒
    ("upper-over-soft",  bar(10.00, 12.10, 2.10, 10.00)),
    # 下影下限边界 (LONG_SHADOW_R=0.30) — 数学本质: 归一三比值恒和为 1,
    #   蜻蜓要求 body_r<.10 且 upper_r<.10 (至多占 .20) → lower_r 必 >.80,
    #   故"下影恰好 0.30"在蜻蜓约束下不可能, 下影下限是天然满足的冗余护栏。
    #   下面以非蜻蜓K线(上影占满全幅)逼近该下限, 验证"下影不够长 + 上影超标"必拒:
    # lower_r=0.30: 高10低0开3收3 → lower=3,upper=7,body=0,rng=10 (上影超标, 拒)
    ("lower-eq-long",  bar(3.00, 10.00, 0.00, 3.00)),
    # lower_r=0.25: 高10低0开2.5收2.5 → lower=2.5,upper=7.5 (下影偏短, 拒)
    ("lower-short",    bar(2.50, 10.00, 0.00, 2.50)),
]


def run():
    pos_hit, neg_hit, bd_hit = 0, 0, 0

    for name, *rest in POS:
        b = rest[0]
        trend = rest[1] if len(rest) > 1 else "down"  # 正例默认置于下跌后
        ok = detect([b], trend=trend)
        assert ok, f"[POS MISS] {name}: {b}"
        pos_hit += 1

    for name, *rest in NEG:
        b = rest[0]
        trend = rest[1] if len(rest) > 1 else "down"
        ok = detect([b], trend=trend)
        assert not ok, f"[NEG FP ] {name}: {b}"
        neg_hit += 1

    for name, *rest in BORDER:
        b = rest[0]
        trend = rest[1] if len(rest) > 1 else "down"
        ok = detect([b], trend=trend)
        assert not ok, f"[BORDER FP] {name}: {b}"
        bd_hit += 1

    # 趋势缺省(trend=None)应放行几何正例 (由调用方保证趋势)
    assert detect([POS[0][1]], trend=None), "[POS MISS] trend=None should pass geometry"

    total_neg = len(NEG) + len(BORDER)
    all_neg_hit = neg_hit + bd_hit
    green = (pos_hit == len(POS)) and (all_neg_hit == total_neg)

    print(f"POS {pos_hit}/{len(POS)} NEG {all_neg_hit}/{total_neg} "
          f"(rand+similar {neg_hit}/{len(NEG)}, border {bd_hit}/{len(BORDER)})")
    print("ALL GREEN" if green else "FAILED")
    return green


if __name__ == "__main__":
    ok = run()
    sys.exit(0 if ok else 1)
