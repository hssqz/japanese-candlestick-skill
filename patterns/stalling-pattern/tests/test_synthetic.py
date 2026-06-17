# -*- coding: utf-8 -*-
"""
[INPUT]: 依赖 ../rule 的 detect(); 自构造 OHLC 4 元组
[OUTPUT]: 合成正/负/边界/趋势门控例的 assert 套件; __main__ 打印结构化结果与全绿状态
[POS]: stalling-pattern 第二层验证合成层
[PROTOCOL]: 变更时更新此头部，然后检查 CLAUDE.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rule import detect


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


# ============================================================================
#  基准构件 (停顿形态典型骨架)
#  a: 长白 o=100 c=110 h=110.5 l=99.5  → rng=11 body=10 body_r=0.909 >= 0.50 ✓
#  b: 长白 o=109 c=120 h=120.5 l=108.5 → rng=12 body=11 body_r=0.917 ✓
#     b.c=120 > a.c=110 ✓ ; b.h=120.5 > a.h=110.5 (创新高) ✓ ; b.mid=(109+120)/2=114.5
#  c: 小白 o=116 c=117 h=119 l=115     → rng=4 body=1 body_r=0.25 <= 0.34 ✓
#     c.body=1 <= b.body(11)*0.5=5.5 (骤缩) ✓ ; c.o=116 >= b.mid=114.5 (骑肩) ✓
# ============================================================================
A = bar(100, 110.5, 99.5, 110)
B = bar(109, 120.5, 108.5, 120)
C_SHOULDER = bar(116, 119, 115, 117)


# ============================================================================
#  正例 POS — trend="up" → 必须命中
# ============================================================================
POS = [
    # 1) 教科书典型: 长白 + 长白创新高 + 小白骑肩
    [A, B, C_SHOULDER],

    # 2) 第三根向上跳空成星 (c.l > b.h): c o=122 c=123 h=124 l=121.5; l=121.5 > b.h=120.5 ✓
    #    body=1 <= 11*0.5 ✓ ; rng=2.5 body_r=0.4 > 0.34 → 调整使 body_r<=0.34
    #    c o=122 c=123 h=124.5 l=121 → rng=3.5 body=1 body_r=0.286 ✓ ; l=121>b.h=120.5 跳空 ✓
    [A, B, bar(122, 124.5, 121, 123)],

    # 3) 骑在肩部恰好 (c.o = b.mid = 114.5): 小白 o=114.5 c=115.5 h=117 l=113.5
    #    rng=3.5 body=1 body_r=0.286 ✓ ; c.o=114.5 >= b.mid=114.5 ✓
    [A, B, bar(114.5, 117, 113.5, 115.5)],
]


# ============================================================================
#  负例 NEG — trend="up" → 全部必须拒绝 (各违反单一要件)
# ============================================================================
NEG = [
    # 1) 第三根不是小实体 (健康白三兵, c 也是长白): c o=116 c=126 h=126.5 l=115.5
    #    body=10 > 11*0.5=5.5 → 非�leftover骤缩 → 拒
    [A, B, bar(116, 126.5, 115.5, 126)],

    # 2) 第三根开在肩部以下且未跳空 (c.o=110 < b.mid=114.5, c.l=109<b.h) → 既非骑肩亦非星 → 拒
    [A, B, bar(110, 113, 109, 111)],

    # 3) 第三根为小黑线 (非白) → 拒
    [A, B, bar(117, 119, 115, 116)],

    # 4) 前两根未创新高 (b.h=110 <= a.h=110.5) → advance 失败 → 拒
    [A, bar(109, 110, 108.5, 120), C_SHOULDER],

    # 5) 第二根非长实体 (b body_r 不足): b o=109 c=112 h=120.5 l=108.5
    #    rng=12 body=3 body_r=0.25 < 0.50 → 拒 (但仍 b.c=112>a.c=110, b.h创新高)
    [A, bar(109, 120.5, 108.5, 112), bar(116, 119, 115, 117)],

    # 6) 第一根非长实体: a o=105 c=110 h=110.5 l=99.5 rng=11 body=5 body_r=0.455<0.50 → 拒
    [bar(105, 110.5, 99.5, 110), B, C_SHOULDER],

    # 7) 镜像: 长黑 + 长黑 + 小黑 (下跌结构喂给上升停顿) → 三根非全白 → 拒
    [bar(110, 110.5, 99.5, 100),
     bar(100, 100.5, 88.5, 89),
     bar(95, 96, 92, 93)],

    # 8) 随机噪声: 3根十字星 → 无结构 → 拒
    [bar(100, 101, 99, 100.1),
     bar(100.1, 101.1, 99.1, 100.2),
     bar(100.2, 101.2, 99.2, 100.3)],
]


# ============================================================================
#  边界例 BOUNDARY — 恰好越界一格 → 全部拒绝
# ============================================================================
BOUNDARY = [
    # 1) 第三根 body 恰好 > b.body*0.5: b.body=11, 阈值=5.5; c.body=6 → 拒
    #    c o=115 c=121 h=121.5 l=114.5 rng=7 body=6 body_r=0.857>0.34 (双重越界), c.o>=mid
    [A, B, bar(115, 121.5, 114.5, 121)],

    # 2) 第三根 body_r 恰好 > 0.34 (但相对骤缩满足): b.body*0.5=5.5
    #    c o=115 c=117 h=118 l=115 rng=3 body=2 body_r=0.667>0.34 → 拒
    #    (body=2<=5.5 �interior缩满足, 但 body_r 越界)
    [A, B, bar(115, 118, 115, 117)],

    # 3) 第三根开市价恰好低于 b.mid 一格且未跳空: b.mid=114.5, c.o=114.4 < 114.5
    #    c o=114.4 c=115.4 h=116.4 l=113.4 ; c.l=113.4 < b.h=120.5 非星 → 拒
    [A, B, bar(114.4, 116.4, 113.4, 115.4)],

    # 4) 第二根 body_r 恰好 < 0.50: b o=109 c=114.9 h=120.5 l=108.5
    #    rng=12 body=5.9 body_r=0.492 < 0.50 → 拒
    [A, bar(109, 120.5, 108.5, 114.9), C_SHOULDER],
]


# ============================================================================
#  趋势门控 TREND — 几何完美但趋势非 up → 全部拒绝
# ============================================================================
TREND_CASES = [
    (POS[0], "down"),
    (POS[0], "flat"),
    (POS[0], None),
]


def run():
    pos_results = [detect(b, trend="up") for b in POS]
    neg_results = [detect(b, trend="up") for b in NEG]
    bnd_results = [detect(b, trend="up") for b in BOUNDARY]
    trend_results = [detect(b, trend=t) for b, t in TREND_CASES]

    pos_hit  = sum(pos_results)
    neg_miss = sum(neg_results)
    bnd_miss = sum(bnd_results)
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
