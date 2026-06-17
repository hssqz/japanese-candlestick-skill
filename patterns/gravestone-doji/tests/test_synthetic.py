# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自造 OHLC 字典, 不触网
[OUTPUT]: __main__ 跑合成正反例断言, 打印 "POS x/x NEG y/y" 与全绿标志
[POS]: patterns/gravestone-doji 第二层产物; 墓碑十字线判别式的合成验证集
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  正例: 教科书典型墓碑十字 (开≈收≈最低, 超长上影, 上涨/横盘之后)
#  全幅=10。body_r/lower_r/upper_r 三比值需满足: <0.10 / <=0.20 / >0.30
# ============================================================================
POS = [
    # 完美墓碑: 开=收=最低=10, 高=20。body=0, lower=0, upper=10/10=1.0
    ("perfect",        bar(10.00, 20.00, 10.00, 10.00)),
    # 微实体微下影: o=10.05,c=10.00,l=9.95,h=20。body_r=0.005,lower_r=0.005,upper_r≈0.995
    ("tiny-body",      bar(10.05, 20.00,  9.95, 10.00)),
    # 阳线方向的墓碑(收略高于开仍贴底): body_r=0.06,lower_r=0,upper_r=0.94
    ("bull-grave",     bar(10.00, 20.00, 10.00, 10.60)),
    # 上影占 70%, 下影 0, 实体 0: body_r=0,lower_r=0,upper_r=0.70 (>0.30)
    ("upper-70",       bar(13.00, 20.00, 13.00, 13.00)),
    # 高价位墓碑(量级无关性): 开=收=100,低=100,高=160。比值同 perfect
    ("high-price",     bar(100.0, 160.0, 100.0, 100.0)),
    # flat 背景 + 10% 微下影: 形状仍优先归墓碑, 只是 signal 强度较弱
    ("flat-soft-lower", bar(10.00, 18.00, 9.00, 10.00), "flat"),
]

# ============================================================================
#  负例: 随机 / 相似但不满足某一要件
# ============================================================================
NEG = [
    # 蜻蜓十字(镜像): 仅下影无上影 → upper_r=0 不满足超长上影
    ("dragonfly",      bar(20.00, 20.00, 10.00, 20.00)),
    # 标准十字: 上下影皆有且对称 → lower_r=0.5 不满足"下影近无"
    ("std-doji",       bar(15.00, 20.00, 10.00, 15.00)),
    # 流星线(非doji): 长上影但实体偏大 → body_r=0.25 不满足 doji
    ("shooting-star",  bar(10.00, 20.00, 10.00, 12.50)),
    # 长腿十字: 上下影皆长 → lower_r=0.4 不满足"下影近无"
    ("long-legged",    bar(14.00, 20.00,  6.00, 14.00)),
    # 大阳线: 实体超大无影 → body_r=1.0
    ("big-bull",       bar(10.00, 20.00, 10.00, 20.00)),
    # 倒锤同形但下跌后(趋势不符): 几何像墓碑, 但 trend=down → 拒
    ("grave-but-down", bar(10.00, 20.00, 10.00, 10.00), "down"),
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
    ("body-eq-doji",   bar(10.00, 20.00, 10.00, 11.00)),
    # 下影刚超 DOJI_VARIANT_TINY_R(0.20): lower_r=0.21 → 拒
    ("lower-over-soft",  bar(10.00, 17.90, 7.90, 10.00)),
    # 上影下限边界 (LONG_SHADOW_R=0.30) — 数学本质: 归一三比值恒和为 1,
    #   墓碑要求 body_r<.10 且 lower_r<.10 (至多占 .20) → upper_r 必 >.80,
    #   故"上影恰好 0.30"在墓碑约束下不可能, 上影下限是天然满足的冗余护栏。
    #   下面以非墓碑K线(下影占满全幅)逼近该下限, 验证"上影不够长 + 下影超标"必拒:
    # upper_r=0.30: 高10低0开7收7 → upper=3,lower=7,body=0,rng=10 (下影超标, 拒)
    ("upper-eq-long",  bar(7.00, 10.00, 0.00, 7.00)),
    # upper_r=0.25: 高10低0开7.5收7.5 → upper=2.5,lower=7.5 (上影偏短, 拒)
    ("upper-short",    bar(7.50, 10.00, 0.00, 7.50)),
]


def run():
    pos_hit, neg_hit, bd_hit = 0, 0, 0

    for name, *rest in POS:
        b = rest[0]
        trend = rest[1] if len(rest) > 1 else "up"  # 正例默认置于上涨后
        ok = detect([b], trend=trend)
        assert ok, f"[POS MISS] {name}: {b}"
        pos_hit += 1

    for name, *rest in NEG:
        b = rest[0]
        trend = rest[1] if len(rest) > 1 else "up"
        ok = detect([b], trend=trend)
        assert not ok, f"[NEG FP ] {name}: {b}"
        neg_hit += 1

    for name, *rest in BORDER:
        b = rest[0]
        trend = rest[1] if len(rest) > 1 else "up"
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
