# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造 OHLC 5 元组
[OUTPUT]: 合成正/负/边界/趋势门控例的 assert 套件; __main__ 打印结构化结果与全绿状态
[POS]: falling-three-methods 第二层验证合成层 (loop 第2轮放宽规则重标定)
       新规则: THREE_METHODS_LONG_R=0.50, THREE_METHODS_TOL=0.15, 删除 e.o<d.c 约束
[PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  基准构件 (共享, 仅在被测要件上偏离)
#  a: 长黑母线 o=110 c=100 h=110.5 l=99.5 → rng=11 body=10 body_r=0.909 >= 0.50 ✓
#  TOL 容差 = 0.15 * 11 = 1.65
#  a 实体含纳范围 (含 TOL): [99.5 - 1.65, 110.5 + 1.65] = [97.85, 112.15]
#  中间 3 根: body 上沿 max(o,c) <= 112.15, body 下沿 min(o,c) >= 97.85
#  e 确认: bear + body_r >= 0.50 + e.c < a.c(=100) → e.c <= 99
# ============================================================================
A_LONG_BLACK = bar(110, 110.5, 99.5, 100)   # a: 长黑; rng=11, body_r=10/11≈0.909
MID = [
    bar(100.5, 105, 98.0, 101.5),            # b: 小阳; rng=7 body=1 body_r≈0.143; max(o,c)=101.5<=112.15, min=100.5>=97.85 ✓
    bar(101.5, 106, 99.0, 102.5),            # c: 小阳; rng=7 body=1 body_r≈0.143 ✓
    bar(103,   107, 100.0, 104),             # d: 小阳; rng=7 body=1 body_r≈0.143 ✓
]
E_LONG_BLACK = bar(103, 103.5, 94.5, 95)    # e: 长黑; rng=9 body=8 body_r≈0.889; c=95<a.c=100 ✓


# ============================================================================
#  正例 POS — 全部用 trend="down" → 必须命中
# ============================================================================
POS = [
    # 1) 干净基准: a 长黑 + 3根小阳含纳 + e 长黑确认
    [A_LONG_BLACK, *MID, E_LONG_BLACK],

    # 2) 中间 3 根为小阳 (理想颜色 bullish), 全含于 a 实体范围内
    [bar(110, 110.5, 99.5, 100),
     bar(100, 103.5, 98.5, 101),             # b: 小阳; rng=5 body=1 body_r=0.20; max=101<=112.15 min=100>=97.85 ✓
     bar(101, 104.5, 99.5, 102),             # c: 小阳; rng=5 body=1 body_r=0.20 ✓
     bar(102, 105.5, 100.5, 103),            # d: 小阳; rng=5 body=1 body_r=0.20 ✓
     bar(103, 103.5, 93.5, 95)],             # e: 长黑; rng=10 body=8 body_r=0.80; c=95<100 ✓

    # 3) 中间 3 根为小阴 (颜色任意仍合法)
    [bar(110, 110.5, 99.5, 100),
     bar(102.5, 106, 99.5, 101.5),          # b: 小阴 o=102.5>c=101.5; rng=6.5 body=1 body_r≈0.154; max(o,c)=102.5<=112.15 min=101.5>=97.85 ✓
     bar(103.0, 107, 100.0, 102.0),         # c: 小阴; rng=7 body=1 ✓
     bar(103.5, 107, 100.5, 102.5),         # d: 小阴 ✓
     bar(103, 103.5, 93.5, 94.5)],          # e: 长黑; c=94.5<100 ✓

    # 4) 容差正例: 中间某根下影线延伸到 a.l - TOL*a.rng 之下, 但实体本身仍在范围内
    #    a: rng=11, TOL容差=1.65; 实体下沿 >= 97.85; 影线可超出
    #    b.l = 96.0 < 97.85 (影线伸出), 但 min(b.o, b.c) = 100.5 >= 97.85 (实体合法)
    [bar(110, 110.5, 99.5, 100),
     bar(100.5, 105, 96.0, 101.5),          # b: 影线伸到96.0<97.85, 但实体min=100.5>=97.85 → 合法 ✓
     bar(101.5, 106, 99.0, 102.5),          # c: ✓
     bar(103,   107, 100.0, 104),           # d: ✓
     bar(103, 103.5, 94.5, 95)],            # e: c=95<100 ✓
]


# ============================================================================
#  负例 NEG — 用 trend="down" → 全部必须拒绝
# ============================================================================
NEG = [
    # 1) 中间某根 body 真实突破下限: b.min(o,c)=97.0 < 97.85 (a.l-TOL=97.85) → 拒
    [bar(110, 110.5, 99.5, 100),
     bar(97.5, 105, 95.0, 97.0),            # b: min(o,c)=97.0 < 97.85 → 实体下沿突破容差下限
     bar(101.5, 106, 99.0, 102.5),
     bar(103,   107, 100.0, 104),
     bar(103, 103.5, 94.5, 95)],

    # 2) a 非长实体: a body_r < 0.50
    [bar(105, 110.5, 99.5, 100),            # a: rng=11 body=5 body_r=0.455 < 0.50 → 拒
     *MID, E_LONG_BLACK],

    # 3) 中间某根实体过大: c body_r > 0.34
    [A_LONG_BLACK, MID[0],
     bar(100, 110, 99.5, 106.5),            # c: rng=10.5 body=6.5 body_r≈0.619 > 0.34 → 拒
     MID[2], E_LONG_BLACK],

    # 4) e.c 未低于 a.c: e.c=100 >= a.c=100 → 拒 (确认失效)
    [A_LONG_BLACK, *MID, bar(104, 104.5, 99.5, 100)],

    # 5) e 非长实体: e body_r < 0.50
    [A_LONG_BLACK, *MID,
     bar(101, 110, 99.5, 100.5)],           # e: rng=10.5 body≈0 body_r≈0 < 0.50 → 拒 (另外e.c=100.5>a.c=100 双重拒)

    # 6) 镜像: 长白 + 小黑 + 长白 (上升三法结构喂给下降三法 → 拒)
    [bar(100, 110.5, 99.5, 110),            # a: 长白
     bar(108.5, 110, 108, 109),             # b: 小黑
     bar(107.5, 109, 107, 108),             # c: 小黑
     bar(106.5, 108, 106, 107),             # d: 小黑
     bar(108, 116, 107.5, 115)],            # e: 长白 → a 非 bear → 拒

    # 7) 随机噪声: 5根十字星, 无任何结构
    [bar(100, 101, 99, 100.1),
     bar(100.1, 101.1, 99.1, 100.2),
     bar(100.2, 101.2, 99.2, 100.3),
     bar(100.3, 101.3, 99.3, 100.4),
     bar(100.4, 101.4, 99.4, 100.5)],
]


# ============================================================================
#  边界例 BOUNDARY — 恰好在新阈值边界处偏离一格 → 全部拒绝
#  新阈值: THREE_METHODS_LONG_R=0.50, SMALL_BODY_R=0.34
# ============================================================================
BOUNDARY = [
    # a body_r 恰好 < 0.50: a rng=11 body=5.4 body_r=5.4/11≈0.491 < 0.50 → 拒
    [bar(105.4, 110.5, 99.5, 100),
     *MID,
     E_LONG_BLACK],

    # 中间小实体 body_r 恰好 > 0.34: c rng=10 body=3.5 body_r=0.35 > 0.34 → 拒
    [A_LONG_BLACK, MID[0],
     bar(100, 110, 100, 103.5),             # c: rng=10 body=3.5 body_r=0.35 > 0.34
     MID[2], E_LONG_BLACK],

    # e body_r 恰好 < 0.50: e rng=11 body=5.4 body_r≈0.491 < 0.50 → 拒
    [A_LONG_BLACK, *MID,
     bar(100.4, 101, 90, 95)],              # e: rng=11 body=5.4 body_r≈0.491; 注意 c=95<a.c=100 满足但 body_r 不足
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
    pos_results = [detect(b, trend="down") for b in POS]
    neg_results = [detect(b, trend="down") for b in NEG]
    bnd_results = [detect(b, trend="down") for b in BOUNDARY]
    trend_results = [detect(b, trend=t) for b, t in TREND_CASES]

    pos_hit  = sum(pos_results)
    neg_miss = sum(neg_results)   # 负例命中 = 误报
    bnd_miss = sum(bnd_results)   # 边界命中 = 误报
    trend_miss = sum(trend_results)  # 趋势门控命中 = 泄漏

    # 断言: 正例全中
    for i, (r, b) in enumerate(zip(pos_results, POS)):
        assert r, f"POS[{i}] 漏报 (应命中)"

    # 断言: 负例全拒
    for i, (r, b) in enumerate(zip(neg_results, NEG)):
        assert not r, f"NEG[{i}] 误报 (不应命中)"

    # 断言: 边界例全拒
    for i, (r, b) in enumerate(zip(bnd_results, BOUNDARY)):
        assert not r, f"BOUNDARY[{i}] 误报 (阈值边界应拒)"

    # 断言: 趋势门控全拒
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
